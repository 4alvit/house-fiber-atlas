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

from routing_inputs import run


def build(root, context, approved):
    R = root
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
        selected = copy.deepcopy(next(p for p in dual['pairs'] if p['id'] == context['baseline_pair']))
        selected['id'] = context['decision_id']
        selected['baseline_pair_id'] = context['baseline_pair']
        set_root(selected, next(p['shed_uplink'] for p in dual['pairs'] if p['shed_uplink']['entry_switch_id'] == context['root_switch']))
        selected['selection_status'] = 'Recommended architectural layout; electrical and construction acceptance pending measurements.'
        selected['root_reason'] = context['narrative_40_30']
        refined = copy.deepcopy(routes['dense_wall_search']['fixed_baseline_assignment'][0])
        refined['id'] = context['refined_id']
        refined['status'] = context['narrative_43_24']
        refined['preferred_root_site_id'] = refined['sites'][1]['id']
        refined['materials']['shed_entry_site_id'] = refined['preferred_root_site_id']
        refined['materials']['shed_fiber_cut_m'] = next(f['shed_fiber_cut_m'] for f in refined['materials']['independent_dc_feeders'] if f['site_id'] == refined['preferred_root_site_id'])
        closet = copy.deepcopy(next(p for p in read('data/dual-balanced-alternatives.json')['scenarios'] if p['id'] == context['closet_input']))
        closet['id'] = context['closet_id']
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
            'topology': context['topology'],
            'camera_strategy': context['narrative_62_27'],
            'battery': context['battery'],
            'power_decision': context['power_decision'],
            'construction': context['construction'],
            'not_a_global_buildability_optimum': True,
            'geometry_reference': {'dry_wall_segments': len(routes['wall_segments']),
                                   'fine_sample_sites': routes['dense_wall_search']['refined_site_count'],
                                   'cut_bound_m': routes['dense_wall_search']['continuous_model_bounds']['cut_lower_bound_m']},
            'energy_scope': context['narrative_77_24']
        }
        for feeder in selected['dc_feeders']:
            feeder.update(conductor_awg=context['selected_conductor_awg'], conductors_per_polarity=1, material='copper',
                          cable_jacket_verified=False, duplicate_cable_role='optional isolated spare')
        (R / 'data/final-decision.json').write_text(json.dumps(decision, ensure_ascii=False, indent=2) + '\n')
        ends = {e['id']: e for e in dual['endpoints']}
        export('final-cable-schedule.csv', [dict(endpoint=c['endpoint'], name=ends[c['endpoint']]['name'],
            switch=c['switch_id'], geometric_m=c['geometric_m'], cut_m=c['cut_m']) for c in selected['cables']])
        export('final-fiber-schedule.csv', [dict(link=context['shed_link'], cut_m=selected['shed_uplink']['cut_m'],
            geometric_m=selected['shed_uplink']['geometric_m'], scope='LAN strand route; separate AT&T service strand not metrically complete'),
            dict(link=context['indoor_link'], cut_m=selected['inter_switch_fiber']['cut_m'], geometric_m=selected['inter_switch_fiber']['geometric_m'], scope='Independent indoor cable')])
        export('final-dc-schedule.csv', [dict(switch=c['switch_id'], one_way_m=c['one_way_design_m'],
            conductor_sum_m=c['conductor_total_m'], selected_awg=context['selected_conductor_awg'], conductors_per_polarity=1,
            electrically_approved=False) for c in selected['dc_feeders']])
        portrows = []
        for sw in power['switches']:
            slots = {x['port']: (g['group_id'], x['endpoint_id']) for g in sw['groups'] for x in g['ports']}
            for p in range(1,17):
                group, endpoint = slots.get(p, (1 if p <= 8 else 2, 'SPARE'))
                portrows.append(dict(switch=sw['id'], port=str(p), group=str(group), endpoint=endpoint))
            portrows.extend([dict(switch=sw['id'], port='SFP+1', group='', endpoint=context['downstream_switch'] if sw['id'] == context['root_switch'] else context['root_switch']),
                             dict(switch=sw['id'], port='SFP+2', group='', endpoint='SHED' if sw['id'] == context['root_switch'] else 'SPARE')])
        export('final-port-schedule.csv', portrows)
        traces = [(f'CAT_{c["endpoint"]}_{c["switch_id"]}', c['route_xyz'], c['geometric_m']) for c in selected['cables']]
        traces += [(context['shed_trace'], selected['shed_uplink']['route_xyz'], selected['shed_uplink']['geometric_m']),
                   (context['indoor_trace'], selected['inter_switch_fiber']['route_xyz'], selected['inter_switch_fiber']['geometric_m'])]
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
        assert len(selected['cables']) == approved['endpoint_count'] and sum(c['cut_m'] for c in selected['cables']) == approved['copper_cut_m']
        assert selected['total_fiber_cut_m'] == approved['fiber_cut_m'] and len(traces) == approved['trace_count'] and len(portrows) == approved['port_rows']
        for plan in [selected, closet]:
            assert plan['entry_switch_id'] == plan['shed_uplink']['entry_switch_id'] == context['root_switch']
            for metric in ['geometric_m', 'design_m', 'cut_m']:
                assert plan['shed_fiber_'+metric] == plan['shed_uplink'][metric]
            for metric in ['design_m', 'cut_m']:
                assert plan['total_fiber_'+metric] == plan['shed_uplink'][metric] + plan['inter_switch_fiber'][metric]
        print(context['narrative_126_10'])
    main()


if __name__ == '__main__':
    run('calculate_decision', build)
