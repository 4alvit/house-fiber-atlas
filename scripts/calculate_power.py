"""Calculate an explicitly selected, separate two-conductor DC supply scenario.

The existing calculation API and reference assumptions are preserved. The CLI
reads only named inputs and writes a new private snapshot outside the checkout.
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

if __package__:
    from .numerical.dc import inclusive_values, loop_resistance, operating_point
    from .private_io import encode, load_json, read_regular, write_outputs
else:
    from numerical.dc import inclusive_values, loop_resistance, operating_point
    from private_io import encode, load_json, read_regular, write_outputs

ROOT = Path(__file__).resolve().parents[1]
MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_RESULT_ROWS = 100_000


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


def validate_expansion(design, routes):
    """Bound generated tables before the unchanged model allocates them."""
    pending = [(design, 0), (routes, 0)]
    while pending:
        value, depth = pending.pop()
        if depth > 64:
            raise ValueError('Input nesting exceeds limit')
        if isinstance(value, dict):
            pending.extend((item, depth + 1) for item in value.values())
        elif isinstance(value, list):
            pending.extend((item, depth + 1) for item in value)
        elif isinstance(value, float) and not math.isfinite(value):
            raise ValueError('Input contains a nonfinite number')
    settings = design['scenarios']
    groups = [routes['summary'], settings['temperatures_c'],
              settings['source_voltages_v'], settings['switch_loads_w']]
    if any(not isinstance(group, list) or not group for group in groups):
        raise ValueError('Scenario arrays must be nonempty')
    curve = design.get('curve', {})
    start = curve.get('min_source_v', settings.get('curve_min_source_v', 46))
    stop = curve.get('max_source_v', settings.get('curve_max_source_v', 60))
    step = curve.get('step_v', settings.get('curve_step_v', .1))
    if any(type(value) not in (int, float) or not math.isfinite(value)
           for value in (start, stop, step)) or step <= 0 or stop < start:
        raise ValueError('Curve requires finite increasing bounds and a positive step')
    curve_steps = (stop - start) / step
    if not math.isfinite(curve_steps) or curve_steps > MAX_RESULT_ROWS:
        raise ValueError('Curve exceeds result limit')
    count, temperatures, voltages, loads = map(len, groups)
    rows = (count + count * temperatures * voltages * loads
            + (math.ceil(curve_steps) + 1) * loads
            + count * loads + count * temperatures * loads)
    if rows > MAX_RESULT_ROWS:
        raise ValueError('Scenario expansion exceeds result limit')


def csv_bytes(rows):
    flat = [{key: value for key, value in row.items()
             if not isinstance(value, (list, dict, tuple))} for row in rows]
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(flat[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(flat)
    return buffer.getvalue().encode()


def run_power(design_path, routes_path, output):
    raw = {'design': read_regular(design_path, MAX_INPUT_BYTES),
           'routes': read_regular(routes_path, MAX_INPUT_BYTES)}
    design, routes = (load_json(raw[key]) for key in ('design', 'routes'))
    validate_expansion(design, routes)
    result = calculate(design, routes)
    outputs = {'power-results.json': encode(result)}
    for suffix, key in [('baselines', 'baselines'), ('scenarios', 'scenarios'),
                        ('curve', 'curve'), ('energy', 'energy_examples'),
                        ('voltage-windows', 'voltage_windows')]:
        outputs['power-' + suffix + '.csv'] = csv_bytes(result[key])
    receipt = {'schema': 'atlas.power-calculation-receipt.v1',
               'inputs': {key: hashlib.sha256(data).hexdigest() for key, data in raw.items()},
               'outputs': {key: hashlib.sha256(data).hexdigest() for key, data in outputs.items()},
               'rows': {key: len(result[key]) for key in ('baselines', 'scenarios', 'curve',
                                                         'energy_examples', 'voltage_windows')}}
    outputs['power-receipt.json'] = encode(receipt)
    write_outputs(output, outputs)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--design', required=True)
    parser.add_argument('--routes', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    receipt = run_power(args.design, args.routes, args.output)
    print(json.dumps(receipt['rows'], indent=2))


if __name__ == '__main__':
    main()
