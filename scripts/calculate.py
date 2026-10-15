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
def cable(c,e):
 path=shortest([c['x'],c['z']],e['anchor'])
 attic=length(path);tail=math.dist(e['anchor'],[e['x'],e['z']])
 up=p['attic_cable_y_m']-c['y'];down=p['attic_cable_y_m']-e['y'];geom=attic+tail+up+down
 slack=p['copper_slack_switch_m']+p['copper_slack_endpoint_m']
 design=geom*(1+p['route_allowance_fraction'])+slack
 route=[[c['x'],c['y'],c['z']]]+[[x,p['attic_cable_y_m'],z] for x,z in path]
 if tail:route.append([e['x'],p['attic_cable_y_m'],e['z']])
 route.append([e['x'],e['y'],e['z']])
 return dict(candidate=c['id'],endpoint=e['id'],name=e['name'],kind=e['kind'],attic_m=attic,external_tail_m=tail,up_m=up,down_m=down,geometric_m=geom,slack_m=slack,design_m=design,cut_m=math.ceil(design),path_xz=path,route_xyz=route)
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
for c in d['candidates']:
 r=[cable(c,e) for e in d['endpoints']];rows+=r;f=fiber(c)
 summary.append(dict(**c,copper_geometric_m=sum(x['geometric_m'] for x in r),copper_design_m=sum(x['design_m'] for x in r),copper_cut_m=sum(x['cut_m'] for x in r),longest_cut_m=max(x['cut_m'] for x in r),fiber=f))
# Prepare corner-to-terminal shortest distances once for the global 0.20m grid.
terminals=[e['anchor'] for e in d['endpoints']]
cache=[[length(shortest(v,t)) for t in terminals] for v in verts]
fixed=sum(p['attic_cable_y_m']-p['switch_y_m']+p['attic_cable_y_m']-e['y']+math.dist(e['anchor'],[e['x'],e['z']]) for e in d['endpoints'])
grid=[]
for ix in range(1,'REQUIRES_PRIVATE_GRID_IX_STOP'):
 for iz in range(1,'REQUIRES_PRIVATE_GRID_IZ_STOP'):
  q=[ix*.2,iz*.2]
  if not poly.contains(Point(q)):continue
  vc=[(k,math.dist(q,v)) for k,v in enumerate(verts) if visible(q,v)]
  dist=sum(math.dist(q,t) if visible(q,t) else min(w+cache[k][j] for k,w in vc) for j,t in enumerate(terminals))
  grid.append([*q,dist+fixed])
best=min(grid,key=lambda x:x[2])
for s in summary:s['extra_copper_vs_best_grid_m']=s['copper_geometric_m']-best[2]
sensitivity=[{'yard_depth_m':depth,'floor_drop_m':drop,**{c['id']:fiber(c,depth,drop)['design_m'] for c in d['candidates']}} for depth in [5,7,10,15] for drop in [1.8,'REQUIRES_PRIVATE_FLOOR_DROP',3.2]]
results=dict(assumptions=p,summary=summary,cables=rows,grid_min={'x':best[0],'z':best[1],'copper_geometric_m':best[2],'grid_step_m':.2,'scope':'Global grid inside assumed attic footprint; not limited to mountable wall cavities'},grid=grid,fiber_sensitivity=sensitivity)
(ROOT/'data/results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
for filename,data in [('cable-schedule.csv',[{k:v for k,v in x.items() if k not in ['path_xz','route_xyz']} for x in rows]),('fiber-sensitivity.csv',sensitivity)]:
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
