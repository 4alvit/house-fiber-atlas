"""Static two-conductor DC equations; caller supplies every scenario parameter.

These screening models do not establish dynamic stability or installation safety.
"""

import math

def loop_resistance(length_m, temperature_c, resistance):
    conductor = resistance['reference_ohm_per_m'] * (
        1 + resistance['temperature_coefficient_per_c'] *
        (temperature_c-resistance['reference_temperature_c']))
    if length_m <= 0 or conductor <= 0 or resistance['connector_loop_ohm'] < 0:
        raise ValueError('Cable length/resistance must be positive; connector allowance nonnegative')
    cable = 2 * length_m * conductor
    return cable, cable+resistance['connector_loop_ohm']

def operating_point(source_v, load_w, loop_ohm, limits):
    """High-voltage root of P = I(Vs-IR); no dynamic stability claim."""
    if source_v <= 0 or load_w < 0 or loop_ohm < 0:
        raise ValueError('Require positive source voltage and nonnegative power/resistance')
    disc = source_v**2-4*loop_ohm*load_w
    base = dict(source_voltage_v=source_v, switch_load_w=load_w,
                loop_resistance_ohm=loop_ohm, discriminant_v2=disc,
                solution_exists=disc >= 0,
                maximum_static_load_w=source_v**2/(4*loop_ohm) if loop_ohm else None,
                poe_feasibility='not evaluated; switch overhead, PoE budget and connected loads require separate verification')
    if disc < 0:
        return dict(**base, solution_branch='no real constant-power operating point',
                    current_a=None, switch_voltage_v=None, voltage_drop_v=None,
                    loss_w=None, battery_power_w=None, efficiency_fraction=None,
                    input_voltage_valid=False, lower_voltage_margin_v=None,
                    upper_voltage_margin_v=None)
    current = 2*load_w/(source_v+math.sqrt(disc))
    received_v = source_v-current*loop_ohm
    loss = current**2*loop_ohm
    battery_power = source_v*current
    return dict(**base,
                solution_branch='high voltage' if disc > 0 else 'collapse boundary',
                current_a=current, switch_voltage_v=received_v,
                voltage_drop_v=source_v-received_v, loss_w=loss,
                battery_power_w=battery_power,
                efficiency_fraction=load_w/battery_power if battery_power else None,
                input_voltage_valid=limits['min'] <= received_v <= limits['max'],
                lower_voltage_margin_v=received_v-limits['min'],
                upper_voltage_margin_v=limits['max']-received_v)

def inclusive_values(start, stop, step):
    count = round((stop-start)/step)
    if step <= 0 or count < 0 or not math.isclose(start+count*step, stop, abs_tol=1e-9):
        raise ValueError('Curve bounds must contain a whole number of positive steps')
    return [round(start+i*step, 10) for i in range(count+1)]
