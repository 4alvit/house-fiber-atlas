"""Two independent house DC feeders; scenario power is at PSE, never PD.

The fixed port map minimizes the larger 8-port group at the 10 W camera
scenario. Unbudgeted endpoints occupy ports but have unknown demand, not 0 W.
This calculation neither sizes protection nor authorizes an installation.
"""
raise SystemExit('Historical private battery observations and branch inventory are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_VOLTAGES = [48.0, 'REQUIRES_PRIVATE_BATTERY_REFERENCE_V', 54.0, 'REQUIRES_PRIVATE_BATTERY_UPPER_V']
TEMPERATURES = [25.0, 60.0]
CAMERA_PSE_SCENARIOS = [5.0, 10.0, 15.4]
AP_PSE_RESERVE_W = 30.0
OWN_POWER_W = 21.0
INPUT_MIN_V, INPUT_MAX_V = 48.0, 57.0
GROUP_LIMIT_A, PORT_LIMIT_A, TOTAL_LIMIT_A = 1.4, 0.6, 2.8


def demand(endpoint, camera_w):
    if endpoint['kind'] == 'ap':
        return AP_PSE_RESERVE_W
    if endpoint['kind'] == 'camera':
        return camera_w
    return None


def exact_partition(endpoints, camera_w):
    """Enumerate all capacity-valid splits, quotienting group-swap symmetry."""
    endpoints = sorted(endpoints, key=lambda e: e['id'])
    n = len(endpoints)
    if not 1 <= n <= 16:
        raise ValueError(f'A switch must have 1..16 assigned endpoints, got {n}')
    weights = [demand(e, camera_w) for e in endpoints]
    # Zero is used only in the objective, not as an asserted endpoint load.
    total = sum(w for w in weights if w is not None)
    unknown_total = sum(w is None for w in weights)
    best = None
    best_indices = None
    for count in range(max(1, n-8), min(8, n)+1):
        for rest in itertools.combinations(range(1, n), count-1):
            indices = (0,)+rest
            power = sum(weights[i] for i in indices if weights[i] is not None)
            unknown_count = sum(weights[i] is None for i in indices)
            score = (round(max(power, total-power), 9),
                     abs(2*unknown_count-unknown_total), abs(2*count-n),
                     tuple(endpoints[i]['id'] for i in indices))
            if best is None or score < best:
                best, best_indices = score, set(indices)
    groups = [[e for i, e in enumerate(endpoints) if (i in best_indices) == keep]
              for keep in (True, False)]
    return groups, best[0]


def resistance_for(length_m, temperature_c, spec):
    if length_m <= 0 or spec['reference_ohm_per_m'] <= 0 or spec['connector_loop_ohm'] < 0:
        raise ValueError('Invalid feeder geometry or resistance')
    conductor_r = spec['reference_ohm_per_m'] * (1+spec['temperature_coefficient_per_c'] *
                                               (temperature_c-spec['reference_temperature_c']))
    if conductor_r <= 0:
        raise ValueError('Invalid resistance at temperature')
    cable_r = 2*length_m*conductor_r
    return cable_r, cable_r+spec['connector_loop_ohm']


def solve_dc(source_v, power_w, loop_r):
    """High-voltage root of P=I(Vs-I*R); purely static constant-power model."""
    if source_v <= 0 or power_w < 0 or loop_r < 0:
        raise ValueError('Invalid constant-power inputs')
    discriminant = source_v**2-4*loop_r*power_w
    result = {'discriminant_v2': discriminant, 'solution_exists': discriminant >= 0}
    if discriminant < 0:
        return dict(result, current_a=None, switch_voltage_v=None, voltage_drop_v=None,
                    loss_w=None, battery_power_w=None, input_voltage_valid=False,
                    lower_voltage_margin_v=None, upper_voltage_margin_v=None)
    current = 2*power_w/(source_v+math.sqrt(discriminant))
    received = source_v-current*loop_r
    return dict(result, current_a=current, switch_voltage_v=received,
                voltage_drop_v=source_v-received, loss_w=current**2*loop_r,
                battery_power_w=source_v*current,
                input_voltage_valid=INPUT_MIN_V <= received <= INPUT_MAX_V,
                lower_voltage_margin_v=received-INPUT_MIN_V,
                upper_voltage_margin_v=INPUT_MAX_V-received)


def make_grouping(plan_id, switch_id, endpoints, reference_camera_w=10.0):
    partition, optimum = exact_partition(endpoints, reference_camera_w)
    groups = []
    for index, members in enumerate(partition):
        start = index*8+1
        ports = [dict(port=start+j, endpoint_id=e['id'], kind=e['kind'],
                      power_status=('ap_pse_reserve' if e['kind'] == 'ap' else
                                    'camera_pse_scenario' if e['kind'] == 'camera' else
                                    'unbudgeted_unknown'),
                      actual_power_w=None)
                 for j, e in enumerate(members)]
        groups.append(dict(group_id=index+1, endpoint_ids=[e['id'] for e in members],
                           known_pse_reference_w=sum(demand(e,reference_camera_w) or 0 for e in members),
                           unknown_endpoint_ids=[e['id'] for e in members if demand(e,0) is None],
                           ports=ports, spare_ports=list(range(start+len(members),start+8))))
    return dict(plan_id=plan_id, switch_id=switch_id,
                design_camera_pse_w=reference_camera_w, ap_pse_reserve_w=AP_PSE_RESERVE_W,
                fixed_for_all_scenarios=True, exact_minimax_group_pse_w=optimum,
                port_numbering_status='planned groups ports1-8 and9-16; confirm physical power-group mapping before installation',
                optimizer='exact enumeration; minimize known maximum group PSE power, then balance unknown ports and port count; deterministic ID tie-break',
                groups=groups,
                unbudgeted_endpoint_ids=[e['id'] for e in endpoints if demand(e,0) is None],
                unbudgeted_power_w=None,
                unknown_objective_note='unknown endpoints occupy slots; their demand is excluded from optimization, never asserted to be zero')


def calculate(design, dual, power, reference_camera_w=10.0):
    endpoints = {e['id']:e for e in design['endpoints']}
    if len(endpoints) != 24:
        raise ValueError('This revision expects 24 endpoints')
    resistance = power['resistance']
    baselines, groupings, scenarios, combined, windows = [], [], [], [], []
    parameters = dict(source_voltages_v=SOURCE_VOLTAGES, temperatures_c=TEMPERATURES,
                      camera_pse_scenarios_w=CAMERA_PSE_SCENARIOS,
                      camera_scenario_basis='PSE output watts per camera, hypothetical; excludes any further PD-to-PSE conversion',
                      ap_pse_reserve_w=AP_PSE_RESERVE_W, own_power_per_switch_w=OWN_POWER_W,
                      input_limits_v={'min':INPUT_MIN_V,'max':INPUT_MAX_V},
                      group_current_limit_a=GROUP_LIMIT_A, port_current_limit_a=PORT_LIMIT_A,
                      total_poe_current_limit_a=TOTAL_LIMIT_A, group_capacity_ports=8,
                      poe_voltage_assumption='PoE output voltage approximated by received DC-input voltage; internal PSE voltage drop unmodeled',
                      resistance=resistance, battery_charge_upper_v='REQUIRES_PRIVATE_BATTERY_UPPER_V',
                      battery_minimum_v=power['battery']['minimum_v'],
                      battery_operating_range_source='Reviewed battery operating range is held in the private archive; startup/transient voltage remains unverified',
                      grouping_reference_camera_pse_w=reference_camera_w,
                      battery_capacity_kwh=power['energy']['battery_capacity_kwh'],
                      sunny_day_pv_up_to_kwh=power['energy']['pv_daily_kwh'],
                      house_switch_count=2, total_network_switch_count='REQUIRES_PRIVATE_NETWORK_SWITCH_COUNT',
                      protected_battery_branches='REQUIRES_PRIVATE_PROTECTED_BRANCH_INVENTORY',
                      full_budget_status='incomplete: other endpoint power, actual camera models and shed/controller/server loads unknown')
    for plan in dual['pairs']:
        switches = plan['switches']
        if len(switches) != 2:
            raise ValueError('Exactly two house switches required')
        assigned = [e for switch in switches for e in switch['endpoint_ids']]
        if len(assigned) != len(set(assigned)) or set(assigned) != set(endpoints):
            raise ValueError(f"Invalid endpoint coverage for {plan['id']}")
        feeders = {f['switch_id']:f for f in plan['dc_feeders']}
        if set(feeders) != {s['id'] for s in switches}:
            raise ValueError('Feeder IDs must match switch IDs')
        plan_rows = []
        for switch in switches:
            feed = feeders[switch['id']]
            members = [endpoints[e] for e in sorted(switch['endpoint_ids'])]
            base = dict(plan_id=plan['id'],switch_id=switch['id'],
                        location_id=switch.get('candidate_id',switch['id']),
                        endpoint_ids=[e['id'] for e in members], rj45_used=len(members),
                        spare_rj45=16-len(members),
                        ap_ids=[e['id'] for e in members if e['kind']=='ap'],
                        camera_ids=[e['id'] for e in members if e['kind']=='camera'],
                        route_geometric_m=feed['route_geometric_m'],
                        one_way_design_m=feed['one_way_design_m'],
                        conductor_total_m=2*feed['one_way_design_m'], route_xyz=feed.get('route_xyz'),
                        route_status='independent dedicated feeder; route/length provisional from geometry, no shared return assumed',
                        cable_verified=False)
            baselines.append(base)
            grouping = make_grouping(plan['id'],switch['id'],members,reference_camera_w)
            groupings.append(grouping)
            for camera_w in CAMERA_PSE_SCENARIOS:
                groups = []
                for group in grouping['groups']:
                    powers = [dict(endpoint_id=eid,pse_w=demand(endpoints[eid],camera_w))
                              for eid in group['endpoint_ids']]
                    groups.append(dict(group_id=group['group_id'],endpoint_ids=group['endpoint_ids'],
                                       ports=group['ports'], endpoint_powers=powers,
                                       known_pse_w=sum(p['pse_w'] for p in powers if p['pse_w'] is not None),
                                       unknown_endpoint_ids=group['unknown_endpoint_ids'],unknown_power_w=None))
                known_pse = sum(g['known_pse_w'] for g in groups)
                total_load = OWN_POWER_W+known_pse
                max_group = max(g['known_pse_w'] for g in groups)
                max_port = max((demand(e,camera_w) or 0 for e in members),default=0)
                _, scenario_optimum = exact_partition(members,camera_w)
                receiving_min = max(INPUT_MIN_V,max_group/GROUP_LIMIT_A,
                                    max_port/PORT_LIMIT_A,known_pse/TOTAL_LIMIT_A)
                for temperature in TEMPERATURES:
                    cable_r,loop_r = resistance_for(base['one_way_design_m'],temperature,resistance)
                    windows.append(dict(plan_id=plan['id'],switch_id=switch['id'],temperature_c=temperature,
                                        camera_pse_scenario_w=camera_w,loop_resistance_ohm=loop_r,
                                        minimum_receiving_v_for_known_limits=receiving_min,
                                        any_valid_receiving_voltage=receiving_min <= INPUT_MAX_V,
                                        minimum_source_v_for_known_limits=receiving_min+loop_r*total_load/receiving_min,
                                        boundary_on_high_voltage_branch=loop_r*total_load <= receiving_min**2,
                                        scope='fixed port map, budgeted subset only; not a battery charge/cutoff recommendation'))
                    for source in SOURCE_VOLTAGES:
                        point = solve_dc(source,total_load,loop_r)
                        received = point['switch_voltage_v']
                        evaluated = []
                        for group in groups:
                            current = group['known_pse_w']/received if received else None
                            port_currents = [dict(**p,current_a=p['pse_w']/received if p['pse_w'] is not None and received else None)
                                             for p in group['endpoint_powers']]
                            evaluated.append(dict(**group, known_current_a=current,
                                                  current_limit_a=GROUP_LIMIT_A,
                                                  known_current_margin_a=GROUP_LIMIT_A-current if current is not None else None,
                                                  known_current_valid=current is not None and current <= GROUP_LIMIT_A+1e-12,
                                                  port_currents=port_currents))
                        groups_ok = all(g['known_current_valid'] for g in evaluated)
                        port_i = max_port/received if received else None
                        total_i = known_pse/received if received else None
                        ports_ok = port_i is not None and port_i <= PORT_LIMIT_A+1e-12
                        total_ok = total_i is not None and total_i <= TOTAL_LIMIT_A+1e-12
                        row = dict(plan_id=plan['id'],switch_id=switch['id'],location_id=base['location_id'],
                                   one_way_design_m=base['one_way_design_m'],temperature_c=temperature,
                                   source_voltage_v=source,camera_pse_scenario_w=camera_w,
                                   own_power_w=OWN_POWER_W,known_pse_w=known_pse,switch_load_w=total_load,
                                   cable_loop_resistance_ohm=cable_r,
                                   connector_loop_resistance_ohm=resistance['connector_loop_ohm'],
                                   loop_resistance_ohm=loop_r,**point,
                                   groups=evaluated,poe_groups_valid=groups_ok,
                                   maximum_known_port_current_a=port_i,poe_per_port_valid=ports_ok,
                                   known_total_poe_current_a=total_i,poe_total_valid=total_ok,
                                   optimal_max_group_pse_w=scenario_optimum,
                                   fixed_max_group_pse_w=max_group,fixed_group_gap_w=max_group-scenario_optimum,
                                   known_scope_valid=point['input_voltage_valid'] and groups_ok and ports_ok and total_ok,
                                   unbudgeted_endpoint_ids=grouping['unbudgeted_endpoint_ids'],
                                   unbudgeted_power_w=None,full_budget_status='incomplete',
                                   power_basis='21W switch reserve plus AP30W PSE reserves and camera PSE scenarios; other endpoint demand omitted as unknown',
                                   applicability='static hypothetical subset, not measured consumption or approval for full load')
                        scenarios.append(row)
                        plan_rows.append(row)
        for temperature,source,camera_w in itertools.product(TEMPERATURES,SOURCE_VOLTAGES,CAMERA_PSE_SCENARIOS):
            rows = [r for r in plan_rows if (r['temperature_c'],r['source_voltage_v'],r['camera_pse_scenario_w'])==(temperature,source,camera_w)]
            assert len(rows)==2
            solved = all(r['solution_exists'] for r in rows)
            battery_w = sum(r['battery_power_w'] for r in rows) if solved else None
            combined.append(dict(plan_id=plan['id'],temperature_c=temperature,source_voltage_v=source,
                                 camera_pse_scenario_w=camera_w,switch_ids=[r['switch_id'] for r in rows],
                                 two_house_switch_load_w=sum(r['switch_load_w'] for r in rows),
                                 battery_power_w=battery_w,
                                 feeder_loss_w=sum(r['loss_w'] for r in rows) if solved else None,
                                 daily_kwh=24*battery_w/1000 if solved else None,
                                 known_scope_valid=all(r['known_scope_valid'] for r in rows),
                                 unbudgeted_endpoint_ids=sorted(e for r in rows for e in r['unbudgeted_endpoint_ids']),
                                 unbudgeted_power_w=None,shed_switch_power_w=None,
                                 controller_and_conversion_power_w=None,nas_and_other_shed_power_w=None,
                                 full_budget_status='incomplete',
                                 energy_scope='Only modelled switch branches enter the energy sum; unknown endpoint demand and other infrastructure are excluded; no autonomy claim'))
    return dict(schema='house-fiber-atlas.dual-power-results.v1',parameters=parameters,
                choices=dual.get('choices',{}),baselines=baselines,groupings=groupings,
                scenarios=scenarios,energy_combined=combined,voltage_windows=windows,
                caveats=[
                    'Camera powers are hypothetical PSE output powers, not measured PD or camera consumption. Do not add a second PD-to-PSE allowance to these values.',
                    'AP30W is a PSE planning reserve, not a measured demand. Unknown non-AP/non-camera endpoints remain null and omitted from power sums.',
                    f'The fixed port assignment is exact minimax at camera{reference_camera_w:g}W; other scenarios report their optimal gap without changing the port assignment.',
                    'The reviewed battery operating range is private; outside-range stress comparisons are not an asserted operating minimum. Cable-end voltage is lower under load.',
                    'High-voltage static constant-power solution assumes a stiff source and independent two-wire feeders. No shared-source voltage sag, startup or transient model.',
                    'Feeder conductor material, actual jacket rating, temperature, resistance and routes require verification. NM-B is not approved here for wet/outdoor portions.',
                    'Energy calculations include only the modelled switch branches. Other protected battery branches remain outside this energy sum.',
                    'A true flag validates the budgeted subset against selected static limits only; internal PSE voltage drop is unmodeled and tiny current margins are not operational headroom. Full PoE demand, protection, fuse/interrupt ratings and installation remain unresolved.',
                    'The model evaluates 10G optical links without a redundant failover route. The21W own-power reserve has no separately measured optical-module breakdown; actual demand unverified.' ])


def upper_feasible(predicate, high=1000.0):
    """Supremum for a monotone static constraint; no feasibility at zero -> None."""
    if not predicate(0.0):
        return None
    low=0.0
    for _ in range(64):
        mid=(low+high)/2
        if predicate(mid): low=mid
        else: high=mid
    return low


def analyze_limits(result, design):
    """Uniform-camera limits and non-additive bounds for omitted PoE demand."""
    endpoints={e['id']:e for e in design['endpoints']}
    cfg=result['parameters']
    groupings={(g['plan_id'],g['switch_id']):g for g in result['groupings']}
    capacities=[]; headrooms=[]
    for base in result['baselines']:
        groups=groupings[(base['plan_id'],base['switch_id'])]['groups']
        a=len(base['ap_ids']); c=len(base['camera_ids']); u=len(base['endpoint_ids'])-a-c
        splits=[]
        for ga in range(a+1):
            for gc in range(c+1):
                if any(ga+gc+gu<=8 and a+c+u-ga-gc-gu<=8 for gu in range(u+1)):
                    splits.append((ga,gc))
        coefficients=[(sum(endpoints[e]['kind']=='ap' for e in g['endpoint_ids']),
                       sum(endpoints[e]['kind']=='camera' for e in g['endpoint_ids'])) for g in groups]
        for temperature,source in itertools.product(TEMPERATURES,[cfg['battery_minimum_v'],cfg['battery_charge_upper_v']]):
            _,r=resistance_for(base['one_way_design_m'],temperature,cfg['resistance'])
            def known_valid(camera, extra=0.0, extra_group=None, optimal=False):
                pse=a*AP_PSE_RESERVE_W+c*camera
                point=solve_dc(source,OWN_POWER_W+pse+extra,r)
                v=point['switch_voltage_v']
                if not point['input_voltage_valid']: return False
                if max(AP_PSE_RESERVE_W if a else 0,camera if c else 0)>PORT_LIMIT_A*v+1e-11: return False
                if pse+extra>TOTAL_LIMIT_A*v+1e-11: return False
                if optimal:
                    max_group=min(max(ga*30+gc*camera,(a-ga)*30+(c-gc)*camera) for ga,gc in splits)
                else:
                    max_group=max(ga*30+gc*camera+(extra if i==extra_group else 0)
                                  for i,(ga,gc) in enumerate(coefficients))
                return max_group<=GROUP_LIMIT_A*v+1e-11
            fixed=upper_feasible(lambda camera:known_valid(camera),60)
            optimal=upper_feasible(lambda camera:known_valid(camera,optimal=True),60)
            capacities.append(dict(plan_id=base['plan_id'],switch_id=base['switch_id'],
                                   source_voltage_v=source,temperature_c=temperature,
                                   fixed_map_uniform_camera_limit_pse_w=fixed,
                                   regrouped_uniform_camera_limit_pse_w=optimal,
                                   ap_pse_reserve_w=30,other_endpoint_power_w=None,
                                   scope='theoretical static supremum; excludes internal PSE drop and all unbudgeted endpoint demand; no operating margin'))
            for i,group in enumerate(groups):
                limit=upper_feasible(lambda extra:known_valid(10,extra,i))
                headrooms.append(dict(plan_id=base['plan_id'],switch_id=base['switch_id'],
                                      group_id=group['group_id'],source_voltage_v=source,
                                      temperature_c=temperature,camera_pse_scenario_w=10,
                                      baseline_known_scope_valid=known_valid(10),
                                      additional_pse_upper_bound_w=limit,
                                      unknown_endpoint_ids=group['unknown_endpoint_ids'],
                                      scope='non-additive bound: add demand only to this group, hold all other loads fixed; new device port limits/allocation unverified, not an approved reserve'))
    return capacities,headrooms


def write_csv(path,rows):
    if not rows:
        raise ValueError(f'Empty export {path}')
    flat = [{k:(json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v)
             for k,v in row.items()} for row in rows]
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(flat[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(flat)


def main():
    inputs={name:ROOT/'data'/name for name in ['design.json','dual-results.json','power-design.json']}
    raw={name:path.read_bytes() for name,path in inputs.items()}
    result=calculate(json.loads(raw['design.json']),json.loads(raw['dual-results.json']),json.loads(raw['power-design.json']))
    result['uniform_camera_limits'],result['unbudgeted_headroom_bounds']=analyze_limits(result,json.loads(raw['design.json']))
    result['input_sha256']={name:hashlib.sha256(value).hexdigest() for name,value in raw.items()}
    (ROOT/'data/dual-power-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for suffix,key in [('feeders','baselines'),('groups','groupings'),('scenarios','scenarios'),
                       ('energy','energy_combined'),('voltage-windows','voltage_windows'),
                       ('camera-limits','uniform_camera_limits'),('headroom-bounds','unbudgeted_headroom_bounds')]:
        write_csv(ROOT/f'exports/dual-power-{suffix}.csv',result[key])
    print(json.dumps({'pairs':len(result['energy_combined'])//24,'feeders':len(result['baselines']),
                      'scenario_rows':len(result['scenarios']),'combined_energy_rows':len(result['energy_combined']),
                      'full_budget_status':'incomplete'},indent=2))


if __name__=='__main__':
    main()
