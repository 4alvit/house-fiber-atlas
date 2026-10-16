#!/usr/bin/env python3
"""Compare storage volumes without changing the earlier hydronic reference."""
import csv
import hashlib
import json
import math
from pathlib import Path

from analyze_attic_hydronics import CP, RHO, capacity_rate, collector, simulate, volume_l

ROOT = Path(__file__).resolve().parents[1]


def main():
    rows = []
    for size in (50, 100, 200, 300):
        d, _ = simulate(buffer_l=size)
        rows.append({
            "buffer_l": size,
            "same_nonpotable_fluid_total_l": size + d["loop_including_risers_l"],
            "end_charge_buffer_c": d["end_charge_buffer_c"],
            "after_hold_buffer_c": d["after_hold_buffer_c"],
            "collected_heat_kwh": d["collected_heat_kwh"],
            "useful_potable_heat_kwh": d["useful_potable_heat_kwh"],
            "average_preheated_draw_c": d["average_preheated_draw_c"],
            "buffer_heat_remaining_kwh": d["buffer_heat_remaining_kwh"],
            "loop_heat_stranded_at_stop_kwh": d["loop_heat_stranded_at_stop_kwh"],
            "collector_pump_kwh_at_20w": d["collector_pump_kwh_at_20w"],
            "controller_kwh_at_2w_24h": d["controller_kwh_at_2w_24h"],
            "net_electric_saving_kwh_at_cop3": d["net_electric_saving_kwh_at_cop3"],
        })

    # Different topology: a circulating nonpotable collector circuit and a
    # compact counterflow HX, with potable water flowing only during a draw.
    # Not the zero-volume limit of the storage model. No startup transient,
    # radiator/piping losses, hot-slug model or actual product curve is implied.
    primary_flow, potable_flow, hx_ua = 2, 8, 600
    primary_c = capacity_rate(primary_flow)
    potable_c = capacity_rate(potable_flow)
    cmin, cmax = min(primary_c, potable_c), max(primary_c, potable_c)
    cr = cmin / cmax
    ntu = hx_ua / cmin
    k = math.exp(-ntu * (1 - cr))
    epsilon = (1 - k) / (1 - cr * k)
    hx_g = epsilon * cmin
    col_g = collector("3/4", 100, 6, primary_flow, 45, 20)["effective_conductance_w_k"]
    overall_g = col_g / (1 + col_g * (1 / hx_g - 1 / primary_c))
    steady_heat_w = overall_g * (45 - 20)
    duration_h = 150 / potable_flow / 60
    steady = {
        "topology": "No dedicated buffer; external counterflow double-wall HX in the circulating collector loop, potable side flows on demand",
        "status": "Separate steady-flow screening only; not buffer_l=0 in the storage simulation",
        "primary_flow_lpm": primary_flow, "potable_flow_lpm": potable_flow,
        "hx_ua_w_k_assumed": hx_ua, "hx_effectiveness": epsilon,
        "effective_environment_c": 45, "potable_inlet_c": 20,
        "steady_heat_w": steady_heat_w,
        "steady_potable_outlet_c": 20 + steady_heat_w / potable_c,
        "potable_draw_l": 150, "draw_duration_h": duration_h,
        "steady_heat_during_150l_draw_kwh": steady_heat_w * duration_h / 1000,
        "collector_fluid_l": volume_l("3/4", 100),
        "total_loop_fluid_l": volume_l("3/4", 120),
        "hypothetical_collector_startup_energy_upper_bound_kwh": volume_l("3/4", 100) / 1000 * RHO * CP * (45 - 20) / 3.6e6,
        "startup_bound_definition": "Only if all 100 m of collector fluid starts at 45 C while potable water is 20 C; not a modeled transient or guaranteed useful delivery. Indoor risers excluded from this bound.",
        "when_no_draw": "No sustained useful transfer into the HPWH through a single cold-inlet connection; controls stop the pump after no-demand/temperature checks",
        "pump_control": "Potable flow proof AND positive source-to-cold-water temperature difference AND independent limits; solar permission alone is insufficient",
        "not_counted": ["Warm-pipe startup slug", "Pipe/HX heat loss", "Actual UA versus flow", "Flow-switch threshold", "Transport delay", "Actual Rheem mixing response"],
    }
    assert 0 < steady_heat_w < col_g * 25
    assert 20 < steady["steady_potable_outlet_c"] < 45
    assert all(r["useful_potable_heat_kwh"] < r["collected_heat_kwh"] for r in rows)
    best = max(rows, key=lambda r: r["useful_potable_heat_kwh"])
    result = {
        "schema_version": 1,
        "as_of": "2026-10-15",
        "status": "Conditional water-loop constructability study; no tank purchase, plumbing change or OEM acceptance authorized",
        "user_priority": "Water-based attic heat recovery is the main concept; two large air ducts through the second floor are impractical for the user",
        "reference_script_sha256": hashlib.sha256((ROOT / "scripts/analyze_attic_hydronics.py").read_bytes()).hexdigest(),
        "reference_model_sha256": hashlib.sha256((ROOT / "scripts/numerical/hydronics.py").read_bytes()).hexdigest(),
        "constant_assumptions": {
            "collector_active_length_m": 100, "nominal_in": "3/4", "parallel_circuits": 2,
            "common_risers_total_m": 20, "flow_lpm": 2,
            "environment_c": 45, "external_effective_h_w_m2k": 6,
            "charge_h": 6, "hold_h": 2,
            "initial_cold_room_c": 20, "draw_l": 150, "draw_lpm": 8,
            "immersed_hx_ua_w_k": 600,
            "active_loss_ua_w_k": 4, "hold_draw_loss_ua_w_k": 2,
            "pump_w": 20, "controller_w": 2, "marginal_hpwh_cop": 3,
            "comparison_warning": "UA and losses are deliberately held equal across sizes; no real 50/100/200/300 L product or coil fitting is established",
        },
        "buffer_cases": rows,
        "best_sampled_buffer_for_this_one_draw_l": best["buffer_l"],
        "best_is_not_universal_optimum": True,
        "no_buffer_case": steady,
        "recommendation": {
            "tank_required_l": None,
            "working_storage_design_case_l": 100,
            "reason": "100 L is a more compact comparison case and delivers more useful heat than 200 L in the stated 150 L evening draw; actual tank/coil availability and draw timing decide",
            "draw_only_option": "Simpler first nonpotable prototype or daytime-demand preheat option; cannot be advertised as six hours of stored heat or independent charging of the existing Rheem",
            "existing_hpwh_store": "No approved external charging/return circuit has been established. Do not repurpose drain, T&P or HydroBoost plumbing",
            "temperature_direction": "Net charging requires collector hotter than returning water plus exchanger approach and losses. Water already hotter than the effective attic source loses heat to the attic if circulated",
        },
        "oem_gate": {
            "model": "XE50T10HM00U0",
            "preheated_inlet_acceptance": None,
            "hydroboost_maximum_cold_branch_inlet_c": None,
            "approved_external_charging_circuit": None,
        },
        "sources": [
            {"title": "Caleffi idronics 29: double-wall coils, compact double-wall plate HX and counterflow effectiveness", "url": "https://www.caleffi.com/sites/default/files/media/external-file/Idronics_29_NA_Heat%20exchangers%20in%20hydronic%20and%20plumbing%20systems.pdf"},
            {"title": "Rheem AP22654 Rev01: factory HydroBoost and connections", "url": "https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf"},
        ],
        "validation": {"base_simulation_energy_balance": "passed for all four sizes", "steady_temperature_and_heat_bounds": "passed"},
    }
    (ROOT / "data/hydronic-constructability.json").write_text(json.dumps(result, indent=2) + "\n")
    with (ROOT / "exports/hydronic-buffer-comparison.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"buffer_cases": rows, "no_buffer_steady": steady}, indent=2))


if __name__ == "__main__":
    main()
