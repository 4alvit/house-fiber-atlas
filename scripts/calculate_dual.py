"""Two-switch comparison without mutating the preserved single-switch v6 model."""
import csv
import hashlib
import heapq
import itertools
import json
import math
from functools import lru_cache
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon

from routing_inputs import run


def build(root, context, approved):
    ROOT=root

    def length(path):
        return sum(math.dist(u,v) for u,v in zip(path,path[1:]))

    def read(name):
        return json.loads((ROOT/name).read_text())

    class Router:
        def __init__(self,architecture,design):
            self.a=architecture; self.d=design; self.p=design['parameters']
            self.poly=Polygon(architecture['attic_footprint']); self.safe=self.poly.buffer(1e-7)
            self.vertices=[tuple(v) for v in architecture['attic_footprint']]
            self.g=design['garage']; self.roof=self.g['roof_route']
            self.gy=self.g['elevations']['garage_ceiling_service_y_upper_m']
            self.lane=self.g['garage_perimeter_ceiling_lane_xz_m']
            self.ring=LineString(self.lane+[self.lane[0]])
            self.stations=[0.]
            for u,v in zip(self.lane,self.lane[1:]):self.stations.append(self.stations[-1]+math.dist(u,v))

        def visible(self,u,v):
            return tuple(u)==tuple(v) or self.safe.covers(LineString([u,v]))

        @lru_cache(None)
        def shortest(self,start,end):
            if self.visible(start,end):return [list(start),list(end)]
            nodes=[start,end]+self.vertices; edges=[[] for _ in nodes]
            for i,u in enumerate(nodes):
                for j,v in enumerate(nodes[:i]):
                    if self.visible(u,v):
                        w=math.dist(u,v);edges[i].append((j,w));edges[j].append((i,w))
            heap=[(0,0)]; costs={0:0}; previous={}
            while heap:
                cost,i=heapq.heappop(heap)
                if cost>costs[i]+1e-9:continue
                if i==1:break
                for j,w in edges[i]:
                    if cost+w<costs.get(j,math.inf):
                        costs[j]=cost+w;previous[j]=i;heapq.heappush(heap,(cost+w,j))
            if 1 not in costs:raise ValueError(('No attic path',start,end))
            path=[1]
            while path[-1]!=0:path.append(previous[path[-1]])
            return [list(nodes[i]) for i in reversed(path)]

        def perimeter(self,start,end):
            for q in [start,end]:
                if self.ring.distance(Point(q))>1e-7:raise ValueError(('Off garage lane',q))
            def forward(u,v):
                s,t=self.ring.project(Point(u)),self.ring.project(Point(v))
                if t<s-1e-9:t+=self.ring.length
                middle=sorted((station+offset,q) for offset in [0,self.ring.length] for station,q in zip(self.stations,self.lane) if s+1e-9<station+offset<t-1e-9)
                return [list(u)]+[q for _,q in middle]+[list(v)]
            return min([forward(start,end),list(reversed(forward(end,start)))],key=length)

        def cable(self,c,e):
            p=self.p; ay=p['attic_cable_y_m']; roof=self.roof
            garage=e['floor']=='garage'
            anchor=roof['roof_entry_xz'] if garage else e['anchor']
            path=self.shortest((c['x'],c['z']),tuple(anchor))
            row=dict(candidate=c['id'],switch_id=c['id'],endpoint=e['id'],name=e['name'],kind=e['kind'],floor=e['floor'],
                     riser_id=None,attic_m=length(path),up_m=ay-c['y'],attic_tail_m=0.,shaft_m=0.,
                     external_tail_m=0.,garage_m=0.,garage_perimeter_m=0.,garage_wall_tail_m=0.,garage_endpoint_tail_m=0.,
                     roof_entry_m=0.,roof_m=0.,exterior_m=0.,outdoor_m=0.,garage_path_xz=[],outdoor_route_xyz=[],roof_entry_id=None,roof_entry_xz=None,
                     route_mode='outdoor_roof' if garage else 'upper_attic',path_xz=path)
            route=[[c['x'],c['y'],c['z']]]+[[x,ay,z] for x,z in path]
            if garage:
                gp=self.perimeter(roof['garage_exit_lane_xz'],e['garage_lane_entry_xz'])
                wall=math.dist(roof['garage_exit_xyz'],[roof['garage_exit_lane_xz'][0],self.gy,roof['garage_exit_lane_xz'][1]])
                tail=math.dist(e['garage_lane_entry_xz'],[e['x'],e['z']])
                row.update(down_m=self.gy-e['y'],garage_path_xz=gp,garage_perimeter_m=length(gp),garage_wall_tail_m=wall,garage_endpoint_tail_m=tail,
                           garage_m=length(gp)+wall+tail,roof_entry_m=math.dist(roof['attic_entry_xyz'],roof['roof_entry_xyz']),
                           roof_m=sum(length(s) for s in roof['roof_segments']),exterior_m=sum(length(s) for s in roof['exterior_segments']),
                           outdoor_route_xyz=roof['outdoor_route_xyz'],roof_entry_id=roof['id'],roof_entry_xz=roof['roof_entry_xz'])
                row['outdoor_m']=row['roof_m']+row['exterior_m']
                route+=roof['outdoor_route_xyz']+[[x,self.gy,z] for x,z in gp]
                if tail:route.append([e['x'],self.gy,e['z']])
            else:
                row.update(down_m=ay-e['y'],external_tail_m=math.dist(anchor,[e['x'],e['z']]))
                if row['external_tail_m']:route.append([e['x'],ay,e['z']])
            route.append([e['x'],e['y'],e['z']])
            geometric=sum(row[k] for k in ['attic_m','up_m','down_m','external_tail_m','garage_m','roof_entry_m','roof_m','exterior_m'])
            slack=p['copper_slack_switch_m']+p['copper_slack_endpoint_m']
            row.update(route_xyz=route,geometric_m=geometric,slack_m=slack,design_m=geometric*(1+p['route_allowance_fraction'])+slack)
            row['cut_m']=math.ceil(row['design_m'])
            return row

        def shed_fiber(self,c):
            p=self.p;f=self.d['fiber'];ay=p['attic_cable_y_m'];drop=p['yard_below_upper_floor_m']
            path=self.shortest((c['x'],c['z']),tuple(f['exit_xz']));duct=f['waypoints_xz'];shed=f['shed_switch_xz']
            ground=-drop-p['duct_depth_below_yard_m']; rise=f['shed_switch_above_yard_m']+p['duct_depth_below_yard_m']
            fields=dict(attic_m=length(path),house_up_m=ay-c['y'],house_descent_m=ay-ground,outside_offset_m=math.dist(f['exit_xz'],duct[0]),
                        duct_m=length(duct),shed_tail_m=math.dist(duct[-1],shed),shed_rise_m=rise)
            geometric=sum(fields.values());slack=p['fiber_slack_house_m']+p['fiber_slack_shed_m']
            route=[[c['x'],c['y'],c['z']]]+[[x,ay,z] for x,z in path]+[[duct[0][0],ay,duct[0][1]]]+[[x,ground,z] for x,z in duct]+[[duct[-1][0],-drop+f['shed_switch_above_yard_m'],duct[-1][1]],[shed[0],-drop+f['shed_switch_above_yard_m'],shed[1]]]
            design=geometric*(1+p['route_allowance_fraction'])+slack
            return dict(**fields,geometric_m=geometric,slack_m=slack,design_m=design,cut_m=math.ceil(design),route_xyz=route,path_xz=path,duct_xz=duct,
                        entry_switch_id=c['id'],direction='home entry switch to shed switch',scope='LAN optical run only; AT&T feeder excluded')

        def inter_fiber(self,a,b,settings):
            ay=self.p['attic_cable_y_m'];path=self.shortest((a['x'],a['z']),(b['x'],b['z']))
            up=ay-a['y'];down=ay-b['y'];geometric=length(path)+up+down;slack=2*settings['slack_each_end_m']
            design=geometric*(1+settings['route_allowance_fraction'])+slack
            return dict(source_id=a['id'],target_id=b['id'],attic_m=length(path),source_rise_m=up,target_drop_m=down,
                        geometric_m=geometric,slack_m=slack,design_m=design,cut_m=math.ceil(design),path_xz=path,
                        route_xyz=[[a['x'],a['y'],a['z']]]+[[x,ay,z] for x,z in path]+[[b['x'],b['y'],b['z']]])


    def assign_pair(a,b,endpoints,costs,capacity):
        """Exact two-bin geometric optimum via sorted assignment-cost differences."""
        ordered=sorted(endpoints,key=lambda e:(costs[a['id'],e['id']]['geometric_m']-costs[b['id'],e['id']]['geometric_m'],e['id']))
        variants=[]
        for count_a in range(max(0,len(endpoints)-capacity),min(capacity,len(endpoints))+1):
            owners={e['id']:a['id'] if i<count_a else b['id'] for i,e in enumerate(ordered)}
            rows=[costs[owners[e['id']],e['id']] for e in endpoints]
            variants.append((sum(r['geometric_m'] for r in rows),sum(r['cut_m'] for r in rows),count_a,owners,rows))
        if not variants:raise ValueError('Combined switch capacity insufficient')
        optimum=min(v[0] for v in variants)
        tied=[v for v in variants if math.isclose(v[0],optimum,rel_tol=0,abs_tol=1e-9)]
        selected=min(tied,key=lambda v:(v[1],v[2]))
        return selected[3],selected[4],selected[0],len(variants)


    def scalar_rows(rows):
        return [{k:v for k,v in row.items() if not isinstance(v,(dict,list,tuple))} for row in rows]

    def write_csv(name,rows):
        rows=scalar_rows(rows)
        fields=list(dict.fromkeys(key for row in rows for key in row))
        with (ROOT/'exports'/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rows)


    def main():
        dual=read('data/dual-design.json');single=read('data/design.json');baseline=read('data/results.json');architecture=read('source/architecture.json')
        if single['version']!=dual['source_design_version']:raise ValueError('Dual design must be rebased explicitly on changed single-switch inputs')
        if hashlib.sha256((ROOT/'data/design.json').read_bytes()).hexdigest()!=dual['source_design_sha256']:raise ValueError('Source design hash changed; review dual inputs')
        for filename,key in [('data/results.json','source_results_sha256'),('source/architecture.json','source_architecture_sha256')]:
            if hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()!=dual[key]:raise ValueError('Source geometry/results changed; review dual inputs')
        endpoints=single['endpoints'];candidates=dual['candidates'];capacity=dual['copper_capacity_per_switch'];router=Router(architecture,single)
        costs={(c['id'],e['id']):router.cable(c,e) for c in candidates for e in endpoints}
        shed={c['id']:router.shed_fiber(c) for c in candidates}
        dc={}
        for c in candidates:
            proxy=shed[c['id']];length_m=math.ceil(proxy['geometric_m']*(1+dual['dc']['route_allowance_fraction'])+dual['dc']['service_allowance_m'])
            dc[c['id']]=dict(switch_id=c['id'],route_geometric_m=proxy['geometric_m'],one_way_design_m=length_m,conductor_total_m=2*length_m,
                            route_xyz=list(reversed(proxy['route_xyz'])),independent=True,
                            route_status='Separate power-installation length proxy; battery provisionally at shed switch; not assigned to fiber conduit')
        pairs=[]
        for a,b in itertools.combinations(candidates,2):
            pair_id=a['id']+'_'+b['id'];owners,rows,geometric,count=assign_pair(a,b,endpoints,costs,capacity)
            entry=min([a['id'],b['id']],key=lambda key:(shed[key]['geometric_m'],key));inter=router.inter_fiber(a,b,dual['inter_switch_fiber'])
            switches=[]
            for c in [a,b]:
                subset=[row for row in rows if row['switch_id']==c['id']]
                switches.append(dict(id=c['id'],candidate_id=c['id'],name=c['name'],x=c['x'],y=c['y'],z=c['z'],
                                     endpoint_ids=[row['endpoint'] for row in subset],rj45_used=len(subset),spare_rj45=capacity-len(subset),
                                     ap_ids=[row['endpoint'] for row in subset if row['kind']=='ap'],
                                     camera_ids=[row['endpoint'] for row in subset if row['kind']=='camera'],
                                     copper_geometric_m=sum(row['geometric_m'] for row in subset),copper_design_m=sum(row['design_m'] for row in subset),
                                     copper_cut_m=sum(row['cut_m'] for row in subset),longest_cut_m=max(row['cut_m'] for row in subset),
                                     sfp_plus_used=2 if c['id']==entry else 1,spare_sfp_plus=0 if c['id']==entry else 1,
                                     poe_status='not budgeted; listed AP/camera allocation is a routing assignment, not validated electrical feasibility'))
            pair=dict(id=pair_id,candidate_ids=[a['id'],b['id']],endpoint_assignment=owners,cables=[dict(row,pair_id=pair_id) for row in rows],switches=switches,
                      copper_geometric_m=geometric,copper_design_m=sum(row['design_m'] for row in rows),copper_cut_m=sum(row['cut_m'] for row in rows),
                      longest_cut_m=max(row['cut_m'] for row in rows),spare_rj45_total=2*capacity-len(rows),
                      assignment_objective='minimum full geometric copper length; cut-length tie-break; capacity16 each',assignment_count_variants=count,
                      inter_switch_fiber=inter,shed_uplink=shed[entry],dc_feeders=[dc[a['id']],dc[b['id']]],
                      entry_switch_id=entry,shed_optical_link_count=1,home_optical_link_count=1,
                      shed_fiber_geometric_m=shed[entry]['geometric_m'],shed_fiber_design_m=shed[entry]['design_m'],shed_fiber_cut_m=shed[entry]['cut_m'],
                      inter_switch_fiber_geometric_m=inter['geometric_m'],inter_switch_fiber_design_m=inter['design_m'],inter_switch_fiber_cut_m=inter['cut_m'],
                      total_fiber_design_m=inter['design_m']+shed[entry]['design_m'],total_fiber_cut_m=inter['cut_m']+shed[entry]['cut_m'],
                      total_dc_one_way_m=dc[a['id']]['one_way_design_m']+dc[b['id']]['one_way_design_m'],
                      total_dc_conductor_m=dc[a['id']]['conductor_total_m']+dc[b['id']]['conductor_total_m'],
                      practical_rank_sum=a['practical_rank']+b['practical_rank'],
                      practical_notes=[a['basis'],a['buildability'],b['basis'],b['buildability']])
            pairs.append(pair)
        ranking=sorted(pairs,key=lambda p:(p['copper_cut_m'],p['copper_geometric_m'],p['id']))
        for rank,pair in enumerate(ranking,1):pair['copper_cut_rank']=rank
        by_geometry=sorted(pairs,key=lambda p:(p['copper_geometric_m'],p['copper_cut_m'],p['id']))
        for rank,pair in enumerate(by_geometry,1):pair['geometric_rank']=rank
        keep=next(pair for pair in ranking if context['retained_candidate'] in pair['candidate_ids'])
        practical_ids=set(dual['practical_policy']['compromise_pool'])
        practical=(next(pair for pair in ranking if pair['id']==dual['practical_policy']['compromise_pair_id'])
                   if dual['practical_policy'].get('compromise_pair_id') else next(pair for pair in ranking if set(pair['candidate_ids'])<=practical_ids))
        choices={'keep_v1':keep['id'],'best_free':ranking[0]['id'],'practical_compromise':practical['id']}
        reasons={'keep_v1':context['narrative_197_23'],
                 'best_free':context['narrative_198_25'],
                 'practical_compromise':dual['practical_policy']['selection']}
        dimensions=['copper_cut_m','total_fiber_cut_m','total_dc_one_way_m']
        pareto=[pair['id'] for pair in pairs if not any(all(other[k]<=pair[k] for k in dimensions) and any(other[k]<pair[k] for k in dimensions) for other in pairs if other is not pair)]
        result=dict(schema='house-fiber-atlas.dual-results.v1',parameters=dual,endpoint_count=len(endpoints),endpoints=endpoints,candidates=candidates,
                    candidate_cables=list(costs.values()),pairs=pairs,ranked_pair_ids=[p['id'] for p in ranking],geometric_ranked_pair_ids=[p['id'] for p in by_geometry],
                    choices=choices,choice_reasons=reasons,recommended_pair_ids=[choices[key] for key in dual['recommended_display_order']],
                    top3_by_cut=[p['id'] for p in ranking[:3]],top3_by_geometry=[p['id'] for p in by_geometry[:3]],
                    material_pareto_pair_ids=pareto,material_pareto_dimensions=dimensions,
                    single_switch_v6_comparison=[{k:p[k] for k in ['id','name','copper_geometric_m','copper_design_m','copper_cut_m','longest_cut_m']} for p in baseline['summary']],
                    route_model=context['narrative_208_28'],
                    lower_bound_status=context['narrative_209_35'])
        (ROOT/'data/dual-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        write_csv('dual-pair-summary.csv',pairs)
        write_csv('dual-candidate-placements.csv',candidates)
        write_csv('dual-cable-schedule.csv',[row for pair in pairs for row in pair['cables']])
        write_csv('dual-switch-allocation.csv',[dict(pair_id=pair['id'],**{k:v for k,v in sw.items() if not isinstance(v,list)},endpoints='; '.join(sw['endpoint_ids']),aps='; '.join(sw['ap_ids']),cameras='; '.join(sw['camera_ids'])) for pair in pairs for sw in pair['switches']])
        write_csv('dual-fiber-schedule.csv',[dict(pair_id=pair['id'],link=link,source_id=f.get('source_id',f.get('entry_switch_id')),target_id=f.get('target_id','shed'),geometric_m=f['geometric_m'],slack_m=f['slack_m'],design_m=f['design_m'],cut_m=f['cut_m']) for pair in pairs for link,f in [('inter_switch',pair['inter_switch_fiber']),('shed_uplink',pair['shed_uplink'])]])
        write_csv('dual-dc-schedule.csv',[dict(pair_id=pair['id'],**feeder) for pair in pairs for feeder in pair['dc_feeders']])
        vertices=[]
        for pair in pairs:
            for row in pair['cables']:
                for i,xyz in enumerate(row['route_xyz']):vertices.append(dict(pair_id=pair['id'],route_type='ethernet',route_id=row['endpoint'],switch_id=row['switch_id'],vertex=i,x_m=xyz[0],y_m=xyz[1],z_m=xyz[2]))
            for kind,route,owner in [('inter_fiber',pair['inter_switch_fiber'],pair['inter_switch_fiber']['source_id']),('shed_fiber',pair['shed_uplink'],pair['shed_uplink']['entry_switch_id'])]+[('dc',feeder,feeder['switch_id']) for feeder in pair['dc_feeders']]:
                for i,xyz in enumerate(route['route_xyz']):vertices.append(dict(pair_id=pair['id'],route_type=kind,route_id=kind+'_'+owner,switch_id=owner,vertex=i,x_m=xyz[0],y_m=xyz[1],z_m=xyz[2]))
        write_csv('dual-route-vertices.csv',vertices)
        print(json.dumps({'choices':choices,'top3_by_cut':[dict(id=p['id'],cut_m=p['copper_cut_m'],geometric_m=p['copper_geometric_m'],allocation=[s['rj45_used'] for s in p['switches']],shed_fiber_cut_m=p['shed_fiber_cut_m'],inter_switch_fiber_cut_m=p['inter_switch_fiber_cut_m'],dc_one_way_m=p['total_dc_one_way_m']) for p in ranking[:3]],'keep_v1':{'id':keep['id'],'cut_m':keep['copper_cut_m'],'geometry_m':keep['copper_geometric_m']},'pareto':pareto},indent=2))
    main()


if __name__ == '__main__':
    run('calculate_dual', build)
