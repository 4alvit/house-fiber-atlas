"""Independently validate the DC model, dimensional accounting and boundary cases."""
import csv
import json
import math
from pathlib import Path
from calculate_power import operating_point

from routing_inputs import run


def build(root, context, approved):
    ROOT = root

    def close(a,b):
        assert a is not None and b is not None and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9),(a,b)

    def main():
        design = json.loads((ROOT/'data/power-design.json').read_text())
        result = json.loads((ROOT/'data/power-results.json').read_text())
        routes = json.loads((ROOT/'data/results.json').read_text())
        assert result['parameters'] == design
        resistance = design['resistance']; limits = design['input_limits_v']; config = design['scenarios']
        bases = {b['candidate']:b for b in result['baselines']}
        assert len(bases) == len(routes['summary']) == approved['candidate_count']
        for source in routes['summary']:
            b = bases[source['id']]
            close(b['route_geometric_m'], source['fiber']['geometric_m'])
            expected = math.ceil(source['fiber']['geometric_m']*(1+design['route']['allowance_fraction'])+design['route']['service_allowance_m'])
            assert b['one_way_design_m'] == expected
            close(b['conductor_total_m'],2*expected)
            assert b['route_xyz'] == list(reversed(source['fiber']['route_xyz']))
            close(sum(math.dist(u,v) for u,v in zip(b['route_xyz'],b['route_xyz'][1:])), b['route_geometric_m'])
        expected_count = len(bases)*len(config['temperatures_c'])*len(config['source_voltages_v'])*len(config['switch_loads_w'])
        assert len(result['scenarios']) == expected_count
        keys = {(r['candidate'],r['temperature_c'],r['source_voltage_v'],r['switch_load_w']) for r in result['scenarios']}
        assert len(keys) == expected_count
        assert keys == {(c,t,v,p) for c in bases for t in config['temperatures_c'] for v in config['source_voltages_v'] for p in config['switch_loads_w']}

        def check_row(row):
            # Rebuild round-trip resistance from length and source coefficients.
            b = bases[row['candidate']]
            conductor_r = resistance['reference_ohm_per_m']*(1+resistance['temperature_coefficient_per_c']*(row['temperature_c']-resistance['reference_temperature_c']))
            loop_r = 2*b['one_way_design_m']*conductor_r+resistance['connector_loop_ohm']
            close(row['loop_resistance_ohm'], loop_r)
            if 'cable_loop_resistance_ohm' in row:
                close(row['cable_loop_resistance_ohm'],2*b['one_way_design_m']*conductor_r)
                close(row['connector_loop_resistance_ohm'],resistance['connector_loop_ohm'])
            vs,power = row['source_voltage_v'],row['switch_load_w']
            ceiling = design.get('battery',{}).get('charge_upper_v')
            if ceiling is not None:
                assert row['above_reported_charge_ceiling'] == (vs > ceiling)
            close(row['discriminant_v2'],vs*vs-4*loop_r*power)
            assert row['solution_exists'] == (vs*vs >= 4*loop_r*power)
            if not row['solution_exists']:
                assert row['input_voltage_valid'] is False
                assert all(row[k] is None for k in ['current_a','switch_voltage_v','loss_w','battery_power_w'])
                return
            i,vr = row['current_a'],row['switch_voltage_v']
            # These identities distinguish the high-voltage root from a low-voltage
            # mathematical root and catch one-way resistance or power/loss mixups.
            assert i >= 0 and vr >= vs/2 and vr <= vs
            close(i*vr,power)
            close(vs-vr,i*loop_r)
            close(row['voltage_drop_v'],i*loop_r)
            close(row['loss_w'],i*i*loop_r)
            close(row['battery_power_w'],vs*i)
            close(row['battery_power_w'],power+row['loss_w'])
            close(row['lower_voltage_margin_v'],vr-limits['min'])
            close(row['upper_voltage_margin_v'],limits['max']-vr)
            assert row['input_voltage_valid'] == (limits['min'] <= vr <= limits['max'])
            if power:
                close(row['efficiency_fraction'],power/(power+row['loss_w']))
                assert 0 < row['efficiency_fraction'] <= 1
            assert 'not evaluated' in row['poe_feasibility']

        for row in result['scenarios']+result['curve']+result['energy_examples']:
            check_row(row)
        cc = result['curve_config']
        curve_count = round((cc['max_source_v']-cc['min_source_v'])/cc['step_v'])+1
        assert len(result['curve']) == curve_count*len(config['switch_loads_w'])
        for power in config['switch_loads_w']:
            rows = [r for r in result['curve'] if r['switch_load_w'] == power]
            assert len(rows) == curve_count
            close(rows[0]['source_voltage_v'],cc['min_source_v'])
            close(rows[-1]['source_voltage_v'],cc['max_source_v'])
            for u,v in zip(rows,rows[1:]):
                close(v['source_voltage_v']-u['source_voltage_v'],cc['step_v'])
                if u['solution_exists'] and v['solution_exists']:
                    assert v['switch_voltage_v'] > u['switch_voltage_v']
                    assert v['current_a'] <= u['current_a']
                    assert v['loss_w'] <= u['loss_w']
        for candidate in bases:
            for voltage in config['source_voltages_v']:
                for power in config['switch_loads_w']:
                    rows = sorted((r for r in result['scenarios'] if (r['candidate'],r['source_voltage_v'],r['switch_load_w']) == (candidate,voltage,power)),key=lambda r:r['temperature_c'])
                    for u,v in zip(rows,rows[1:]):
                        assert v['loop_resistance_ohm'] >= u['loop_resistance_ohm']
                        if u['solution_exists'] and v['solution_exists']:
                            assert v['switch_voltage_v'] <= u['switch_voltage_v']
                            assert v['current_a'] >= u['current_a']
                            assert v['loss_w'] >= u['loss_w']

        energy = design['energy']; usable = energy['battery_capacity_kwh']*energy['usable_fraction']
        assert len(result['energy_examples']) == len(bases)*len(config['switch_loads_w'])
        for row in result['energy_examples']:
            close(row['source_voltage_v'],energy.get('example_source_voltage_v',54.))
            close(row['temperature_c'],energy.get('example_temperature_c',60))
            close(row['usable_battery_kwh'],usable)
            close(row['switch_daily_kwh'],24*row['switch_load_w']/1000)
            if row['solution_exists']:
                close(row['battery_daily_kwh'],24*row['battery_power_w']/1000)
                close(row['cable_and_connectors_daily_loss_kwh'],24*row['loss_w']/1000)
                close(row['battery_daily_kwh'],row['switch_daily_kwh']+row['cable_and_connectors_daily_loss_kwh'])
                close(row['conditional_autonomy_h']*row['battery_power_w']/1000,usable)
                assert row['conditional_autonomy_h'] <= 1000*usable/row['switch_load_w']
                close(row['pv_daily_minus_dc_draw_kwh'],energy['pv_daily_kwh']-row['battery_daily_kwh'])

        assert len(result['voltage_windows']) == len(bases)*len(config['temperatures_c'])*len(config['switch_loads_w'])
        for row in result['voltage_windows']:
            resistance_ohm = row['loop_resistance_ohm']; power = row['switch_load_w']
            assert row['boundaries_on_high_voltage_branch'] is True
            for field, boundary in [('minimum_source_v',limits['min']),('maximum_source_v',limits['max'])]:
                source = row[field]
                # At the boundary I=P/Vr and Vs=Vr+IR, derived independently.
                close(source,boundary+resistance_ohm*power/boundary)
                close(operating_point(source,power,resistance_ohm,limits)['switch_voltage_v'],boundary)
            assert operating_point(row['minimum_source_v']-.001,power,resistance_ohm,limits)['input_voltage_valid'] is False
            assert operating_point(row['minimum_source_v']+.001,power,resistance_ohm,limits)['input_voltage_valid'] is True
            assert operating_point(row['maximum_source_v']-.001,power,resistance_ohm,limits)['input_voltage_valid'] is True
            assert operating_point(row['maximum_source_v']+.001,power,resistance_ohm,limits)['input_voltage_valid'] is False

        # Explicit limits: no-load battery voltage reaches the input unchanged;
        # series wire resistance cannot protect an input from a charged battery.
        no_load = operating_point(58.4,0,.4,limits)
        close(no_load['current_a'],0)
        close(no_load['switch_voltage_v'],58.4)
        assert no_load['input_voltage_valid'] is False
        for voltage in [limits['min'],limits['max']]:
            assert operating_point(voltage,0,.4,limits)['input_voltage_valid'] is True
        assert operating_point(limits['min']-.001,0,.4,limits)['input_voltage_valid'] is False
        assert operating_point(limits['max']+.001,0,.4,limits)['input_voltage_valid'] is False
        # Known physical point: 5 A through 1 ohm leaves 45 V, delivering 225 W.
        known = operating_point(50,225,1,limits)
        close(known['current_a'],5)
        close(known['switch_voltage_v'],45)
        close(known['loss_w'],25)
        impossible = operating_point(10,26,1,limits)
        assert impossible['solution_exists'] is False and impossible['current_a'] is None
        ideal = operating_point(51.2,160,0,limits)
        close(ideal['battery_power_w'],160)
        close(ideal['loss_w'],0)
        for suffix,key in [('baselines','baselines'),('scenarios','scenarios'),('curve','curve'),('energy','energy_examples'),('voltage-windows','voltage_windows')]:
            with (ROOT/('exports/power-'+suffix+'.csv')).open() as f:
                assert len(list(csv.DictReader(f))) == len(result[key])
        verification = dict(schema='house-fiber-atlas.power-verification.v1',
                            scenario_rows=len(result['scenarios']),curve_rows=len(result['curve']),energy_rows=len(result['energy_examples']),voltage_window_rows=len(result['voltage_windows']),
                            status='passed',algebra='round-trip resistance, Ohm law, terminal power, battery power and loss identities',
                            energy='kWh conversion, daily losses and exclusive-load battery energy accounting',
                            boundaries='48/57 V inclusive; 58.4 V no-load invalid; high-voltage root, impossible load and ideal wire checked',
                            limitations='Engineering scenario only; cable certification, installation protection, battery energy allocation, converter and PoE feasibility remain separate; battery/PV energy units are user-confirmed')
        (ROOT/'exports/power-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
        print(json.dumps(verification,indent=2))
    main()


if __name__ == '__main__':
    run('verify_power', build)
