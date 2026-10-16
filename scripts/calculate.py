"""Reproducible shortest-path estimate inside the traced house footprint.
No structural/roof survey is implied. X/Z horizontal; Y vertical; metres.
"""
import json, math, csv, heapq
from pathlib import Path
from shapely.geometry import Polygon, Point, LineString

from routing_inputs import run


def build(root, context, approved):
    ROOT=root
    a=json.loads((ROOT/'source/architecture.json').read_text())
    d=json.loads((ROOT/'data/design.json').read_text());p=d['parameters']
    poly=Polygon(a['attic_footprint']); safe=poly.buffer(1e-7)
    verts=[tuple(v) for v in a['attic_footprint']]
    def visible(a,b):return a==b or safe.covers(LineString([a,b]))
    def shortest(start,end):
     start,end=tuple(start),tuple(end)
     if visible(start,end):return [start,end]
     nodes=[start,end]+verts
     edges=[[] for _ in nodes]
     for i,x in enumerate(nodes):
      for j,y in enumerate(nodes[:i]):
       if visible(x,y):
        dist=math.dist(x,y);edges[i].append((j,dist));edges[j].append((i,dist))
     heap=[(0,0)];ds={0:0};prev={}
     while heap:
      dist,i=heapq.heappop(heap)
      if dist>ds[i]+1e-9:continue
      if i==1:break
      for j,w in edges[i]:
       if dist+w<ds.get(j,math.inf):ds[j]=dist+w;prev[j]=i;heapq.heappush(heap,(dist+w,j))
     if 1 not in ds:raise ValueError(('No path',start,end))
     path=[1]
     while path[-1]!=0:path.append(prev[path[-1]])
     return [nodes[k] for k in path[::-1]]
    def length(path):return sum(math.dist(x,y) for x,y in zip(path,path[1:]))
    garage=d['garage'];garage_y=garage['elevations']['garage_ceiling_service_y_upper_m']
    roof=garage['roof_route']
    lane=garage['garage_perimeter_ceiling_lane_xz_m']
    lane_ring=LineString(lane+[lane[0]])
    lane_stations=[0.]
    for u,v in zip(lane,lane[1:]):lane_stations.append(lane_stations[-1]+math.dist(u,v))
    def perimeter_path(start,end):
     """Shorter of the two complete arcs along the proposed garage ceiling lane."""
     for point in [start,end]:
      if lane_ring.distance(Point(point))>1e-7:raise ValueError(('Point off garage lane',point))
     def forward(u,v):
      s,t=lane_ring.project(Point(u)),lane_ring.project(Point(v))
      if t<s-1e-9:t+=lane_ring.length
      middle=sorted((station+offset,point) for offset in [0,lane_ring.length] for station,point in zip(lane_stations,lane) if s+1e-9<station+offset<t-1e-9)
      return [list(u)]+[point for _,point in middle]+[list(v)]
     paths=[forward(start,end),list(reversed(forward(end,start)))]
     return min(paths,key=length)
    def finish_cable(c,e,path,route,parts,riser_id=None):
     for key in ['roof_entry_m','roof_m','exterior_m']:parts.setdefault(key,0.)
     parts.setdefault('outdoor_route_xyz',[])
     parts.setdefault('roof_entry_xz',None)
     parts.setdefault('roof_entry_id',None)
     parts.setdefault('route_mode','upper_attic' if e['floor']=='upper' else 'historical_wall_riser')
     parts['outdoor_m']=parts['roof_m']+parts['exterior_m']
     geom=sum(parts[k] for k in ['attic_m','attic_tail_m','external_tail_m','up_m','down_m','shaft_m','garage_m','roof_entry_m','roof_m','exterior_m'])
     if min(parts[k] for k in ['up_m','down_m','shaft_m']) < -1e-9:raise ValueError('Invalid vertical routing height')
     slack=p['copper_slack_switch_m']+p['copper_slack_endpoint_m'];design=geom*(1+p['route_allowance_fraction'])+slack
     return dict(candidate=c['id'],endpoint=e['id'],name=e['name'],kind=e['kind'],floor=e['floor'],riser_id=riser_id,
                 **parts,geometric_m=geom,slack_m=slack,design_m=design,cut_m=math.ceil(design),path_xz=path,route_xyz=route)
    def upper_cable(c,e):
     path=shortest([c['x'],c['z']],e['anchor'])
     attic=length(path);tail=math.dist(e['anchor'],[e['x'],e['z']])
     up=p['attic_cable_y_m']-c['y'];down=p['attic_cable_y_m']-e['y']
     route=[[c['x'],c['y'],c['z']]]+[[x,p['attic_cable_y_m'],z] for x,z in path]
     if tail:route.append([e['x'],p['attic_cable_y_m'],e['z']])
     route.append([e['x'],e['y'],e['z']])
     parts=dict(attic_m=attic,external_tail_m=tail,up_m=up,down_m=down,attic_tail_m=0.,shaft_m=0.,garage_m=0.,
                garage_perimeter_m=0.,garage_wall_tail_m=0.,garage_endpoint_tail_m=0.,garage_path_xz=[])
     return finish_cable(c,e,path,route,parts)
    def roof_lower_parts(e):
     path=perimeter_path(roof['garage_exit_lane_xz'],e['garage_lane_entry_xz'])
     wall=math.dist(roof['garage_exit_xyz'],[roof['garage_exit_lane_xz'][0],garage_y,roof['garage_exit_lane_xz'][1]])
     tail=math.dist(e['garage_lane_entry_xz'],[e['x'],e['z']])
     return dict(garage_path_xz=path,garage_perimeter_m=length(path),garage_wall_tail_m=wall,
                 garage_endpoint_tail_m=tail,garage_m=length(path)+wall+tail,
                 attic_tail_m=0.,shaft_m=0.,down_m=garage_y-e['y'],
                 roof_entry_m=math.dist(roof['attic_entry_xyz'],roof['roof_entry_xyz']),
                 roof_m=sum(length(segment) for segment in roof['roof_segments']),
                 exterior_m=sum(length(segment) for segment in roof['exterior_segments']),
                 outdoor_route_xyz=roof['outdoor_route_xyz'],roof_entry_xz=roof['roof_entry_xz'],
                 roof_entry_id=roof['id'],route_mode='outdoor_roof')
    roof_lower_cache={e['id']:roof_lower_parts(e) for e in d['endpoints'] if e['floor']=='garage'}
    def roof_cable(c,e):
     path=shortest([c['x'],c['z']],roof['roof_entry_xz']);parts=roof_lower_cache[e['id']].copy()
     parts.update(attic_m=length(path),external_tail_m=0.,up_m=p['attic_cable_y_m']-c['y'])
     route=[[c['x'],c['y'],c['z']]]+[[x,p['attic_cable_y_m'],z] for x,z in path]
     route.extend(parts['outdoor_route_xyz'])
     route.extend([x,garage_y,z] for x,z in parts['garage_path_xz'])
     if parts['garage_endpoint_tail_m']:route.append([e['x'],garage_y,e['z']])
     route.append([e['x'],e['y'],e['z']])
     return finish_cable(c,e,path,route,parts)
    def cable(c,e):
     if e['floor']!='garage':return upper_cable(c,e)
     return roof_cable(c,e)
    def fiber(c,yard_depth=None,floor_drop=None):
     f=d['fiber'];floor_drop=p['yard_below_upper_floor_m'] if floor_drop is None else floor_drop
     yard_depth=p['yard_depth_m'] if yard_depth is None else yard_depth
     path=shortest([c['x'],c['z']],f['exit_xz']); attic=length(path)
     # Scale unmeasured yard Z only; keep house setback fixed.
     duct=[]
     for x,z in f['waypoints_xz']:
      duct.append([x,z if abs(z)<=.2 else z*yard_depth/p['yard_depth_m']])
     shed=[f['shed_switch_xz'][0],f['shed_switch_xz'][1]*yard_depth/p['yard_depth_m']]
     up=p['attic_cable_y_m']-c['y'];outside=math.dist(f['exit_xz'],duct[0])
     ground_y=-floor_drop-p['duct_depth_below_yard_m']
     descent=p['attic_cable_y_m']-ground_y
     duct_m=length(duct)
     shed_tail_m=math.dist(duct[-1],shed)
     rise=f['shed_switch_above_yard_m']+p['duct_depth_below_yard_m']
     geom=up+attic+outside+descent+duct_m+rise+shed_tail_m
     route=[[c['x'],c['y'],c['z']]]+[[x,p['attic_cable_y_m'],z] for x,z in path]+[[duct[0][0],p['attic_cable_y_m'],duct[0][1]]]+[[x,ground_y,z] for x,z in duct]+[[duct[-1][0],-floor_drop+f['shed_switch_above_yard_m'],duct[-1][1]],[shed[0],-floor_drop+f['shed_switch_above_yard_m'],shed[1]]]
     return dict(attic_m=attic,house_up_m=up,house_descent_m=descent,outside_offset_m=outside,duct_m=duct_m,shed_tail_m=shed_tail_m,shed_rise_m=rise,geometric_m=geom,design_m=geom*(1+p['route_allowance_fraction'])+p['fiber_slack_house_m']+p['fiber_slack_shed_m'],route_xyz=route,path_xz=path,duct_xz=duct)
    rows=[];summary=[]
    added_camera_ids={camera['id'] for camera in d.get('additional_camera_placements',{}).get('cameras',[])}
    wall_snapshot=json.loads((ROOT/garage['wall_riser_comparison_reference']).read_text())
    alternatives=[dict(x,selected=False,selected_in_wall_comparison=x['selected'],comparison_only=True) for x in wall_snapshot['garage_riser_alternatives']]
    for c in d['candidates']:
     r=[cable(c,e) for e in d['endpoints']];rows+=r;f=fiber(c)
     totals={}
     for floor in ['upper','garage']:
      subset=[x for x in r if x['floor']==floor]
      totals[floor+'_runs']=len(subset)
      totals.update({floor+'_'+field:sum(x[field] for x in subset) for field in ['geometric_m','design_m','cut_m']})
     totals['components_m']={field:sum(x[field] for x in r) for field in ['attic_m','attic_tail_m','external_tail_m','up_m','down_m','shaft_m','garage_m','garage_perimeter_m','garage_wall_tail_m','garage_endpoint_tail_m','roof_entry_m','roof_m','exterior_m','outdoor_m','slack_m']}
     previous=next(x for x in wall_snapshot['summary'] if x['id']==c['id'])
     common_rows=[x for x in r if x['endpoint'] not in added_camera_ids]
     added_rows=[x for x in r if x['endpoint'] in added_camera_ids]
     totals['additional_camera_runs']=len(added_rows)
     totals.update({'additional_camera_'+field:sum(x[field] for x in added_rows) for field in ['geometric_m','design_m','cut_m']})
     totals['garage_route_mode']='outdoor_roof'
     totals['historical_wall_comparison']={'status':'superseded internal-wall scenario; comparison excludes newly added cameras to retain the original endpoint set',
                                          'compared_endpoint_count':len(common_rows),
                                          'copper_geometric_m':previous['copper_geometric_m'],
                                          'copper_cut_m':previous['copper_cut_m'],
                                          'current_common_endpoint_geometric_m':sum(x['geometric_m'] for x in common_rows),
                                          'current_common_endpoint_cut_m':sum(x['cut_m'] for x in common_rows),
                                          'additional_geometry_m':sum(x['geometric_m'] for x in common_rows)-previous['copper_geometric_m']}
     summary.append(dict(**c,copper_geometric_m=sum(x['geometric_m'] for x in r),copper_design_m=sum(x['design_m'] for x in r),copper_cut_m=sum(x['cut_m'] for x in r),longest_cut_m=max(x['cut_m'] for x in r),fiber=f,**totals))
    # Prepare corner-to-terminal shortest distances once for the global 0.20m grid.
    terminals=[];endpoint_options=[]
    def terminal_id(point):
     point=list(point)
     if point not in terminals:terminals.append(point)
     return terminals.index(point)
    up=p['attic_cable_y_m']-p['switch_y_m']
    if any(c['y']!=p['switch_y_m'] for c in d['candidates']):raise ValueError('Grid requires a common candidate height')
    for e in d['endpoints']:
     if e['floor']=='garage':
      lower=roof_lower_cache[e['id']]
      fixed=up+sum(lower[k] for k in ['garage_m','down_m','roof_entry_m','roof_m','exterior_m'])
      endpoint_options.append([(terminal_id(roof['roof_entry_xz']),fixed)])
     else:
      fixed=up+p['attic_cable_y_m']-e['y']+math.dist(e['anchor'],[e['x'],e['z']])
      endpoint_options.append([(terminal_id(e['anchor']),fixed)])
    cache=[[length(shortest(v,t)) for t in terminals] for v in verts]
    grid=[]
    for ix in range(1,context['grid_x_stop']):
     for iz in range(1,context['grid_z_stop']):
      q=[ix*context['grid_step_m'],iz*context['grid_step_m']]
      if not poly.contains(Point(q)):continue
      vc=[(k,math.dist(q,v)) for k,v in enumerate(verts) if visible(q,v)]
      distances=[math.dist(q,t) if visible(q,t) else min(w+cache[k][j] for k,w in vc) for j,t in enumerate(terminals)]
      cost=sum(min(distances[j]+fixed for j,fixed in choices) for choices in endpoint_options)
      grid.append([*q,cost])
    best=min(grid,key=lambda x:x[2])
    for s in summary:s['extra_copper_vs_best_grid_m']=s['copper_geometric_m']-best[2]
    sensitivity=[{'yard_depth_m':depth,'floor_drop_m':drop,**{c['id']:fiber(c,depth,drop)['design_m'] for c in d['candidates']}} for depth in context['yard_depth_scenarios_m'] for drop in context['floor_drop_scenarios_m']]
    roof_sensitivity=[]
    for s in summary:
     for extra in roof['sensitivity_extra_common_outdoor_m']:
      candidate_rows=[row for row in rows if row['candidate']==s['id']]
      revised=[(row['geometric_m']+(extra if row['floor']=='garage' else 0))*(1+p['route_allowance_fraction'])+row['slack_m'] for row in candidate_rows]
      roof_sensitivity.append(dict(candidate=s['id'],extra_common_outdoor_m_per_run=extra,
                                   added_total_geometry_m=context['garage_count']*extra,copper_geometric_m=s['copper_geometric_m']+context['garage_count']*extra,
                                   copper_design_m=sum(revised),copper_cut_m=sum(math.ceil(value) for value in revised),
                                   interpretation=context['narrative_179_46']))
    results=dict(design_version=d['version'],assumptions=p,garage=garage,summary=summary,cables=rows,
                 garage_riser_alternatives=alternatives,garage_riser_alternatives_status='historical comparison only; all selected=false in current design',
                 garage_wall_comparison_reference=garage['wall_riser_comparison_reference'],garage_roof_sensitivity=roof_sensitivity,
                 grid_min={'x':best[0],'z':best[1],'copper_geometric_m':best[2],'grid_step_m':context['grid_step_m'],'endpoint_count':len(d['endpoints']),
                           'scope':f"{context['grid_scope_0']}{len(d['endpoints'])}{context['grid_scope_2']}"},grid=grid,fiber_sensitivity=sensitivity)
    (ROOT/'data/results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    def scalar_rows(rows):return [{k:v for k,v in row.items() if not isinstance(v,(list,dict,tuple))} for row in rows]
    for filename,data in [('cable-schedule.csv',scalar_rows(rows)),('garage-roof-sensitivity.csv',roof_sensitivity),('fiber-sensitivity.csv',sensitivity)]:
     with (ROOT/'exports'/filename).open('w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n");w.writeheader();w.writerows(data)
    camera_export=[]
    for camera in d.get('additional_camera_placements',{}).get('cameras',[]):
     x,y,z=camera['proposed_xyz_m']
     camera_export.append(dict(id=camera['id'],name=camera['name'],room=camera['room'],x_m=x,y_m=y,z_m=z,
                               user_description=camera['user_description'],placement_basis=camera['placement_basis'],
                               height_basis=camera['height_basis'],power=camera['power'],
                               opening_ids='; '.join(item['opening_id'] for item in camera['opening_provenance']),
                               asset_ids='; '.join(item['asset_id'] for item in camera['asset_provenance']),
                               ambiguities='; '.join(camera['ambiguities'])))
    if camera_export:
     with (ROOT/'exports/additional-camera-placements.csv').open('w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=list(camera_export[0]),lineterminator='\n');w.writeheader();w.writerows(camera_export)
    # Route-by-route vertex export for CAD/interchange, including all vertical runs.
    with (ROOT/'exports/route-vertices.csv').open('w',newline='') as f:
     w=csv.writer(f,lineterminator="\n");w.writerow(['candidate','endpoint','vertex','x_m','y_m','z_m'])
     for r in rows:
      for i,xyz in enumerate(r['route_xyz']):w.writerow([r['candidate'],r['endpoint'],i,*xyz])
     for s in summary:
      for i,xyz in enumerate(s['fiber']['route_xyz']):w.writerow([s['id'],'FIBER',i,*xyz])
    print(json.dumps({'summary':[{k:v for k,v in s.items() if k not in ['fiber','basis']}|{'fiber_design_m':s['fiber']['design_m']} for s in summary],'grid_min':results['grid_min']},ensure_ascii=False,indent=2))


if __name__ == '__main__':
    run('calculate', build)
