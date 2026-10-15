#!/usr/bin/env python3
"""Screening model for attic-air heat recovery, not an installation design.

All uncertain coefficients are explicit assumptions. No external dependencies.
Run from any directory; outputs stay inside this repository.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCH = 0.0254
RHO = 992.0                 # representative water at approximately 40 C, kg/m3
CP = 4179.0                 # J/kg/K
MU = 0.000653               # Pa s, representative water, not glycol
KW = 0.63                  # W/m/K
KPEX = 0.35                # representative REHAU value, not selected tube rating
ROUGHNESS = 0.000007        # representative REHAU value, m
G = 9.80665
PIPES = {
    "1/2": {"od_m": 0.625 * INCH, "id_m": 0.475 * INCH},
    "3/4": {"od_m": 0.875 * INCH, "id_m": 0.671 * INCH},
}

SOURCES = [
    {"id": "rheem_model", "title": "Rheem XE50T10HM00U0 official product page", "url": "https://www.rheem.com/product/rheem-performance-platinum-plug-in-heat-pump-water-heater-with-hydroboost-shared-circuit-xe50t10hm00u0/"},
    {"id": "rheem_manual", "title": "Rheem AP22654 Rev01 (2022) HydroBoost 120 V shared-circuit manual, pp4,10-11,34", "url": "https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf"},
    {"id": "uponor_guide", "title": "Uponor PEX Piping Systems Installation Guide, 2025; Appendix A and operating/UV sections", "url": "https://www.uponor.com/getmedia/b88822e9-e713-432b-a495-d54bab71a37c/pex-piping-installguide-1223pdf?sitename=USA"},
    {"id": "uponor_faq", "title": "Uponor product FAQ: pressure/temperature ratings, domestic hot water, UV", "url": "https://www.uponor.com/en-us/customer-support/faq"},
    {"id": "rehau_properties", "title": "REHAU underfloor heating installation guide: representative PEX conductivity and roughness", "url": "https://www.rehau.com/downloads/594742/floor-heating-installation-guide.pdf"},
    {"id": "caleffi_heat", "title": "Caleffi idronics 23: Heat Transfer in Hydronic Systems", "url": "https://www.caleffi.com/sites/default/files/media/external-file/Idronics_23_NA_Heat%20transfer%20in%20hydronic%20systems.pdf"},
    {"id": "caleffi_flow", "title": "Caleffi idronics 16: Circulation in Hydronic Systems", "url": "https://www.caleffi.com/sites/default/files/media/external-file/Idronics_16_NA_Circulation%20in%20hydronic%20systems.pdf"},
    {"id": "caleffi_hx", "title": "Caleffi idronics 29: Heat Exchangers in Hydronic and Plumbing Systems", "url": "https://www.caleffi.com/sites/default/files/media/external-file/Idronics_29_NA_Heat%20exchangers%20in%20hydronic%20and%20plumbing%20systems.pdf"},
    {"id": "caleffi_solar", "title": "Caleffi idronics 3: solar thermal systems and differential control", "url": "https://www.caleffi.com/sites/default/files/media/external-file/Idronics_3_NA_What's%20new%20under%20the%20sun.pdf"},
    {"id": "cdc", "title": "CDC Monitoring Building Water: temperature and Legionella", "url": "https://www.cdc.gov/control-Legionella/php/guidance/monitor-water-guidance.html"},
    {"id": "energy_star_solar", "title": "ENERGY STAR: How Solar Water Heaters Work", "url": "https://www.energystar.gov/products/solar_water_heaters/how-it-works"},
    {"id": "watts_relief", "title": "Watts temperature and pressure relief valve instructions", "url": "https://www.watts.com/dfsmedia/0533dbba17714b1ab581ab07a4cbb521/55927-source/tag-3l-rwh"},
    {"id": "watts_expansion", "title": "Watts thermal expansion tank installation instructions", "url": "https://www.watts.com/dfsmedia/0533dbba17714b1ab581ab07a4cbb521/12108-source/639004275680000000/2915055-pdf.pdf"},
]


def capacity_rate(flow_lpm: float) -> float:
    return RHO * flow_lpm / 60000.0 * CP


def volume_l(size: str, length_m: float) -> float:
    return math.pi * PIPES[size]["id_m"] ** 2 / 4 * length_m * 1000


def collector(size: str, length_m: float, h_external: float,
              flow_lpm: float, air_c: float, inlet_c: float) -> dict:
    """Equal parallel branches have same total UA/flow thermal result.

    Fully developed laminar Nu=3.66 is retained even when actual flow is
    transitional/turbulent: a declared conservative internal-film assumption.
    h_external combines air convection and long-wave radiation to surroundings
    assumed at the same temperature as the air. It is NOT added to another
    radiation term and is not a measured site coefficient.
    """
    pipe = PIPES[size]
    do, di = pipe["od_m"], pipe["id_m"]
    hi = 3.66 * KW / di
    rout = 1 / (h_external * math.pi * do)
    rwall = math.log(do / di) / (2 * math.pi * KPEX)
    rin = 1 / (hi * math.pi * di)
    ua = length_m / (rout + rwall + rin)
    cap = capacity_rate(flow_lpm)
    conductance = cap * (-math.expm1(-ua / cap)) if cap else 0
    heat = conductance * (air_c - inlet_c)
    return {
        "nominal_in": size, "exposed_length_m": length_m,
        "external_effective_h_w_m2k": h_external, "total_flow_lpm": flow_lpm,
        "air_and_effective_surroundings_c": air_c, "inlet_c": inlet_c,
        "surface_area_m2": math.pi * do * length_m,
        "collector_fluid_l": volume_l(size, length_m),
        "ua_w_k": ua, "effective_conductance_w_k": conductance,
        "internal_h_w_m2k": hi,
        "external_resistance_fraction": rout / (rout + rwall + rin),
        "heat_w": heat, "outlet_c": inlet_c + heat / cap if cap else inlet_c,
    }


def section_head(size: str, length_m: float, flow_lpm: float,
                 local_k: float = 0, viscosity_factor: float = 1) -> dict:
    di = PIPES[size]["id_m"]
    velocity = flow_lpm / 60000 / (math.pi * di * di / 4)
    re = RHO * velocity * di / (MU * viscosity_factor)
    if re == 0:
        f, regime = 0.0, "no_flow"
    elif re < 2300:
        f, regime = 64 / re, "laminar"
    else:
        turbulent = 0.25 / math.log10(ROUGHNESS / (3.7 * di) + 5.74 / re ** 0.9) ** 2
        f = max(64 / re, turbulent)
        regime = "transition_uncertain" if re < 4000 else "turbulent"
    head = (f * length_m / di + local_k) * velocity ** 2 / (2 * G)
    return {"head_m": head, "velocity_m_s": velocity, "re": re,
            "darcy_f": f, "regime": regime}


def hydraulic(size: str, length_m: float, branches: int, total_lpm: float,
              viscosity_factor: float = 1) -> dict:
    branch = section_head(size, length_m / branches, total_lpm / branches,
                          10.0, viscosity_factor)
    common = section_head("3/4", 20.0, total_lpm, 10.0, viscosity_factor)
    # An explicitly hypothetical package (valves/manifold/HX where applicable),
    # not a manufacturer's curve. Zero head at zero flow is preserved.
    allowance = 1.0 * (total_lpm / 2.0) ** 2
    pipe_head = branch["head_m"] + common["head_m"]
    total_head = pipe_head + allowance
    return {
        "nominal_branch_in": size, "total_exposed_length_m": length_m,
        "branches": branches, "branch_length_m": length_m / branches,
        "total_flow_lpm": total_lpm, "branch_flow_lpm": total_lpm / branches,
        "viscosity_factor_vs_water_40c": viscosity_factor,
        "common_riser_nominal_in": "3/4", "common_supply_plus_return_m": 20,
        "branch_head_m": branch["head_m"], "common_head_m": common["head_m"],
        "pipe_plus_assumed_local_head_m": pipe_head,
        "hypothetical_equipment_allowance_m": allowance,
        "total_scenario_head_m": total_head,
        "branch_velocity_m_s": branch["velocity_m_s"],
        "branch_re": branch["re"], "branch_regime": branch["regime"],
        "hydraulic_power_w": RHO * G * total_lpm / 60000 * total_head,
        "electric_w_at_assumed_20pct_efficiency": RHO * G * total_lpm / 60000 * total_head / 0.2,
    }


def hx_draw(buffer_c: float, cold_c: float, draw_lpm: float, ua_w_k: float) -> dict:
    cap = capacity_rate(draw_lpm)
    effectiveness = -math.expm1(-ua_w_k / cap)
    delta = max(0, buffer_c - cold_c) * effectiveness
    return {"buffer_c": buffer_c, "cold_c": cold_c, "draw_lpm": draw_lpm,
            "hx_ua_w_k": ua_w_k, "effectiveness": effectiveness,
            "preheated_outlet_c": cold_c + delta, "heat_w": cap * delta}


def simulate(air_c: float = 45, h: float = 6, length_m: float = 100,
             buffer_l: float = 200, hx_ua: float = 600,
             charge_hours: float = 6) -> tuple[dict, list[dict]]:
    """Lumped charge/hold/draw scenario, NOT a prediction of daily production.

    Charge heat capacity includes collector and 20 m risers at the buffer state
    temperature; loop gradients/warm-up fronts and stratification are unresolved.
    The isolated loop's heat is stranded when the pump stops, and excluded from
    useful potable heat. Hold/draw use buffer mass only. No pump heat credited.
    A coil HX sees a well-mixed buffer, with finite UA and no buffer-side pump.
    External plate HX would need its own flow model and auxiliary energy.
    """
    cold_c = room_c = 20.0
    c = collector("3/4", length_m, h, 2, air_c, cold_c)
    conductance = c["effective_conductance_w_k"]
    loop_l = volume_l("3/4", length_m + 20)
    buffer_cap = buffer_l / 1000 * RHO * CP
    charge_cap = (buffer_l + loop_l) / 1000 * RHO * CP
    t = cold_c
    heat_col = active_loss = hold_loss = draw_loss = heat_draw = 0.0
    charge_pump_seconds = 0
    trace = []
    dt = 10
    hold_hours = 2
    draw_l = 150
    draw_lpm = 8
    draw_seconds = draw_l / draw_lpm * 60
    stage_seconds = [int(charge_hours * 3600), int(hold_hours * 3600), draw_seconds]
    elapsed = 0.0
    max_balance_error = 0.0
    for stage, duration in zip(["charge", "hold", "draw"], stage_seconds):
        step_time = 0.0
        start_q_draw = hx_draw(t, cold_c, draw_lpm, hx_ua)["heat_w"] if stage == "draw" else 0
        trace.append({"elapsed_h": elapsed / 3600, "stage": stage,
                      "buffer_c": t,
                      "collector_heat_w": conductance * max(0, air_c - t) if stage == "charge" else 0,
                      "potable_heat_w": start_q_draw,
                      "potable_outlet_c": cold_c + start_q_draw / capacity_rate(draw_lpm) if stage == "draw" else None})
        while step_time < duration - 1e-9:
            ds = min(dt, duration - step_time)
            before = t
            qcol = conductance * max(0, air_c - t) if stage == "charge" else 0
            # This benchmark uses forced charging only while there is positive
            # net collection; controller hysteresis is not simulated.
            loss_ua = 4 if stage == "charge" else 2
            loss_w = loss_ua * (t - room_c)
            qdraw = hx_draw(t, cold_c, draw_lpm, hx_ua)["heat_w"] if stage == "draw" else 0
            cap = charge_cap if stage == "charge" else buffer_cap
            t += (qcol - loss_w - qdraw) * ds / cap
            balance_error = abs(cap * (t - before) - (qcol - loss_w - qdraw) * ds)
            max_balance_error = max(max_balance_error, balance_error)
            heat_col += qcol * ds
            heat_draw += qdraw * ds
            if stage == "charge":
                active_loss += loss_w * ds
                charge_pump_seconds += ds
            elif stage == "hold":
                hold_loss += loss_w * ds
            else:
                draw_loss += loss_w * ds
            elapsed += ds
            step_time += ds
            if (int(step_time) % 600 == 0) or abs(step_time - duration) < 1e-9:
                trace.append({"elapsed_h": elapsed / 3600, "stage": stage,
                              "buffer_c": t, "collector_heat_w": qcol,
                              "potable_heat_w": qdraw,
                              "potable_outlet_c": cold_c + qdraw / capacity_rate(draw_lpm) if stage == "draw" else None})
        if stage == "charge":
            charge_c = t
        elif stage == "hold":
            hold_c = t
    delivered_kwh = heat_draw / 3.6e6
    row = {
        "air_and_surroundings_c": air_c, "external_h_w_m2k": h,
        "collector_length_m": length_m, "collector_nominal_in": "3/4",
        "total_flow_lpm": 2, "buffer_l": buffer_l,
        "loop_including_risers_l": loop_l, "hx_ua_w_k": hx_ua,
        "cold_and_room_c": cold_c, "charge_hours": charge_hours,
        "hold_hours": hold_hours, "draw_l": draw_l, "draw_lpm": draw_lpm,
        "end_charge_buffer_c": charge_c, "after_hold_buffer_c": hold_c,
        "end_draw_buffer_c": t, "collected_heat_kwh": heat_col / 3.6e6,
        "active_heat_loss_kwh": active_loss / 3.6e6,
        "loop_heat_stranded_at_stop_kwh": loop_l / 1000 * RHO * CP * (charge_c - cold_c) / 3.6e6,
        "buffer_heat_after_charge_kwh": buffer_cap * (charge_c - cold_c) / 3.6e6,
        "hold_heat_loss_kwh": hold_loss / 3.6e6,
        "draw_heat_loss_kwh": draw_loss / 3.6e6,
        "useful_potable_heat_kwh": delivered_kwh,
        "average_preheated_draw_c": cold_c + heat_draw / (draw_l / 1000 * RHO * CP),
        "buffer_heat_remaining_kwh": buffer_cap * (t - cold_c) / 3.6e6,
        "collector_pump_kwh_at_20w": charge_pump_seconds * 20 / 3.6e6,
        "controller_kwh_at_2w_24h": 0.048,
        "net_electric_saving_kwh_at_cop3": delivered_kwh / 3 - charge_pump_seconds * 20 / 3.6e6 - 0.048,
        "maximum_step_energy_balance_error_j": max_balance_error,
    }
    # Whole-run balance also accounts for fluid left in the isolated attic loop.
    balance = (row["collected_heat_kwh"] - row["active_heat_loss_kwh"]
               - row["loop_heat_stranded_at_stop_kwh"] - row["hold_heat_loss_kwh"]
               - row["draw_heat_loss_kwh"] - row["useful_potable_heat_kwh"]
               - row["buffer_heat_remaining_kwh"])
    assert abs(balance) < 1e-9, balance
    assert cold_c <= t <= charge_c < air_c
    return row, trace


def save_csv(name: str, rows: list[dict]) -> None:
    path = ROOT / "exports" / name
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    thermal = [collector(size, length, h, flow, 45, inlet)
               for size in PIPES for length in [50, 100, 200]
               for h in [3, 6, 10] for flow in [1, 2, 4] for inlet in [20, 30, 40]]
    hydraulics = [hydraulic(size, length, branches, flow, visc)
                  for size in PIPES for length in [50, 100, 200]
                  for branches in [1, 2, 4] for flow in [1, 2, 4]
                  for visc in [1, 2, 4]]
    draws = [hx_draw(t, 20, flow, ua) for t in [30, 40, 50]
             for flow in [5, 8, 10] for ua in [300, 600, 1200]]
    storage = [simulate(air, h, length, 200, hx)[0]
               for air in [35, 45, 55] for h in [3, 6, 10]
               for length in [50, 100, 200] for hx in [300, 600, 1200]]
    baseline, trace = simulate()
    electric = []
    for useful in [0.5, 1, 2, 3, 5]:
        for cop in [2, 3, 4]:
            for pump_w in [10, 20, 40]:
                auxiliary = pump_w * 6 / 1000 + 0.048
                electric.append({"useful_potable_heat_kwh": useful, "marginal_hpwh_cop": cop,
                                 "pump_w": pump_w, "pump_run_h": 6, "controller_w": 2,
                                 "auxiliary_electric_kwh": auxiliary,
                                 "avoided_hpwh_electric_kwh": useful / cop,
                                 "net_electric_saved_kwh": useful / cop - auxiliary,
                                 "break_even_useful_heat_kwh": cop * auxiliary})
    selected_hydraulic = hydraulic("3/4", 100, 2, 2)
    assert collector("3/4", 100, 6, 0, 45, 20)["heat_w"] == 0
    assert collector("3/4", 100, 6, 2, 45, 45)["heat_w"] == 0
    assert collector("3/4", 100, 6, 2, 45, 50)["heat_w"] < 0
    assert section_head("3/4", 100, 0)["head_m"] == 0
    assert hydraulic("3/4", 100, 2, 2)["branch_head_m"] < hydraulic("3/4", 100, 1, 2)["branch_head_m"]
    for row in thermal:
        assert row["inlet_c"] <= row["outlet_c"] < 45
        assert row["heat_w"] < capacity_rate(row["total_flow_lpm"]) * (45 - row["inlet_c"])
    outputs = {
        "schema_version": 1, "as_of": "2026-10-15",
        "status": "conditional_screening_not_commissionable",
        "known": {"attic_can_exceed_c": 50, "source": "user report, no measured time series",
                  "hpwh_purchase_family": "Rheem Performance Platinum ProTerra 50 gal 120 V shared-circuit plug-in HydroBoost",
                  "hpwh_exact_model": "XE50T10HM00U0",
                  "purchase_evidence": "Parent agent matched Home Depot purchase product ID 317100789 to exact manufacturer model; ordered 2024-12-02 and delivered 2024-12-13",
                  "hydroboost_cold_branch": "Manual p4 and drawings pp11/34: factory mixing valve uses the same cold inlet supply",
                  "hpwh_planned_location": "Owner reports garage underneath the living room, in front of the upstairs clock region; precise route pending geometry reconciliation",
                  "winter_freezing": "Owner reports winters never freeze; this supports a water-based reference, but is not a recorded design minimum",
                  "solar_daily_energy_reported_kwh": 16, "battery_capacity_reported_kwh": 36},
        "unknown": {"allowed_preheated_inlet_c": None,
                    "attic_time_temperature_series": None, "mean_radiant_temperature": None,
                    "freeze_design_temperature": None, "hydronic_route_and_static_height_m": None,
                    "tube_brand_and_listing": None, "pump_curve_and_electric_draw": None,
                    "hx_product_and_ua_curve": None, "buffer_listing_and_loss": None,
                    "water_draw_profile": None, "local_code_acceptance": None},
        "potable_connection_gate": {
            "status": "not_manufacturer_approved_by_this_review",
            "manual_findings": "No solar/preheat arrangement or maximum preheated inlet temperature located in AP22654 Rev01; same inlet feeds HydroBoost cold mixing branch",
            "required_before_connection": "Confirm allowed preheat and mixer cold-inlet temperature with Rheem for XE50T10HM00U0; retain original HydroBoost, cold inlet and independent T&P discharge",
            "no_implied_setting": "No 55 C or other maximum preheat setting is authorized by the screening scenarios"},
        "model_topology": {
            "charging": "One closed nonpotable circuit: buffer -> pump -> parallel attic loops -> buffer; no charging heat exchanger",
            "same_fluid_volume_l": 200 + volume_l("3/4", 120),
            "potable_extraction": "Hypothetical listed immersed double-wall draw-through coil, finite UA 600 W/K baseline, no second pump",
            "not_modeled": ["External plate HX with second pump", "Separate glycol collector circuit and charging coil", "Stratified tank", "Rheem internal mixing and compressor performance"],
            "freeze_note": "Owner reports nonfreezing winters, so the water reference may fit the site. If actual pipe exposure requires glycol, protection covers the whole connected volume and requires new fluid properties and compatibility checks",
            "route_note": "Reference uses 100 m active collector plus 20 m total riser. Detailed geometry, bend allowance and additional tails are not silently included"},
        "assumed": {"water_reference_c": 40, "rho_kg_m3": RHO, "cp_j_kgk": CP,
                    "mu_pa_s": MU, "water_k_w_mk": KW, "pex_k_w_mk": KPEX,
                    "pipe_roughness_m": ROUGHNESS, "internal_nusselt": 3.66,
                    "external_effective_h_w_m2k": [3, 6, 10],
                    "external_h_meaning": "Combined convection and radiation with surrounding effective temperature equal to air; not measured",
                    "water_only_hydraulics": True,
                    "viscosity_factors_meaning": "Sensitivity multipliers only, not a specified glycol mixture or freeze rating",
                    "charge_model": "Lumped buffer plus loop thermal mass, fixed hot reservoir, no draw during six-hour charge",
                    "active_pipe_plus_buffer_loss_ua_w_k": 4,
                    "hold_and_draw_buffer_loss_ua_w_k": 2,
                    "pump_electric_w": 20, "controller_electric_w": 2,
                    "heat_pump_cop_scenarios": [2, 3, 4],
                    "cop_warning": "Marginal COP scenarios, not model UEF and not measured performance"},
        "preliminary_collector": {"nominal_in": "3/4", "total_exposed_length_m": 100,
                                  "parallel_branches": 2, "branch_length_m": 50,
                                  "total_flow_lpm": 2, "common_supply_plus_return_m": 20,
                                  "common_riser_nominal_in": "3/4", "buffer_l": 200,
                                  "tube_centre_spacing_m_scenario": [0.1, 0.15],
                                  "flat_serpentine_footprint_m2_excluding_access": [10, 15]},
        "reference_thermal_cold": collector("3/4", 100, 6, 2, 45, 20),
        "reference_thermal_warm": collector("3/4", 100, 6, 2, 45, 35),
        "reference_hydraulic": selected_hydraulic,
        "reference_day": baseline,
        "reference_day_trace": trace,
        "air_reservoir_example": {"volume_m3": 100, "rho_kg_m3": 1.1,
                                  "cp_j_kgk": 1006, "temperature_drop_k": 20,
                                  "stored_sensible_heat_kwh": 100 * 1.1 * 1006 * 20 / 3.6e6,
                                  "warning": "Assumed volume; sustained collection requires replenishment from roof/surroundings"},
        "thermal_scenarios": thermal, "hydraulic_scenarios": hydraulics,
        "draw_hx_scenarios": draws, "storage_scenarios": storage,
        "electric_scenarios": electric, "sources": SOURCES,
        "validation": {"energy_conservation": "passed", "zero_flow": "passed",
                       "heat_flow_sign": "passed", "parallel_branch_head": "passed",
                       "temperature_bounds": "passed"},
    }
    (ROOT / "data" / "attic-hydronic-analysis.json").write_text(json.dumps(outputs, indent=2) + "\n")
    for name, rows in [("thermal", thermal), ("hydraulics", hydraulics), ("draw-hx", draws),
                       ("storage", storage), ("electric", electric), ("reference-trace", trace)]:
        save_csv(f"attic-{name}.csv", rows)
    print(json.dumps({"reference_thermal": outputs["reference_thermal_cold"],
                      "reference_hydraulic": selected_hydraulic,
                      "reference_day": baseline, "validation": outputs["validation"]}, indent=2))


if __name__ == "__main__":
    main()
