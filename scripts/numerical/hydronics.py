"""Parameter-driven heat-transfer and pipe-flow screening equations.

The material constants are illustrative, not an approval of a physical product.
No site geometry, appliance identity, source file or output path is embedded here.
"""

from __future__ import annotations

import math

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

def hx_draw(buffer_c: float, cold_c: float, draw_lpm: float, ua_w_k: float) -> dict:
    cap = capacity_rate(draw_lpm)
    effectiveness = -math.expm1(-ua_w_k / cap)
    delta = max(0, buffer_c - cold_c) * effectiveness
    return {"buffer_c": buffer_c, "cold_c": cold_c, "draw_lpm": draw_lpm,
            "hx_ua_w_k": ua_w_k, "effectiveness": effectiveness,
            "preheated_outlet_c": cold_c + delta, "heat_w": cap * delta}
