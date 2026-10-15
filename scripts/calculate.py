"""Reproducible shortest-path estimate inside the traced house footprint.
No structural/roof survey is implied. X/Z horizontal; Y vertical; metres.
"""
raise SystemExit('Historical private routing geometry is unavailable in this sanitized source; use the preserved private archive for reproduction.')
import json, math, csv, heapq
from pathlib import Path
from shapely.geometry import Polygon, Point, LineString
ROOT=Path(__file__).resolve().parents[1]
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
def lower_parts(e,riser):
 path=perimeter_path(riser['garage_ceiling_entry_xz_m'],e['garage_lane_entry_xz'])
 wall=math.dist(riser['shaft_xz_m'],riser['garage_ceiling_entry_xz_m'])
 tail=math.dist(e['garage_lane_entry_xz'],[e['x'],e['z']])
 return dict(garage_path_xz=path,garage_perimeter_m=length(path),garage_wall_tail_m=wall,
             garage_endpoint_tail_m=tail,garage_m=length(path)+wall+tail,
             attic_tail_m=math.dist(riser['attic_anchor_xz_m'],riser['shaft_xz_m']),
             shaft_m=p['attic_cable_y_m']-garage_y,down_m=garage_y-e['y'])
lower_cache={(e['id'],riser['id']):lower_parts(e,riser) for e in d['endpoints'] if e['floor']=='garage' for riser in garage['risers']}
def finish_cable(c,e,path,route,parts,riser_id=None):
 geom=sum(parts[k] for k in ['attic_m','attic_tail_m','external_tail_m','up_m','down_m','shaft_m','garage_m'])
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
def garage_cable(c,e,riser):
 path=shortest([c['x'],c['z']],riser['attic_anchor_xz_m']);parts=lower_cache[e['id'],riser['id']].copy()
 parts.update(attic_m=length(path),external_tail_m=0.,up_m=p['attic_cable_y_m']-c['y'])
 sx,sz=riser['shaft_xz_m']
 route=[[c['x'],c['y'],c['z']]]+[[x,p['attic_cable_y_m'],z] for x,z in path]
 if parts['attic_tail_m']:route.append([sx,p['attic_cable_y_m'],sz])
 route.append([sx,garage_y,sz])
 route.extend([x,garage_y,z] for x,z in parts['garage_path_xz'])
 if parts['garage_endpoint_tail_m']:route.append([e['x'],garage_y,e['z']])
 route.append([e['x'],e['y'],e['z']])
 return finish_cable(c,e,path,route,parts,riser['id'])
def cable(c,e):
 if e['floor']!='garage':return upper_cable(c,e)
 return min((garage_cable(c,e,riser) for riser in garage['risers']),key=lambda row:row['geometric_m'])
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
rows=[];summary=[];alternatives=[]
for c in d['candidates']:
 r=[cable(c,e) for e in d['endpoints']];rows+=r;f=fiber(c)
 totals={}
 for floor in ['upper','garage']:
  subset=[x for x in r if x['floor']==floor]
  totals[floor+'_runs']=len(subset)
  totals.update({floor+'_'+field:sum(x[field] for x in subset) for field in ['geometric_m','design_m','cut_m']})
 totals['components_m']={field:sum(x[field] for x in r) for field in ['attic_m','attic_tail_m','external_tail_m','up_m','down_m','shaft_m','garage_m','garage_perimeter_m','garage_wall_tail_m','garage_endpoint_tail_m','slack_m']}
 summary.append(dict(**c,copper_geometric_m=sum(x['geometric_m'] for x in r),copper_design_m=sum(x['design_m'] for x in r),copper_cut_m=sum(x['cut_m'] for x in r),longest_cut_m=max(x['cut_m'] for x in r),fiber=f,**totals))
 for e in d['endpoints']:
  if e['floor']!='garage':continue
  chosen=next(x['riser_id'] for x in r if x['endpoint']==e['id'])
  alternatives.extend(dict(**garage_cable(c,e,riser),selected=riser['id']==chosen) for riser in garage['risers'])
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
  choices=[]
  for riser in garage['risers']:
   lower=lower_cache[e['id'],riser['id']]
   fixed=up+sum(lower[k] for k in ['attic_tail_m','shaft_m','garage_m','down_m'])
   choices.append((terminal_id(riser['attic_anchor_xz_m']),fixed))
  endpoint_options.append(choices)
 else:
  fixed=up+p['attic_cable_y_m']-e['y']+math.dist(e['anchor'],[e['x'],e['z']])
  endpoint_options.append([(terminal_id(e['anchor']),fixed)])
cache=[[length(shortest(v,t)) for t in terminals] for v in verts]
grid=[]
for ix in range(1,'REQUIRES_PRIVATE_GRID_IX_STOP'):
 for iz in range(1,'REQUIRES_PRIVATE_GRID_IZ_STOP'):
  q=[ix*.2,iz*.2]
  if not poly.contains(Point(q)):continue
  vc=[(k,math.dist(q,v)) for k,v in enumerate(verts) if visible(q,v)]
  distances=[math.dist(q,t) if visible(q,t) else min(w+cache[k][j] for k,w in vc) for j,t in enumerate(terminals)]
  cost=sum(min(distances[j]+fixed for j,fixed in choices) for choices in endpoint_options)
  grid.append([*q,cost])
best=min(grid,key=lambda x:x[2])
for s in summary:s['extra_copper_vs_best_grid_m']=s['copper_geometric_m']-best[2]
sensitivity=[{'yard_depth_m':depth,'floor_drop_m':drop,**{c['id']:fiber(c,depth,drop)['design_m'] for c in d['candidates']}} for depth in [5,7,10,15] for drop in [1.8,'REQUIRES_PRIVATE_FLOOR_DROP',3.2]]
results=dict(design_version=d['version'],assumptions=p,garage=garage,summary=summary,cables=rows,garage_riser_alternatives=alternatives,grid_min={'x':best[0],'z':best[1],'copper_geometric_m':best[2],'grid_step_m':.2,'endpoint_count':len(d['endpoints']),'scope':'Global grid inside assumed attic footprint; full endpoint cost including best configured wall riser and shortest garage perimeter arc per garage cable; not limited to mountable wall cavities'},grid=grid,fiber_sensitivity=sensitivity)
(ROOT/'data/results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
def scalar_rows(rows):return [{k:v for k,v in row.items() if not isinstance(v,(list,dict,tuple))} for row in rows]
for filename,data in [('cable-schedule.csv',scalar_rows(rows)),('garage-riser-alternatives.csv',scalar_rows(alternatives)),('fiber-sensitivity.csv',sensitivity)]:
 with (ROOT/'exports'/filename).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n");w.writeheader();w.writerows(data)
# Route-by-route vertex export for CAD/interchange, including all vertical runs.
with (ROOT/'exports/route-vertices.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['candidate','endpoint','vertex','x_m','y_m','z_m'])
 for r in rows:
  for i,xyz in enumerate(r['route_xyz']):w.writerow([r['candidate'],r['endpoint'],i,*xyz])
 for s in summary:
  for i,xyz in enumerate(s['fiber']['route_xyz']):w.writerow([s['id'],'FIBER',i,*xyz])
print(json.dumps({'summary':[{k:v for k,v in s.items() if k not in ['fiber','basis']}|{'fiber_design_m':s['fiber']['design_m']} for s in summary],'grid_min':results['grid_min']},ensure_ascii=False,indent=2))
