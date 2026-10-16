"""Independent checks for feeder physics, fixed minimax groups and energy scope."""
import csv
import hashlib
import json
import math
from pathlib import Path
from calculate_dual_power import solve_dc, exact_partition

from routing_inputs import run, limit_members


def build(root, context, approved):
    ROOT=root


    def close(a,b):
        assert a is not None and b is not None and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8),(a,b)


    def brute_minimum(weights):
        """Subset-sum recurrence, independent of production combination enumeration."""
        limit_members(len(weights))
        n=len(weights)
        sums=[0.0]*(1<<n)
        best=math.inf
        total=sum(weights)
        for mask in range(1<<n):
            if mask:
                bit=mask & -mask
                sums[mask]=sums[mask ^ bit]+weights[bit.bit_length()-1]
            if mask.bit_count() <= 8 and n-mask.bit_count() <= 8:
                best=min(best,max(sums[mask],total-sums[mask]))
        return best


    def verify(result_name='dual-power-results.json',geometry_name='dual-results.json',export_prefix='dual-power'):
        result=json.loads((ROOT/'data'/result_name).read_text())
        design=json.loads((ROOT/'data/design.json').read_text())
        dual=json.loads((ROOT/'data'/geometry_name).read_text())
        if 'pairs' not in dual:
            dual={'pairs':dual['scenarios'],'choices':approved['balanced_choices']}
        power=json.loads((ROOT/'data/power-design.json').read_text())
        for name,digest in result['input_sha256'].items():
            assert hashlib.sha256((ROOT/'data'/name).read_bytes()).hexdigest()==digest,name
        cfg=result['parameters']; resistance=cfg['resistance']
        assert resistance==power['resistance']
        assert cfg['source_voltages_v']==approved['source_voltages_v']
        assert cfg['battery_minimum_v']==power['battery']['minimum_v']==approved['battery_minimum_v']
        assert cfg['temperatures_c']==[25,60]
        assert cfg['camera_pse_scenarios_w']==[5,10,15.4]
        assert cfg['input_limits_v']=={'min':48,'max':57}
        assert cfg['ap_pse_reserve_w']==30 and cfg['own_power_per_switch_w']==21
        assert cfg['house_switch_count']==2 and cfg['total_network_switch_count']==approved['network_switch_count']
        assert len(set(cfg['protected_battery_branches']))==approved['protected_branch_count']
        assert result['choices']==dual.get('choices',{})
        endpoints={e['id']:e for e in design['endpoints']}
        assert len(endpoints)==approved['endpoint_count']
        assert sum(e['kind']=='ap' for e in endpoints.values())==approved['ap_count']
        assert sum(e['kind']=='camera' for e in endpoints.values())==approved['camera_count']
        unknown={eid for eid,e in endpoints.items() if e['kind'] not in ('ap','camera')}
        assert len(unknown)==approved['unknown_count']
        bases={(b['plan_id'],b['switch_id']):b for b in result['baselines']}
        groups={(g['plan_id'],g['switch_id']):g for g in result['groupings']}
        assert len(bases)==len(groups)==2*len(dual['pairs'])
        for plan in dual['pairs']:
            seen=[]
            for switch in plan['switches']:
                key=plan['id'],switch['id']
                base=bases[key]; grouping=groups[key]
                feed=next(f for f in plan['dc_feeders'] if f['switch_id']==switch['id'])
                assert set(base['endpoint_ids'])==set(switch['endpoint_ids'])
                assert base['cable_verified'] is False
                close(base['one_way_design_m'],feed['one_way_design_m'])
                close(base['conductor_total_m'],2*feed['one_way_design_m'])
                close(base['route_geometric_m'],feed['route_geometric_m'])
                if base['route_xyz']:
                    close(sum(math.dist(a,b) for a,b in zip(base['route_xyz'],base['route_xyz'][1:])),base['route_geometric_m'])
                assert base['rj45_used']+base['spare_rj45']==16
                covered=[]; used_ports=[]
                for group in grouping['groups']:
                    members=group['endpoint_ids']; covered.extend(members)
                    start=1 if group['group_id']==1 else 9
                    assert len(members)<=8
                    assert [p['endpoint_id'] for p in group['ports']]==members
                    assert [p['port'] for p in group['ports']]==list(range(start,start+len(members)))
                    assert group['spare_ports']==list(range(start+len(members),start+8))
                    used_ports.extend(p['port'] for p in group['ports'])
                    assert set(group['unknown_endpoint_ids'])==set(members)&unknown
                    for p in group['ports']:
                        assert p['actual_power_w'] is None
                        assert (p['power_status']=='unbudgeted_unknown')==(p['endpoint_id'] in unknown)
                    expected=sum(30 if endpoints[e]['kind']=='ap' else cfg['grouping_reference_camera_pse_w'] if endpoints[e]['kind']=='camera' else 0 for e in members)
                    close(group['known_pse_reference_w'],expected)
                assert len(covered)==len(set(covered)) and set(covered)==set(base['endpoint_ids'])
                assert len(used_ports)==len(set(used_ports))
                assert grouping['fixed_for_all_scenarios'] is True
                assert grouping['unbudgeted_power_w'] is None
                weights=[30 if endpoints[e]['kind']=='ap' else cfg['grouping_reference_camera_pse_w'] if endpoints[e]['kind']=='camera' else 0 for e in base['endpoint_ids']]
                close(grouping['exact_minimax_group_pse_w'],brute_minimum(weights))
                close(max(g['known_pse_reference_w'] for g in grouping['groups']),brute_minimum(weights))
                seen.extend(covered)
            assert len(seen)==approved['endpoint_count'] and set(seen)==set(endpoints)

        expected_rows=len(bases)*2*4*3
        assert len(result['scenarios'])==expected_rows
        rowmap={}
        for row in result['scenarios']:
            key=row['plan_id'],row['switch_id']; base=bases[key]; grouping=groups[key]
            camera=row['camera_pse_scenario_w']; t=row['temperature_c']; vs=row['source_voltage_v']
            rowkey=(*key,t,vs,camera)
            assert rowkey not in rowmap; rowmap[rowkey]=row
            cable_r=2*base['one_way_design_m']*resistance['reference_ohm_per_m']*(1+resistance['temperature_coefficient_per_c']*(t-resistance['reference_temperature_c']))
            r=cable_r+resistance['connector_loop_ohm']
            close(row['cable_loop_resistance_ohm'],cable_r); close(row['loop_resistance_ohm'],r)
            pse=30*len(base['ap_ids'])+camera*len(base['camera_ids'])
            p=21+pse
            close(row['known_pse_w'],pse); close(row['switch_load_w'],p)
            assert row['unbudgeted_power_w'] is None and row['full_budget_status']=='incomplete'
            assert set(row['unbudgeted_endpoint_ids'])==set(base['endpoint_ids'])&unknown
            disc=vs*vs-4*r*p
            close(row['discriminant_v2'],disc)
            assert row['solution_exists']==(disc>=0)
            if disc<0:
                assert row['known_scope_valid'] is False
                continue
            # Independent voltage root plus conservation identities.
            vr=(vs+math.sqrt(disc))/2
            close(row['switch_voltage_v'],vr)
            current=p/vr
            close(row['current_a'],current); close(row['voltage_drop_v'],current*r)
            close(row['loss_w'],current*current*r)
            close(row['battery_power_w'],p+current*current*r)
            assert row['input_voltage_valid']==(48<=vr<=57)
            for eg,g in zip(row['groups'],grouping['groups']):
                assert eg['endpoint_ids']==g['endpoint_ids'] and eg['ports']==g['ports']
                group_p=sum(30 if endpoints[e]['kind']=='ap' else camera if endpoints[e]['kind']=='camera' else 0 for e in g['endpoint_ids'])
                close(eg['known_pse_w'],group_p); close(eg['known_current_a'],group_p/vr)
                close(eg['known_current_margin_a'],1.4-group_p/vr)
                assert eg['known_current_valid']==(group_p/vr<=1.4+1e-12)
                assert eg['unknown_power_w'] is None
                for port in eg['port_currents']:
                    eid=port['endpoint_id']
                    if eid in unknown:
                        assert port['pse_w'] is None and port['current_a'] is None
                    else:
                        expected=30 if endpoints[eid]['kind']=='ap' else camera
                        close(port['pse_w'],expected); close(port['current_a'],expected/vr)
            assert row['poe_groups_valid']==all(g['known_current_valid'] for g in row['groups'])
            close(row['known_total_poe_current_a'],pse/vr)
            assert row['poe_total_valid']==(pse/vr<=2.8+1e-12)
            assert row['poe_per_port_valid']==(row['maximum_known_port_current_a']<=.6+1e-12)
            assert row['known_scope_valid']==all(row[k] for k in ['input_voltage_valid','poe_groups_valid','poe_per_port_valid','poe_total_valid'])
            weights=[30 if endpoints[e]['kind']=='ap' else camera if endpoints[e]['kind']=='camera' else 0 for e in base['endpoint_ids']]
            # Values repeat across voltage and temperature; subset recurrence only once.
            if t==25 and vs==48:
                close(row['optimal_max_group_pse_w'],brute_minimum(weights))
            close(row['fixed_max_group_pse_w']-row['optimal_max_group_pse_w'],row['fixed_group_gap_w'])
            assert row['fixed_group_gap_w']>=-1e-8
            if camera==cfg['grouping_reference_camera_pse_w']: close(row['fixed_group_gap_w'],0)
            if vs==48: assert row['input_voltage_valid'] is False
        for key in bases:
            for vs in cfg['source_voltages_v']:
                for c in cfg['camera_pse_scenarios_w']:
                    cool=rowmap[(*key,25,vs,c)]; hot=rowmap[(*key,60,vs,c)]
                    assert hot['loop_resistance_ohm']>cool['loop_resistance_ohm']
                    if hot['solution_exists']:
                        assert hot['switch_voltage_v']<cool['switch_voltage_v']
                        assert hot['loss_w']>cool['loss_w']
        assert len(result['energy_combined'])==len(dual['pairs'])*2*4*3
        for energy in result['energy_combined']:
            rows=[rowmap[(energy['plan_id'],sid,energy['temperature_c'],energy['source_voltage_v'],energy['camera_pse_scenario_w'])] for sid in energy['switch_ids']]
            assert len(rows)==2
            close(energy['two_house_switch_load_w'],approved['house_own_power_w']+approved['ap_reference_power_w']+approved['camera_count']*energy['camera_pse_scenario_w'])
            close(energy['battery_power_w'],sum(r['battery_power_w'] for r in rows))
            close(energy['feeder_loss_w'],sum(r['loss_w'] for r in rows))
            close(energy['daily_kwh'],energy['battery_power_w']*24/1000)
            assert energy['known_scope_valid']==all(r['known_scope_valid'] for r in rows)
            assert set(energy['unbudgeted_endpoint_ids'])==unknown
            for field in ['unbudgeted_power_w','shed_switch_power_w','controller_and_conversion_power_w','nas_and_other_shed_power_w']:
                assert energy[field] is None
            assert energy['full_budget_status']=='incomplete'
        assert len(result['voltage_windows'])==len(bases)*2*3
        for window in result['voltage_windows']:
            row=rowmap[(window['plan_id'],window['switch_id'],window['temperature_c'],54,window['camera_pse_scenario_w'])]
            expected=max(48,row['fixed_max_group_pse_w']/1.4,row['known_pse_w']/2.8,
                         max(p['pse_w'] or 0 for g in row['groups'] for p in g['port_currents'])/.6)
            close(window['minimum_receiving_v_for_known_limits'],expected)
            close(window['minimum_source_v_for_known_limits'],expected+window['loop_resistance_ohm']*row['switch_load_w']/expected)
            assert window['any_valid_receiving_voltage']==(expected<=57)

        def valid_limit(base, grouping, source, temperature, camera, optimal=False, extra=0, extra_group=None):
            r=2*base['one_way_design_m']*resistance['reference_ohm_per_m']*(1+resistance['temperature_coefficient_per_c']*(temperature-resistance['reference_temperature_c']))+resistance['connector_loop_ohm']
            a=len(base['ap_ids']); c=len(base['camera_ids'])
            pse=30*a+camera*c
            disc=source**2-4*r*(21+pse+extra)
            if disc<0: return False
            v=(source+math.sqrt(disc))/2
            group_p=[sum(30 if endpoints[e]['kind']=='ap' else camera if endpoints[e]['kind']=='camera' else 0 for e in g['endpoint_ids'])+(extra if g['group_id']==extra_group else 0) for g in grouping['groups']]
            maximum=brute_minimum([30 if endpoints[e]['kind']=='ap' else camera if endpoints[e]['kind']=='camera' else 0 for e in base['endpoint_ids']]) if optimal else max(group_p)
            return 48<=v<=57 and maximum<=1.4*v+1e-8 and pse+extra<=2.8*v+1e-8 and max(30 if a else 0,camera if c else 0)<=.6*v+1e-8

        assert len(result['uniform_camera_limits'])==len(bases)*4
        for cap in result['uniform_camera_limits']:
            key=cap['plan_id'],cap['switch_id']; base=bases[key]; grouping=groups[key]
            for field,optimal in [('fixed_map_uniform_camera_limit_pse_w',False),('regrouped_uniform_camera_limit_pse_w',True)]:
                limit=cap[field]
                args=(base,grouping,cap['source_voltage_v'],cap['temperature_c'])
                if limit is None:
                    assert not valid_limit(*args,0,optimal)
                else:
                    assert valid_limit(*args,limit,optimal)
                    assert not valid_limit(*args,limit+1e-5,optimal)
            assert cap['other_endpoint_power_w'] is None
        assert len(result['unbudgeted_headroom_bounds'])==len(bases)*8
        for headroom in result['unbudgeted_headroom_bounds']:
            key=headroom['plan_id'],headroom['switch_id']; base=bases[key]; grouping=groups[key]
            args=(base,grouping,headroom['source_voltage_v'],headroom['temperature_c'],10)
            assert headroom['baseline_known_scope_valid']==valid_limit(*args)
            limit=headroom['additional_pse_upper_bound_w']
            if limit is None: assert not headroom['baseline_known_scope_valid']
            else:
                assert valid_limit(*args,extra=limit,extra_group=headroom['group_id'])
                assert not valid_limit(*args,extra=limit+1e-5,extra_group=headroom['group_id'])

        # Boundary and pathological inputs beyond this particular geometry.
        close(solve_dc(50,225,1)['current_a'],5)
        close(solve_dc(50,225,1)['switch_voltage_v'],45)
        assert solve_dc(10,26,1)['solution_exists'] is False
        assert solve_dc(58.4,0,.4)['input_voltage_valid'] is False
        for v in [48,57]: assert solve_dc(v,0,.4)['input_voltage_valid'] is True
        close(solve_dc(54,100,0)['battery_power_w'],100)
        for args in [(0,1,1),(54,-1,1),(54,1,-1)]:
            try: solve_dc(*args)
            except ValueError: pass
            else: raise AssertionError(args)
        fake=[{'id':str(i),'kind':'ap'} for i in range(17)]
        try: exact_partition(fake,15.4)
        except ValueError: pass
        else: raise AssertionError('17-port assignment accepted')
        for suffix,key in [('feeders','baselines'),('groups','groupings'),('scenarios','scenarios'),('energy','energy_combined'),('voltage-windows','voltage_windows'),('camera-limits','uniform_camera_limits'),('headroom-bounds','unbudgeted_headroom_bounds')]:
            with (ROOT/f'exports/{export_prefix}-{suffix}.csv').open() as f:
                assert len(list(csv.DictReader(f)))==len(result[key])
        print(json.dumps(dict(status='passed',dataset=result_name,plans=len(dual['pairs']),independent_feeders=len(bases),
                              checked_scenarios=len(rowmap),combined_energy_rows=len(result['energy_combined']),
                              exact_minimax='independent subset-sum enumeration',
                              physics='round-trip resistance, high-voltage root, I*V, I²R, conservation, temperature and boundaries',
                              power_scope=approved['narrative_243_38'],
                              capacity='independent feasibility and epsilon-beyond-limit failures; non-additive headroom bounds checked',
                              full_budget_status='incomplete'),indent=2))
    verify()
    if (ROOT / 'data/dual-balanced-power-results.json').exists():
        verify('dual-balanced-power-results.json', 'dual-balanced-alternatives.json', 'dual-balanced-power')


if __name__ == '__main__':
    run('verify_dual_power', build)
