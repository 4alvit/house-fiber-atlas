#!/usr/bin/env python3
"""Verify ventilation calculations without importing their generator; write a stable receipt."""
import ast
import csv
import hashlib
import json
import math
from pathlib import Path

from ventilation_inputs import run


def build(ROOT, C):
    FILES = [
        "scripts/analyze_ventilation.py",
        "scripts/verify_ventilation.py",
        "research/ventilation-heat-recovery.md",
        "research/room-ventilation-design.md",
        "data/ventilation-heat-recovery.json",
        "exports/ventilation-sensible-heat.csv",
        "exports/ventilation-room-pressure.csv",
        "exports/ventilation-room-flow.csv",
        "exports/ventilation-room-transfer.csv",
        "source/architecture.json",
        "source/room-ventilator.json",
    ]


    def require(condition, message):
        if not condition:
            raise ValueError(message)


    def close(actual, expected, message, abs_tol=1e-9):
        require(math.isfinite(actual) and math.isclose(actual, expected, rel_tol=1e-10, abs_tol=abs_tol),
                f"{message}: {actual!r} != {expected!r}")


    def digest(path):
        return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


    def verify_csv(path, expected):
        with (ROOT / path).open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        require(len(rows) == len(expected), f"{path}: row count")
        for index, (row, reference) in enumerate(zip(rows, expected)):
            require(set(row) == set(reference), f"{path}: columns")
            for key, value in reference.items():
                close(float(row[key]), value, f"{path} row {index} {key}")


    def main():
        data = json.loads((ROOT / "data/ventilation-heat-recovery.json").read_text())
        arch = json.loads((ROOT / "source/architecture.json").read_text())
        purchase = json.loads((ROOT / "source/room-ventilator.json").read_text())
        rooms, calc, geom = data["room_ventilation_scenarios"], data["calculations"], data["geometry"]
        require(geom["source_sha256"] == digest("source/architecture.json"), "Architecture source is stale")
        ventilator = data["separate_room_ventilator"]
        require(ventilator["purchase_source_sha256"] == digest("source/room-ventilator.json"),
                "Purchase source is stale")
        for key, value in ventilator["purchase_identity"].items():
            require(value == purchase[key], f"Purchase identity changed: {key}")
        require(ventilator["variant_1000_meaning"] is None, "Variant 1000 must remain uninterpreted")
        require(ventilator["model"] is None and ventilator["fan_curves"] is None,
                "This scenario verifier expects an unidentified ventilator, not a selected unit")
        clock = geom["clock_reference"]
        for axis, index in enumerate((0, 2)):
            close(geom["water_heater_model_anchor_xz_m"][axis],
                  clock["position_xyz_m"][index] + clock["assumed_water_heater_offset_xz_m"][axis],
                  "Clock-to-water-heater offset")

        # Triangulate about the first vertex, independently of the generator's edge-sum area.
        polygon = arch["attic_footprint"]
        x0, z0 = polygon[0]
        area = abs(sum((polygon[i][0] - x0) * (polygon[i + 1][1] - z0)
                       - (polygon[i + 1][0] - x0) * (polygon[i][1] - z0)
                       for i in range(1, len(polygon) - 1))) / 2
        close(geom["traced_footprint_m2"], area, "Triangulated footprint")
        for row in calc["nfa_examples"]:
            close(row["total_nfa_m2"] * row["area_ratio_denominator"], area, "NFA area ratio")
            close(row["illustrative_half_high_half_low_m2_each"] * 2, row["total_nfa_m2"], "NFA split")
        heat = calc["hpwh_reference_heat_balance"]
        close(heat["electric_w"] + heat["air_heat_extraction_w"], heat["water_heat_w"], "Heat conservation")
        close(heat["water_heat_w"], 4200 * 1055.05585262 / 3600, "BTU/h conversion")
        require(len(calc["air_sensible_examples"]) == 12, "Sensible case count")
        for row in calc["air_sensible_examples"]:
            expected = 1.2 * 1005 * row["airflow_cfm"] * 0.00047194745 * row["temperature_difference_k"]
            close(row["sensible_heat_w"], expected, "Sensible heat", abs_tol=0.00000051)
        close(calc["duct_example"]["equivalent_rigid_ft"], 12 / 0.3048 + 4 + 20 + 10,
              "Mixed duct and fitting allowance")

        pressure = rooms["pressure_cases"]
        expected_cases = {(q, b, t) for q in (25, 40, 60) for b in (100, 125, 160) for t in (125, 160, 200)}
        keys = [(p["per_room_supply_m3_h"], p["branch_diameter_mm"], p["trunk_diameter_mm"]) for p in pressure]
        require(len(keys) == 27 and set(keys) == expected_cases, "Pressure case coverage/uniqueness")
        for row in pressure:
            components = ("branch_loss_pa", "trunk_loss_pa", "assumed_terminal_loss_pa",
                          "assumed_silencer_loss_pa", "assumed_outdoor_hood_loss_pa")
            close(row["external_path_loss_pa"], sum(row[key] for key in components), "Pressure path sum")
            close(row["with_extra_30pa_filter_pa"] - row["external_path_loss_pa"], 30, "30 Pa filter increment")
            close(row["with_extra_80pa_filter_pa"] - row["external_path_loss_pa"], 80, "80 Pa filter increment")
        for branch in (100, 125, 160):
            for trunk in (125, 160, 200):
                rows = sorted((r for r in pressure if r["branch_diameter_mm"] == branch
                               and r["trunk_diameter_mm"] == trunk), key=lambda r: r["per_room_supply_m3_h"])
                for row in rows:
                    close(row["external_path_loss_pa"] / rows[0]["external_path_loss_pa"],
                          (row["per_room_supply_m3_h"] / 25) ** 2, "Fixed-coefficient quadratic pressure scaling")
        middle = next(r for r in pressure if (r["per_room_supply_m3_h"], r["branch_diameter_mm"],
                                              r["trunk_diameter_mm"]) == (40, 125, 160))
        # Independent hand-calculation reference for the published middle scenario.
        close(middle["external_path_loss_pa"], 51.7207824778791, "Middle pressure reference")
        close(middle["branch_velocity_m_s"], (40 / 3600) / (math.pi * 0.125 ** 2 / 4), "Branch velocity")
        close(middle["trunk_velocity_m_s"], (160 / 3600) / (math.pi * 0.160 ** 2 / 4), "Trunk velocity")

        require(len(rooms["flow_modes"]) == 3 and len(rooms["transfer_cases"]) == 3, "Flow/transfer case count")
        for row in rooms["flow_modes"]:
            close(row["total_supply_m3_h"], row["total_extract_m3_h"], "Supply/extract balance")
            close(row["total_supply_m3_h"], 4 * row["per_room_supply_m3_h"], "Four-room allocation")
            close(row["one_person_co2_rise_ppm"] * row["per_room_supply_m3_h"] / 1e6, 0.018, "CO2 mass balance")
            close(row["two_person_co2_rise_ppm"], 2 * row["one_person_co2_rise_ppm"], "Two-person load")
        for row in rooms["transfer_cases"]:
            cd, flow = row["opening_coefficient_assumed"], row["room_flow_m3_h"]
            close(cd * row["ideal_open_area_cm2"] / 10000 * math.sqrt(2 * row["diagnostic_pressure_pa"] / 1.2)
                  * 3600, flow, "Inverse transfer-area calculation")
            close(cd * row["door_width_m"] * row["door_gap_m"]
                  * math.sqrt(2 * row["ideal_door_gap_pressure_pa"] / 1.2) * 3600, flow,
                  "Inverse door-pressure calculation")

        for path, expected in (
            ("exports/ventilation-sensible-heat.csv", calc["air_sensible_examples"]),
            ("exports/ventilation-room-pressure.csv", pressure),
            ("exports/ventilation-room-flow.csv", rooms["flow_modes"]),
            ("exports/ventilation-room-transfer.csv", rooms["transfer_cases"]),
        ):
            verify_csv(path, expected)
        for path in FILES:
            text = (ROOT / path).read_text()
            if path.endswith(".py"):
                ast.parse(text, filename=path)
            require(not any("\u0400" <= char <= "\u04ff" for char in text), f"Cyrillic text in {path}")
            require(all(line == line.rstrip() for line in text.splitlines()), f"Trailing whitespace in {path}")

        result = {
            "date": data["review_date"],
            "status": "passed",
            "reproduce": ["python3 scripts/analyze_ventilation.py --inputs REVIEWED_INPUTS --inputs-sha256 REVIEWED_SHA256 --output NEW_PRIVATE_DIRECTORY", "python3 scripts/verify_ventilation.py --inputs REVIEWED_INPUTS --inputs-sha256 REVIEWED_SHA256 --output NEW_PRIVATE_DIRECTORY"],
            "checks": [
                "Python syntax, JSON parsing, English text and whitespace",
                "Architecture and purchase source hashes are current",
                "Purchase identity preserved without interpreting variant 1000",
                "Clock-based candidate anchor and assumed offset consistent",
                "Independent triangulated area and NFA splits",
                "Heat conservation, BTU/h conversion and 12 sensible-heat cases",
                "Mixed rigid/flexible duct and fitting allowance",
                "27 unique pressure cases, complete path sums and filter increments",
                "Quadratic pressure scaling and independent middle-case reference",
                "Three balanced four-room flow cases and CO2 mass balances",
                "Three inverse transfer-area and door-pressure calculations",
                "All four CSV exports match every JSON cell",
            ],
            "case_counts": {"pressure": 27, "room_flow": 3, "transfer": 3, "sensible_heat": 12},
            "limitations": ["Illustrative numerical consistency only; no product fan-curve or site validation."],
            "sha256": {path: digest(path) for path in FILES},
        }
        (ROOT / "exports/ventilation-verification.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"status": result["status"], "case_counts": result["case_counts"],
                          "hashed_files": len(FILES)}))


    main()


if __name__ == '__main__':
    run('verification', build)
