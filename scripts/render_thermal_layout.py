"""Concept geometry only: reconcile an attic collector with the existing room/AP plan."""
import csv
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

R = Path(__file__).resolve().parents[1]
read = lambda p: json.loads((R / p).read_text())
rooms = read('source/architecture.json')['rooms']
aps = [e for e in read('data/design.json')['endpoints'] if e['kind'] == 'ap']
placement = read('data/mist-placement-analysis.json')['selected']['assignment']
identity = {v: k for k, v in placement.items()}

# Angular centerline templates; actual swept bends, obstructions and accessible
# supporting members must be surveyed. Neither these vertices nor Y=3 m is a survey.
M = [4.2, 3.0, 11.4]
loop_a = [(4.2,11.4),(4.2,4.2),(4.2,.45),(2,.45),(2,3.25),(3.8,3.25),
          (3.8,4.35),(.7,4.35),(.7,8.05),(2.7,8.05),(2.7,4.8),(3.9,4.8),
          (3.9,5.6),(7.1,5.6),(7.1,8.9),(4.7,8.9),(4.7,6.3),
          (4.6,6.3),(4.6,11.4),(4.2,11.4)]
loop_b = [(4.2,11.4),(3.8,11.4),(3.8,13.3),(.7,13.3),(.7,10.6),
          (2.8,10.6),(2.8,12.7),(4.6,12.7),(4.6,14.0),(6.9,14.0),
          (6.9,11.7),(5.2,11.7),(5.2,15.9),(5.2,19.8),(2.3,19.8),
          (2.3,16),(3.1,16),(3.1,19.1),(4.5,19.1),(4.5,16),
          (4.1,16),(4.1,11.4),(4.2,11.4)]
length = lambda p: sum(math.dist(a, b) for a, b in zip(p, p[1:]))
loops = []
for name, p in [('A', loop_a), ('B', loop_b)]:
    loops.append({'id': name, 'vertices_xyz_m': [[x, 3.0, z] for x, z in p],
                  'angular_centerline_m': length(p),
                  'planning_cut_m': math.ceil(round(length(p)*1.10+2,8)),
                  'status': 'Concept routing envelope; not a shop drawing or verified clear path'})

heater = [5.83, -2.86, 16.10]
service = [heater[0], heater[1]+1.0, heater[2]]
riser = [service, [heater[0], 3.0, heater[2]], M]
common_one = length(riser)
data = {
    'as_of': '2026-10-15', 'status': 'Preliminary concept; unmeasured and unapproved for cutting',
    'frame': 'Existing house coordinates: X right, Y up, Z toward front facade; metres; not geographic north',
    'heater_floor_point_xyz_m': heater,
    'heater_point_source': 'Owner: garage under living room in front of the wall-clock location. Clock in inventories/unit778.json: X5.83/Z15.53 (photo estimate). Heater Z16.10 assumes 0.57 m forward offset; final footprint not measured.',
    'winter_freeze_context': 'Owner reports no winter freezes; no measured design minimum supplied.',
    'height_assumptions': {'garage_floor_y_m': -2.86, 'service_above_garage_floor_m': 1.0, 'attic_y_m': 3.0},
    'manifold_xyz_m': M, 'common_one_way_vertices_xyz_m': riser,
    'common_one_way_geometry_m': common_one, 'common_pair_geometry_m': 2*common_one,
    'common_pair_planning_cut_m': 2*math.ceil(common_one*1.15+1),
    'loops': loops,
    'collector_angular_centerline_total_m': sum(x['angular_centerline_m'] for x in loops),
    'collector_planning_cut_total_m': sum(x['planning_cut_m'] for x in loops),
    'reference_model_note': 'Thermal reference uses exactly 100 m active plus 20 m insulated common pipe. Geometry is approximately 100 m plus 19.67 m. Cut allowances are spare stock; if installed, include their volume/loss in the revised model.',
    'installation_constraints': [
        'Determine ceiling joists, roof members, wiring and HVAC before fixing a route; never drill or notch trusses from this drawing.',
        'Each circuit has two distinct connections at M; coincident drawn endpoints are schematic, not a tee short circuit.',
        'Use continuous rated oxygen-barrier tubing, compatible manifolds and swept bends meeting its exact minimum radius; no sharp field corners.',
        'Maintain service access to APs and future ventilation ducts; separate water from energized equipment and place no joints over it.',
        'Attic pipe must exchange heat with air, not be buried in insulation; shade/protect tubing from UV and hot flues.',
        'Manifold requires a reachable supporting frame, leak detection and a containment/drain strategy; no hidden joints in the ceiling.',
        'A roughly 200 L buffer belongs downstairs on verified support, never on the ceiling joists by default.',
        'The paired water lines and sensor cable need an approved sealed penetration through any garage fire separation.'
    ],
    'source_sha256': {p: hashlib.sha256((R/p).read_bytes()).hexdigest() for p in
                      ['source/architecture.json', 'data/design.json', 'data/mist-placement-analysis.json']}
}
(R/'data/thermal-layout.json').write_text(json.dumps(data, indent=2)+'\n')
with (R/'exports/thermal-route-vertices.csv').open('w', newline='') as f:
    w=csv.writer(f, lineterminator="\n");w.writerow(['route','vertex','x_m','y_m','z_m','status'])
    for route, points in [(x['id'], x['vertices_xyz_m']) for x in loops]+[('common_supply_or_return',riser)]:
        for i, p in enumerate(points): w.writerow([route,i,*p,'concept_unmeasured'])

(R/'thermal-figures').mkdir(exist_ok=True)
ink='#233d45'; muted='#667477'; teal='#117d83'; orange='#ad662e'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none'})
fig = plt.figure(figsize=(13,12), facecolor='#fafaf6')
gs=fig.add_gridspec(1,2,width_ratios=[1.15,1],wspace=.12)
ax=fig.add_subplot(gs[0]); side=fig.add_subplot(gs[1]);side.axis('off')
for room in rooms:
    ax.add_patch(Polygon(room['polygon'], facecolor='#edf0ed', edgecolor='#c5cfcc', linewidth=.8))
    label = list(room['label'])
    if room['id'] in ['B1','B2','B3','L','K']: label[1] -= .55
    ax.text(*label, room['name'], fontsize=8, color=muted, ha='center', va='center',
            bbox=dict(facecolor='#fafaf6',edgecolor='none',alpha=.85,pad=1))
for l, color in zip(loops,[teal,orange]):
    p=l['vertices_xyz_m'];ax.plot([q[0] for q in p],[q[2] for q in p],color=color,lw=1.8,label=f"Loop {l['id']} · approximately 50 m")
for ap in aps:
    ax.scatter(ap['x'],ap['z'],marker='o',s=28,color=ink,zorder=4)
    ax.annotate(identity[ap['id']],(ap['x'],ap['z']),xytext=(5,-12),textcoords='offset points',fontsize=9,color=ink)
ax.plot([p[0] for p in riser[1:]],[p[2] for p in riser[1:]],ls='--',color=ink,lw=1.3)
ax.scatter(M[0],M[2],marker='s',s=50,color=ink,zorder=5)
ax.annotate('M',(M[0],M[2]),xytext=(7,5),textcoords='offset points',fontweight='bold')
ax.scatter(heater[0],heater[2],marker='D',s=55,facecolors='none',edgecolors=ink,zorder=5)
ax.annotate('Riser candidate\nheater below',(heater[0],heater[2]),xytext=(15,-20),
            textcoords='offset points',fontsize=8,arrowprops={'arrowstyle':'-','color':ink})
ax.set(xlim=(-.1,8.3),ylim=(21,-.3),xlabel='Plan X (m)',ylabel='Plan Z (m)');ax.set_aspect('equal')
ax.spines[['top','right']].set_visible(False);ax.legend(loc='upper left',bbox_to_anchor=(1.08,-.015),frameon=False,fontsize=9)
side.text(0,1,'A ROUTING ENVELOPE, NOT CUT LOCATIONS',fontsize=13,fontweight='bold',color=ink,va='top')
notes=[
 ('100 m of active PEX', 'Two continuous approximately 50 m branches.\nThe drawing spreads heat exchange across the attic;\nactual supports, swept bends and duct crossings\nwill change these centerlines.'),
 ('114 m of collector stock', '57 m per branch including planning allowances.\nDo not count spare stock as active heat exchanger.\nNo concealed tees or sharp elbows at the drawn corners.'),
 (f'{2*common_one:.2f} m common pair; {data["common_pair_planning_cut_m"]} m planning stock', f'One-way geometry ≈{common_one:.2f} m including a 4.86 m rise.\nThis uses assumed floor/service heights and a diagonal\nattic path. Supply and return are insulated.'),
 ('M: serviceable two-branch manifold', 'X 4.20 / Y 3.00 / Z 11.40 m, all provisional.\nSeparate supply and return headers, balancing,\naccessible supports and leak containment.'),
 ('Water, ducts and radios share the attic', 'Keep service space around APs. Reroute conflicts\nafter locating joists, wiring, roof and HVAC members.\nNo unapproved drilling or notching of trusses.'),
 ('Keep the heavy equipment downstairs', '200 L nonpotable buffer and Rheem on verified support.\nOriginal HydroBoost stays intact; potable preheat\nrequires manufacturer acceptance. Freeze protection\nrequires a verified local design minimum.')]
y=.925
for title, body in notes:
    side.text(0,y,title,fontsize=12,fontweight='bold',color=teal,va='top')
    side.text(0,y-.032,body,fontsize=10.5,linespacing=1.45,color=ink,va='top');y-=.158
fig.suptitle('24 · Conditional attic collector routing',x=.08,y=.98,ha='left',fontsize=21,color=ink)
fig.text(.08,.035,'Source: traced house plan and clock-location reference; thermal reference: two 50 m loops. No field measurements.\nNot geographic north. All indicated dimensions are design assumptions, not approved drilling or pipe-cut instructions.',fontsize=9,color=muted)
fig.subplots_adjust(top=.93,bottom=.13,left=.08,right=.96)
for ext in ['svg','png']:fig.savefig(R/f'thermal-figures/24-thermal-routing.{ext}',dpi=150,facecolor=fig.get_facecolor())
plt.close(fig)
assert abs(sum(x['angular_centerline_m'] for x in loops)-100)<1e-8
assert all(x['planning_cut_m']==57 for x in loops)
print('Thermal layout: two 50 m centerline templates; common pair %.3f m; figure 24 generated.'%(2*common_one))

# Normalize generated SVG whitespace without changing vector geometry.
for svg_path in (Path(__file__).resolve().parents[1] / 'thermal-figures').glob('24-*.svg'):
    svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")
