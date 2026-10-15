"""Reconcile independent reviews into a versioned, reproducible design decision.

The earlier 28-pair study remains immutable. This layer chooses the root switch
for garage availability and exports the actual recommended topology.
"""
import copy
import csv
import hashlib
import json
import math
from pathlib import Path

R = Path(__file__).resolve().parents[1]
def read(name): return json.loads((R / name).read_text())
def set_root(plan, uplink):
    plan['shed_uplink'] = copy.deepcopy(uplink)
    plan['entry_switch_id'] = uplink['entry_switch_id']
    for metric in ['geometric_m', 'design_m', 'cut_m']:
        plan['shed_fiber_'+metric] = uplink[metric]
    for metric in ['design_m', 'cut_m']:
        plan['total_fiber_'+metric] = uplink[metric] + plan['inter_switch_fiber'][metric]
    for sw in plan['switches']:
        sw['sfp_plus_used'] = 2 if sw['id'] == uplink['entry_switch_id'] else 1
        sw['spare_sfp_plus'] = 2 - sw['sfp_plus_used']
def export(name, rows):
    with (R / 'exports' / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(rows)

def main():
    dual = read('data/dual-results.json')
    routes = read('data/deep-route-analysis.json')
    power = read('data/deep-power-analysis.json')
    network = read('data/deep-network-review.json')
    selected = copy.deepcopy(next(p for p in dual['pairs'] if p['id'] == 'V2_V3'))
    selected['id'] = 'D1_V2_V3_ROOT_V3'
    selected['baseline_pair_id'] = 'V2_V3'
    set_root(selected, next(p['shed_uplink'] for p in dual['pairs'] if p['shed_uplink']['entry_switch_id'] == 'V3'))
    selected['selection_status'] = 'Recommended architectural layout; electrical and construction acceptance pending measurements.'
    selected['root_reason'] = 'Keep all four garage endpoints and six camera endpoints on the directly connected house switch.'
    refined = copy.deepcopy(routes['dense_wall_search']['fixed_baseline_assignment'][0])
    refined['id'] = 'D2_REFINED_FIXED_ASSIGNMENT'
    refined['status'] = 'Geometric alternative, not recommended with current bed/vent layout.'
    refined['preferred_root_site_id'] = refined['sites'][1]['id']
    refined['materials']['shed_entry_site_id'] = refined['preferred_root_site_id']
    refined['materials']['shed_fiber_cut_m'] = next(f['shed_fiber_cut_m'] for f in refined['materials']['independent_dc_feeders'] if f['site_id'] == refined['preferred_root_site_id'])
    closet = copy.deepcopy(next(p for p in read('data/dual-balanced-alternatives.json')['scenarios'] if p['id'] == 'V1_V3_move_A4'))
    closet['id'] = 'D3_KEEP_CLOSET_MOVE_A4'
    set_root(closet, selected['shed_uplink'])
    decision = {
        'schema': 'house-fiber-atlas.final-decision.v1',
        'date': '2026-10-15',
        'source_sha256': {name: hashlib.sha256((R / name).read_bytes()).hexdigest() for name in [
            'data/dual-results.json', 'data/dual-balanced-alternatives.json', 'data/deep-route-analysis.json', 'data/deep-power-analysis.json',
            'data/deep-network-review.json', 'source/camera-registry-evidence.json', 'data/feeder-options.json']},
        'selected': selected,
        'refined_comparison': refined,
        'closet_comparison': closet,
        'topology': {'house_root': 'V3', 'downstream': 'V2', 'shed_house_optical_cables': 1,
                     'independent_house_link': True, 'independent_house_dc_feeders': 2,
                     'lan_link_target_gbps': 10, 'actual_10g_module_verified': False},
        'camera_strategy': 'New native Ethernet/PoE cameras, as confirmed by owner. Actual models and peak power unknown.',
        'battery': {'min_v': 51.8, 'max_v': 56.1, 'nominal_energy_kwh': 36, 'sunny_day_yield_up_to_kwh': 16},
        'power_decision': {'direct_dc_retained': True, 'selected_conductor_awg': 10,
                           'conductors_per_polarity': 1, 'owner_confirmed': True,
                           'full_installation_approved': False, 'live_parallel_awg10_approved': False,
                           'reason': 'Owner selected available copper AWG10. Separate feeder to each house switch. Full endpoint budget and internal PSE drop are unmeasured.',
                           'optional_duplicate': 'An isolated spare cable per switch; not a connected parallel feeder or automatic redundancy.',
                           'next_choice': 'Measure peak load, loop resistance and internal PSE drop; specify cable jacket, DC protection and rated AWG10-to-device transitions.'},
        'construction': {'height_m': 1.4, 'height_is_assumed': True, 'wall_cavities_verified': False,
                         'switch_size_mm': [303, 212, 78],
                         'mounting': 'Accessible ventilated room-side compartment; do not bury in gypsum or attic insulation.'},
        'not_a_global_buildability_optimum': True,
        'geometry_reference': {'dry_wall_segments': len(routes['wall_segments']),
                               'fine_sample_sites': routes['dense_wall_search']['refined_site_count'],
                               'cut_bound_m': routes['dense_wall_search']['continuous_model_bounds']['cut_lower_bound_m']},
        'energy_scope': 'All quoted power totals cover only the two house switches, the selected model loads and their feeders. Shed switch, Pi, routers, NAS and unknown loads are excluded.'
    }
    for feeder in selected['dc_feeders']:
        feeder.update(conductor_awg=10, conductors_per_polarity=1, material='copper',
                      cable_jacket_verified=False, duplicate_cable_role='optional isolated spare')
    (R / 'data/final-decision.json').write_text(json.dumps(decision, ensure_ascii=False, indent=2) + '\n')
    ends = {e['id']: e for e in dual['endpoints']}
    export('final-cable-schedule.csv', [dict(endpoint=c['endpoint'], name=ends[c['endpoint']]['name'],
        switch=c['switch_id'], geometric_m=c['geometric_m'], cut_m=c['cut_m']) for c in selected['cables']])
    export('final-fiber-schedule.csv', [dict(link='SHED_V3', cut_m=selected['shed_uplink']['cut_m'],
        geometric_m=selected['shed_uplink']['geometric_m'], scope='LAN strand route; separate AT&T service strand not metrically complete'),
        dict(link='V3_V2', cut_m=selected['inter_switch_fiber']['cut_m'], geometric_m=selected['inter_switch_fiber']['geometric_m'], scope='Independent indoor cable')])
    export('final-dc-schedule.csv', [dict(switch=c['switch_id'], one_way_m=c['one_way_design_m'],
        conductor_sum_m=c['conductor_total_m'], selected_awg=10, conductors_per_polarity=1,
        electrically_approved=False) for c in selected['dc_feeders']])
    portrows = []
    for sw in power['switches']:
        slots = {x['port']: (g['group_id'], x['endpoint_id']) for g in sw['groups'] for x in g['ports']}
        for p in range(1,17):
            group, endpoint = slots.get(p, (1 if p <= 8 else 2, 'SPARE'))
            portrows.append(dict(switch=sw['id'], port=str(p), group=str(group), endpoint=endpoint))
        portrows.extend([dict(switch=sw['id'], port='SFP+1', group='', endpoint='V2' if sw['id'] == 'V3' else 'V3'),
                         dict(switch=sw['id'], port='SFP+2', group='', endpoint='SHED' if sw['id'] == 'V3' else 'SPARE')])
    export('final-port-schedule.csv', portrows)
    traces = [(f'CAT_{c["endpoint"]}_{c["switch_id"]}', c['route_xyz'], c['geometric_m']) for c in selected['cables']]
    traces += [('FIBER_SHED_V3', selected['shed_uplink']['route_xyz'], selected['shed_uplink']['geometric_m']),
               ('FIBER_V2_V3', selected['inter_switch_fiber']['route_xyz'], selected['inter_switch_fiber']['geometric_m'])]
    traces += [(f'DC_{c["switch_id"]}', c['route_xyz'], c['route_geometric_m']) for c in selected['dc_feeders']]
    vertices = []
    dxf = ['0','SECTION','2','HEADER','9','$ACADVER','1','AC1015','9','$INSUNITS','70','6','0','ENDSEC','0','SECTION','2','ENTITIES']
    for name, points, length in traces:
        actual = sum(math.dist(a,b) for a,b in zip(points, points[1:]))
        assert abs(actual-length) < 1e-6, (name, actual, length)
        dxf += ['0','POLYLINE','8',name,'66','1','70','8','10','0','20','0','30','0']
        for i,(x,y,z) in enumerate(points):
            vertices.append(dict(route=name, vertex=i, x_m=x, y_height_m=y, z_m=z))
            dxf += ['0','VERTEX','8',name,'10',str(x),'20',str(z),'30',str(y),'70','32']
        dxf += ['0','SEQEND']
    dxf += ['0','ENDSEC','0','EOF']
    (R / 'exports/final-routes-3d.dxf').write_text('\n'.join(dxf)+'\n')
    export('final-route-vertices.csv', vertices)
    assert len(selected['cables']) == 24 and sum(c['cut_m'] for c in selected['cables']) == 282
    assert selected['total_fiber_cut_m'] == 54 and len(traces) == 28 and len(portrows) == 36
    for plan in [selected, closet]:
        assert plan['entry_switch_id'] == plan['shed_uplink']['entry_switch_id'] == 'V3'
        for metric in ['geometric_m', 'design_m', 'cut_m']:
            assert plan['shed_fiber_'+metric] == plan['shed_uplink'][metric]
        for metric in ['design_m', 'cut_m']:
            assert plan['total_fiber_'+metric] == plan['shed_uplink'][metric] + plan['inter_switch_fiber'][metric]
    print('Final decision exported: V3 root, 282m Ethernet, 39+15m optical routes, 30+35m DC reference, 28 traces.')

if __name__ == '__main__': main()
