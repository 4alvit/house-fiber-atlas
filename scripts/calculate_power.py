"""Model a separate two-conductor DC supply along the provisional shed/house route.

Input: data/power-design.json. Resistance keys are reference_ohm_per_m,
reference_temperature_c, temperature_coefficient_per_c, connector_loop_ohm.
The cable is not allocated to the fiber conduit. A shared geometric route is
only a length proxy, and the battery is provisionally at the shed switch.
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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


def csv_write(path, rows):
    flat = [{k:v for k,v in row.items() if not isinstance(v,(list,dict,tuple))} for row in rows]
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(flat[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(flat)


def calculate(design, routes):
    resistance = design['resistance']; limits = design['input_limits_v']
    route = design['route']; settings = design['scenarios']; energy = design['energy']
    if not 0 < energy['usable_fraction'] <= 1 or energy['battery_capacity_kwh'] <= 0 or energy['pv_daily_kwh'] < 0:
        raise ValueError('Invalid energy scenario')
    if limits['min'] >= limits['max']:
        raise ValueError('Invalid receiving-voltage limits')
    baselines = []
    for source in routes['summary']:
        geometric = source['fiber']['geometric_m']
        length = math.ceil(geometric*(1+route['allowance_fraction'])+route['service_allowance_m'])
        baselines.append(dict(candidate=source['id'], name=source['name'],
                              route_geometric_m=geometric, one_way_design_m=length,
                              conductor_total_m=2*length,
                              route_reference='data/results.json:summary/'+source['id']+'/fiber',
                              route_xyz=list(reversed(source['fiber']['route_xyz'])),
                              route_status='length proxy for separate electrical installation; not assigned to fiber conduit',
                              battery_anchor_status='provisionally co-located with shed switch; actual battery coordinate unmeasured'))
    scenarios = []
    for b in baselines:
        for temperature in settings['temperatures_c']:
            cable_r, loop_r = loop_resistance(b['one_way_design_m'], temperature, resistance)
            for voltage in settings['source_voltages_v']:
                for power in settings['switch_loads_w']:
                    scenarios.append(dict(candidate=b['candidate'], one_way_design_m=b['one_way_design_m'],
                                          temperature_c=temperature, cable_loop_resistance_ohm=cable_r,
                                          connector_loop_resistance_ohm=resistance['connector_loop_ohm'],
                                          **operating_point(voltage,power,loop_r,limits)))
    curve_config = design.get('curve', {'candidate':'V1','temperature_c':60,
                                      'min_source_v':settings.get('curve_min_source_v',46),
                                      'max_source_v':settings.get('curve_max_source_v',60),
                                      'step_v':settings.get('curve_step_v',.1)})
    curve_base = next(b for b in baselines if b['candidate'] == curve_config['candidate'])
    cable_r, loop_r = loop_resistance(curve_base['one_way_design_m'],curve_config['temperature_c'],resistance)
    curves = []
    for power in settings['switch_loads_w']:
        for voltage in inclusive_values(curve_config['min_source_v'],curve_config['max_source_v'],curve_config['step_v']):
            curves.append(dict(candidate=curve_base['candidate'],one_way_design_m=curve_base['one_way_design_m'],
                               temperature_c=curve_config['temperature_c'],
                               cable_loop_resistance_ohm=cable_r,
                               connector_loop_resistance_ohm=resistance['connector_loop_ohm'],
                               **operating_point(voltage,power,loop_r,limits)))
    energy_voltage = energy.get('example_source_voltage_v',54.)
    energy_temperature = energy.get('example_temperature_c',60)
    usable = energy['battery_capacity_kwh']*energy['usable_fraction']
    examples = []
    for b in baselines:
        _, loop_r = loop_resistance(b['one_way_design_m'],energy_temperature,resistance)
        for power in settings['switch_loads_w']:
            point = operating_point(energy_voltage,power,loop_r,limits)
            draw = point['battery_power_w']
            daily = 24*draw/1000 if draw is not None else None
            examples.append(dict(candidate=b['candidate'],one_way_design_m=b['one_way_design_m'],
                                 temperature_c=energy_temperature,**point,
                                 battery_capacity_kwh=energy['battery_capacity_kwh'],
                                 usable_battery_kwh=usable, usable_fraction=energy['usable_fraction'],
                                 switch_daily_kwh=24*power/1000,
                                 battery_daily_kwh=daily,
                                 cable_and_connectors_daily_loss_kwh=24*point['loss_w']/1000 if draw is not None else None,
                                 conditional_autonomy_h=1000*usable/draw if draw else None,
                                 pv_daily_kwh=energy['pv_daily_kwh'],
                                 pv_daily_minus_dc_draw_kwh=energy['pv_daily_kwh']-daily if daily is not None else None,
                                 units_status=energy.get('units_status','unconfirmed scenario'),
                                 applicability='hypothetical allocation of usable battery to this DC load only; other loads and conversion/charging losses excluded; not a system autonomy prediction'))
    ceiling = design.get('battery',{}).get('charge_upper_v')
    for row in scenarios+curves+examples:
        row['above_reported_charge_ceiling'] = row['source_voltage_v'] > ceiling if ceiling is not None else None
        row['source_voltage_status'] = ('counterexample above user-reported charge ceiling, not actual battery voltage'
                                        if row['above_reported_charge_ceiling'] else
                                        'hypothetical operating voltage; not a live battery measurement')
    windows=[]
    for b in baselines:
        for temperature in settings['temperatures_c']:
            _, loop_r = loop_resistance(b['one_way_design_m'],temperature,resistance)
            for power in settings['switch_loads_w']:
                windows.append(dict(candidate=b['candidate'],temperature_c=temperature,switch_load_w=power,
                                    loop_resistance_ohm=loop_r,
                                    minimum_source_v=limits['min']+loop_r*power/limits['min'],
                                    maximum_source_v=limits['max']+loop_r*power/limits['max'],
                                    boundaries_on_high_voltage_branch=loop_r*power <= limits['min']**2,
                                    scope='static receiver-voltage limits only; not recommended pack charge limits or full-power PoE guarantee'))
    return dict(schema='house-fiber-atlas.power-results.v1', design_reference='data/power-design.json',
                parameters=design, baselines=baselines,scenarios=scenarios,curve=curves,
                curve_config=curve_config,energy_examples=examples,voltage_windows=windows,
                caveats=[
                    'AWG12 pure copper is an engineering assumption until actual cable construction and resistance are verified.',
                    'Route length reuses the fiber geometry only. Electrical route, protection and conduit are a separate installation design.',
                    'Battery location is provisionally the shed switch location, not a measured battery location.',
                    'Constant-power high-voltage root is a static model; startup, transients, regulator and protection behavior are not established.',
                    'Receiving voltage within 48–57 V does not establish PoE budget, compatible power input or whole-installation suitability.',
                    'User-confirmed battery energy is in kWh and solar yield in kWh/day, not battery power capability or constant PV power.',
                    'Autonomy allocates the assumed usable battery exclusively to this load and excludes all other loads and conversion/charging losses.' ])


def main():
    design = json.loads((ROOT/'data/power-design.json').read_text())
    routes = json.loads((ROOT/'data/results.json').read_text())
    result = calculate(design,routes)
    (ROOT/'data/power-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for suffix,key in [('baselines','baselines'),('scenarios','scenarios'),('curve','curve'),('energy','energy_examples'),('voltage-windows','voltage_windows')]:
        csv_write(ROOT/('exports/power-'+suffix+'.csv'),result[key])
    print(json.dumps({'baselines':[{k:b[k] for k in ['candidate','route_geometric_m','one_way_design_m']} for b in result['baselines']],
                      'scenario_count':len(result['scenarios']),'curve_count':len(result['curve']),
                      'energy_examples':len(result['energy_examples'])},indent=2))


if __name__ == '__main__':
    main()
