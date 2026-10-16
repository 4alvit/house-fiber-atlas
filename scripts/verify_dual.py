"""Independently verify two-switch allocation, routing and separate material totals."""
import csv
import hashlib
import itertools
import json
import math
from functools import lru_cache
from pathlib import Path
from shapely.geometry import LineString,Point,Polygon

from routing_inputs import run


def build(root, context, approved):
    R=root
    def read(path):return json.loads((R/path).read_text())
    def close(a,b):assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8),(a,b)
    def length(path):return sum(math.dist(a,b) for a,b in zip(path,path[1:]))

    def main():
        design=read('data/dual-design.json');result=read('data/dual-results.json');single=read('data/design.json');old=read('data/results.json');arch=read('source/architecture.json')
        assert design==result['parameters']
        assert single['version']==old['design_version']==design['source_design_version']==approved['design_version']
        assert hashlib.sha256((R/'data/design.json').read_bytes()).hexdigest()==design['source_design_sha256']
        for filename,key in [('data/results.json','source_results_sha256'),('source/architecture.json','source_architecture_sha256')]:
            assert hashlib.sha256((R/filename).read_bytes()).hexdigest()==design[key]
        assert design['topology']['shed_to_home_optical_links']==design['topology']['home_to_home_optical_links']==1
        ends={e['id']:e for e in single['endpoints']};candidates={c['id']:c for c in design['candidates']}
        capacity=design['copper_capacity_per_switch'];p=single['parameters'];ay=p['attic_cable_y_m'];g=single['garage'];roof=g['roof_route'];gy=g['elevations']['garage_ceiling_service_y_upper_m']
        assert len(ends)==approved['endpoint_count'] and len(candidates)==approved['candidate_count'] and capacity==16
        assert len(result['candidate_cables'])==approved['candidate_route_count'] and len(result['pairs'])==approved['pair_count']
        assert {frozenset(pair['candidate_ids']) for pair in result['pairs']}=={frozenset(pair) for pair in itertools.combinations(candidates,2)}
        poly=Polygon(arch['attic_footprint']);safe=poly.buffer(1e-7)
        garage=Polygon(g['garage_polygon_xz_m']).buffer(1e-7);lane=g['garage_perimeter_ceiling_lane_xz_m'];ring=LineString(lane+[lane[0]])
        def visible(a,b):return tuple(a)==tuple(b) or safe.covers(LineString([a,b]))
        vertices=[tuple(v) for v in arch['attic_footprint']];n=len(vertices)
        matrix=[[math.dist(a,b) if visible(a,b) else math.inf for b in vertices] for a in vertices]
        for k in range(n):
            for i in range(n):
                for j in range(n):matrix[i][j]=min(matrix[i][j],matrix[i][k]+matrix[k][j])
        @lru_cache(None)
        def shortest(start,end):
            if visible(start,end):return math.dist(start,end)
            return min(math.dist(start,u)+matrix[i][j]+math.dist(v,end) for i,u in enumerate(vertices) for j,v in enumerate(vertices) if visible(start,u) and visible(v,end))
        def perimeter(a,b):
            assert ring.distance(Point(a))<1e-7 and ring.distance(Point(b))<1e-7
            delta=abs(ring.project(Point(a))-ring.project(Point(b)))
            return min(delta,ring.length-delta)
        costs={(x['candidate'],x['endpoint']):x for x in result['candidate_cables']}
        source_costs={(x['candidate'],x['endpoint']):x for x in old['cables']}
        for c in candidates.values():
            assert poly.contains(Point(c['x'],c['z']))
            if 'wall_bounds_xz' in c:
                x0,z0,x1,z1=c['wall_bounds_xz'];assert x0<=c['x']<=x1 and z0<=c['z']<=z1
                for opening in arch['openings']:
                    a,b,cx,d=opening['rect_m']
                    assert not (a<=c['x']<=cx and b<=c['z']<=d),('Candidate intersects opening',c['id'],opening['id'])
        component_keys=['attic_m','up_m','down_m','external_tail_m','garage_m','roof_entry_m','roof_m','exterior_m']
        for row in costs.values():
            e=ends[row['endpoint']];c=candidates[row['candidate']]
            assert row['route_xyz'][0]==[c['x'],c['y'],c['z']]
            assert row['route_xyz'][-1]==[e['x'],e['y'],e['z']]
            assert all(visible(a,b) for a,b in zip(row['path_xz'],row['path_xz'][1:]))
            target=roof['roof_entry_xz'] if e['floor']=='garage' else e['anchor']
            assert row['path_xz'][-1]==target
            close(row['attic_m'],shortest((c['x'],c['z']),tuple(target)))
            close(row['geometric_m'],length(row['route_xyz']))
            close(row['geometric_m'],sum(row[k] for k in component_keys))
            close(row['slack_m'],p['copper_slack_switch_m']+p['copper_slack_endpoint_m'])
            close(row['design_m'],row['geometric_m']*(1+p['route_allowance_fraction'])+row['slack_m'])
            assert row['cut_m']==math.ceil(row['design_m'])
            if e['floor']=='garage':
                assert row['outdoor_route_xyz']==roof['outdoor_route_xyz']
                assert row['garage_path_xz'][0]==roof['garage_exit_lane_xz'] and row['garage_path_xz'][-1]==e['garage_lane_entry_xz']
                close(row['garage_perimeter_m'],perimeter(roof['garage_exit_lane_xz'],e['garage_lane_entry_xz']))
                for a,b in zip(row['garage_path_xz'],row['garage_path_xz'][1:]):
                    if math.dist(a,b)>1e-9:assert garage.covers(LineString([a,b])) and ring.buffer(1e-7).covers(LineString([a,b]))
            if (c['id'],e['id']) in source_costs:
                previous=source_costs[c['id'],e['id']]
                for key in component_keys+['geometric_m','design_m','cut_m']:close(row[key],previous[key])
                assert row['route_xyz']==previous['route_xyz'],('Existing v6 route changed',c['id'],e['id'])

        # Dynamic programming independently checks the sorted-difference allocator.
        # State records the best full cost after assigning i endpoints, with j on A.
        def dp_optimum(a,b):
            states={0:(0.,0)}
            for i,e in enumerate(ends):
                updated={}
                for count_a,(geo,cut) in states.items():
                    for owner,next_count in [(a,count_a+1),(b,count_a)]:
                        count_b=i+1-next_count
                        if next_count>capacity or count_b>capacity:continue
                        row=costs[owner,e];value=(geo+row['geometric_m'],cut+row['cut_m'])
                        old_value=updated.get(next_count)
                        if old_value is None or value[0]<old_value[0]-1e-9 or (abs(value[0]-old_value[0])<=1e-9 and value[1]<old_value[1]):updated[next_count]=value
                states=updated
            best_geo=min(value[0] for value in states.values())
            best_cut=min(value[1] for value in states.values() if abs(value[0]-best_geo)<=1e-9)
            return best_geo,best_cut

        base_fiber=old['summary'][0]['fiber']
        fixed_shed=base_fiber['geometric_m']-base_fiber['attic_m']-base_fiber['house_up_m']
        def expected_shed(c):return shortest((c['x'],c['z']),tuple(single['fiber']['exit_xz']))+ay-c['y']+fixed_shed
        for pair in result['pairs']:
            a,b=pair['candidate_ids'];rows=pair['cables']
            assert len(rows)==len({row['endpoint'] for row in rows})==approved['endpoint_count']
            assert set(pair['endpoint_assignment'])==set(ends)
            for row in rows:
                assert row['switch_id']==row['candidate']==pair['endpoint_assignment'][row['endpoint']]
                assert row['switch_id'] in [a,b]
                assert row['route_xyz']==costs[row['switch_id'],row['endpoint']]['route_xyz']
            dp_geo,dp_cut=dp_optimum(a,b)
            close(pair['copper_geometric_m'],dp_geo);assert pair['copper_cut_m']==dp_cut
            for field in ['geometric_m','design_m','cut_m']:close(pair['copper_'+field],sum(row[field] for row in rows))
            assert pair['longest_cut_m']==max(row['cut_m'] for row in rows)
            assert pair['spare_rj45_total']==approved['total_spare_ports']
            assert sum(len(sw['ap_ids']) for sw in pair['switches'])==approved['ap_count']
            assert sum(len(sw['camera_ids']) for sw in pair['switches'])==approved['camera_count']
            for sw in pair['switches']:
                subset=[row for row in rows if row['switch_id']==sw['id']]
                assert approved['minimum_assigned_ports']<=len(subset)==sw['rj45_used']<=capacity
                assert sw['spare_rj45']==capacity-len(subset)
                assert sw['endpoint_ids']==[row['endpoint'] for row in subset]
                assert sw['ap_ids']==[row['endpoint'] for row in subset if row['kind']=='ap']
                assert sw['camera_ids']==[row['endpoint'] for row in subset if row['kind']=='camera']
                for field in ['geometric_m','design_m','cut_m']:close(sw['copper_'+field],sum(row[field] for row in subset))
            entry=min([a,b],key=lambda key:(expected_shed(candidates[key]),key))
            f=pair['shed_uplink'];assert f['entry_switch_id']==entry
            assert pair['entry_switch_id']==entry and pair['shed_optical_link_count']==pair['home_optical_link_count']==1
            close(f['geometric_m'],expected_shed(candidates[entry]));close(length(f['route_xyz']),f['geometric_m'])
            close(f['design_m'],f['geometric_m']*(1+p['route_allowance_fraction'])+p['fiber_slack_house_m']+p['fiber_slack_shed_m'])
            assert f['cut_m']==math.ceil(f['design_m'])
            inter=pair['inter_switch_fiber'];ca,cb=candidates[a],candidates[b]
            close(inter['geometric_m'],shortest((ca['x'],ca['z']),(cb['x'],cb['z']))+2*ay-ca['y']-cb['y'])
            close(inter['geometric_m'],length(inter['route_xyz']))
            close(inter['slack_m'],2*design['inter_switch_fiber']['slack_each_end_m'])
            close(inter['design_m'],inter['geometric_m']*(1+design['inter_switch_fiber']['route_allowance_fraction'])+inter['slack_m'])
            assert inter['cut_m']==math.ceil(inter['design_m'])
            for field in ['geometric_m','design_m','cut_m']:
                close(pair['shed_fiber_'+field],f[field])
                close(pair['inter_switch_fiber_'+field],inter[field])
            close(pair['total_fiber_design_m'],f['design_m']+inter['design_m']);assert pair['total_fiber_cut_m']==f['cut_m']+inter['cut_m']
            assert {feeder['switch_id'] for feeder in pair['dc_feeders']}=={a,b}
            for feeder in pair['dc_feeders']:
                c=candidates[feeder['switch_id']]
                close(feeder['route_geometric_m'],expected_shed(c));close(length(feeder['route_xyz']),feeder['route_geometric_m'])
                assert feeder['route_xyz'][-1]==[c['x'],c['y'],c['z']]
                assert feeder['one_way_design_m']==math.ceil(feeder['route_geometric_m']*(1+design['dc']['route_allowance_fraction'])+design['dc']['service_allowance_m'])
                assert feeder['conductor_total_m']==2*feeder['one_way_design_m'] and feeder['independent'] is True
            assert pair['total_dc_one_way_m']==sum(feeder['one_way_design_m'] for feeder in pair['dc_feeders'])
            assert pair['total_dc_conductor_m']==2*pair['total_dc_one_way_m']
            for sw in pair['switches']:
                assert sw['sfp_plus_used']==(2 if sw['id']==entry else 1)
                assert sw['spare_sfp_plus']==2-sw['sfp_plus_used']
        rank=sorted(result['pairs'],key=lambda pair:(pair['copper_cut_m'],pair['copper_geometric_m'],pair['id']))
        assert result['ranked_pair_ids']==[pair['id'] for pair in rank]
        assert result['choices']['best_free']==rank[0]['id']
        assert result['choices']['keep_v1']==next(pair['id'] for pair in rank if approved['retained_candidate'] in pair['candidate_ids'])
        for choice in result['choices'].values():assert choice in result['ranked_pair_ids']
        dims=result['material_pareto_dimensions']
        pareto=[pair['id'] for pair in result['pairs'] if not any(all(other[k]<=pair[k] for k in dims) and any(other[k]<pair[k] for k in dims) for other in result['pairs'] if other['id']!=pair['id'])]
        assert pareto==result['material_pareto_pair_ids']
        expected_csv=approved['csv_rows']
        for filename,count in expected_csv.items():
            with (R/'exports'/filename).open() as f:assert len(list(csv.DictReader(f)))==count
        verification=dict(schema='house-fiber-atlas.dual-verification.v1',status='passed',candidate_sites=approved['candidate_count'],candidate_routes=approved['candidate_route_count'],pairs=approved['pair_count'],assigned_routes=approved['assigned_route_count'],
                          allocation=approved['narrative_163_33'],
                          geometry=approved['narrative_164_31'],
                          materials='Inter-switch/shed fiber and two independent DC feeders accounted separately; loops, allowances and round-trip conductor metres checked',
                          capacity=approved['narrative_166_31'],
                          limitations=approved['narrative_167_34'])
        (R/'exports/dual-verification.json').write_text(json.dumps(verification,indent=2)+'\n')
        print(json.dumps(verification,indent=2))
    main()


if __name__ == '__main__':
    run('verify_dual', build)
