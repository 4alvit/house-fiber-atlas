raise SystemExit('Historical thermal-layout private inputs are unavailable; use the preserved private source and input archive for reproduction.')
"""Concept geometry for direct potable-water preheat using attic PEX branches."""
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
architecture = read('source/architecture.json')
rooms = architecture['rooms']
aps = [e for e in read('data/design.json')['endpoints'] if e['kind'] == 'ap']
placement = read('data/mist-placement-analysis.json')['selected']['assignment']
identity = {v: k for k, v in placement.items()}

# Angular centerline templates; actual swept bends, obstructions and accessible
# supporting members must be surveyed. Neither these vertices nor the assumed height is a survey.
M = 'REQUIRES_PRIVATE_LAYOUT_M'
loop_a = 'REQUIRES_PRIVATE_LAYOUT_LOOP_A'
loop_b = 'REQUIRES_PRIVATE_LAYOUT_LOOP_B'
length = lambda p: sum(math.dist(a, b) for a, b in zip(p, p[1:]))
loops = []
for name, p in [('A', loop_a), ('B', loop_b)]:
    loops.append({'id': name, 'vertices_xyz_m': [[x, 'REQUIRES_PRIVATE_ATTIC_Y_BRANCHES', z] for x, z in p],
                  'angular_centerline_m': length(p),
                  'planning_cut_m': math.ceil(round(length(p)*1.10+2,8)),
                  'function': 'One parallel potable branch from inlet header to outlet header at M',
                  'status': 'Concept routing envelope; not a shop drawing or verified clear path'})

heater = 'REQUIRES_PRIVATE_LAYOUT_HEATER'
service = [heater[0], heater[1]+'REQUIRES_PRIVATE_SERVICE_HEIGHT', heater[2]]
# The plan establishes a wall here, not an open or continuous pipe cavity.
# Keep the garage offset explicit instead of passing vertically through the
# upper floor at the assumed heater position.
dining_front_z = max(p[1] for room in rooms if room['id'] == 'REQUIRES_PRIVATE_SELECTOR_47' for p in room['polygon'])
living_rear_z = min(p[1] for room in rooms if room['id'] == 'REQUIRES_PRIVATE_SELECTOR_48' for p in room['polygon'])
partition_z = (dining_front_z + living_rear_z) / 2
partition_base = [heater[0], service[1], partition_z]
partition_top = [heater[0], 'REQUIRES_PRIVATE_ATTIC_Y_PARTITION', partition_z]
riser = [service, partition_base, partition_top, M]
common_parts = {'garage_offset_m': length(riser[:2]),
                'partition_rise_m': length(riser[1:3]),
                'attic_path_m': length(riser[2:])}
clock_path = 'REQUIRES_PRIVATE_FIXTURE_SOURCE_PATH'
clock = next(item for item in read(clock_path)['items'] if item['id'] == 'REQUIRES_PRIVATE_SELECTOR_57')
# The selected opening is the adjacent passage; the proposed point must be on its solid east side.
passage = next(opening for opening in architecture['openings'] if opening['id'] == 'REQUIRES_PRIVATE_SELECTOR_59')
assert partition_top[0] > passage['rect_m'][2]
assert dining_front_z < partition_z < living_rear_z
common_one = length(riser)
data = {
    'as_of': '2026-10-15', 'status': 'Preliminary concept; unmeasured and unapproved for cutting',
    'circuit_type': 'direct_potable_mains_preheat',
    'flow_sequence': ['Potable mains at downstairs service', 'Potable up-riser',
                      'Two parallel 50 m attic branches', 'Preheated potable down-riser',
                      'Unresolved temperature-limit and connection detail', 'Rheem cold inlet reference'],
    'frame': 'Private frame input unavailable; metres; not geographic north',
    'heater_floor_point_xyz_m': heater,
    'heater_point_source': 'Private heater/fixture location input unavailable (photo estimate); final footprint not measured.',
    'winter_freeze_context': 'Private reported climate context unavailable; no measured design minimum supplied.',
    'height_assumptions': {'garage_floor_y_m': 'REQUIRES_PRIVATE_HEIGHT_GARAGE_FLOOR_Y_M', 'service_above_garage_floor_m': 'REQUIRES_PRIVATE_HEIGHT_SERVICE_ABOVE_GARAGE_FLOOR_M', 'attic_y_m': 'REQUIRES_PRIVATE_HEIGHT_ATTIC_Y_M'},
    'manifold_xyz_m': M, 'common_one_way_vertices_xyz_m': riser,
    'common_pipes': [
        {'id': 'potable_up_riser', 'function': 'Mains water to attic inlet header',
         'vertices_xyz_m': riser, 'geometry_m': common_one},
        {'id': 'preheated_down_riser', 'function': 'Attic outlet header to Rheem cold-inlet connection reference',
         'vertices_xyz_m': list(reversed(riser)), 'geometry_m': common_one}
    ],
    'common_route_mode': 'REQUIRES_PRIVATE_SELECTED_ROUTE_MODE',
    'common_one_way_components_m': common_parts,
    'partition_riser_candidate': {
        'base_xyz_m': partition_base, 'attic_xyz_m': partition_top,
        'wall_centerline_z_m': partition_z,
        'wall_plan_faces_z_m': [dining_front_z, living_rear_z],
        'clock_reference': {'source': clock_path, 'id': clock['id'],
                            'position_m': clock['position_m'], 'notes': clock['notes']},
        'basis': 'Midpoint between the modeled opposing wall faces, east of the selected passage, near the private photo-estimated fixture reference.',
        'status': 'Candidate partition route only; cavity width, continuity, obstructions, structural members and permitted penetrations are unverified.',
        'installation_requirement': 'Inspect from above and below; select a permitted cavity or designed enclosure without arbitrary drilling or notching. Relocate and recalculate if unavailable.'
    },
    'common_one_way_geometry_m': common_one, 'common_pair_geometry_m': 2*common_one,
    'common_pair_planning_cut_m': 2*math.ceil(common_one*1.15+1),
    'loops': loops,
    'collector_angular_centerline_total_m': sum(x['angular_centerline_m'] for x in loops),
    'collector_planning_cut_total_m': sum(x['planning_cut_m'] for x in loops),
    'reference_model_note': f'Direct potable concept: two parallel 50 m attic branches plus {2*common_one:.2f} m of insulated up/down pipe via the candidate partition riser. The legacy loops geometry key denotes pipe shape, not circulation. Cut allowances are spare stock; installed lengths determine contained water volume and pressure loss.',
    'installation_constraints': [
        'Determine ceiling joists, roof members, wiring and HVAC before fixing a route; never drill or notch trusses from this drawing.',
        'The selected partition is a candidate riser, not a verified open cavity. Its plan thickness is not usable pipe space; inspect the complete garage-to-attic path and maintain required separation.',
        'Each parallel branch has distinct inlet and outlet connections at M; coincident drawn endpoints are schematic, not a hydraulic short circuit.',
        'Use tubing and fittings certified for potable water at the actual temperature and pressure, with compatible headers and swept bends meeting the exact minimum radius; no sharp field corners.',
        'Maintain service access to APs and future ventilation ducts; separate water from energized equipment and place no joints over it.',
        'Attic pipe must exchange heat with air, not be buried in insulation; shade/protect tubing from UV and hot flues.',
        'Manifold requires a reachable supporting frame, leak detection and a containment/drain strategy; no hidden joints in the ceiling.',
        'Rheem/HydroBoost mixing connection: private installed arrangement unavailable. Permitted preheated-inlet limits and the connection/temperature-protection detail remain unresolved; no setpoint is selected here.',
        'A cold service-bypass requires a designed operating and stagnation-management arrangement; bypassed wet attic pipe cannot remain an abandoned warm dead leg.',
        'Rheem T&P relief and its separate discharge remain independent of the attic path.',
        'The potable up-riser, preheated down-riser and any sensor cable need an approved sealed penetration through any garage fire separation.'
    ],
    'source_sha256': {p: hashlib.sha256((R/p).read_bytes()).hexdigest() for p in
                      ['source/architecture.json', 'data/design.json', 'data/mist-placement-analysis.json', clock_path]}
}
(R/'data/thermal-layout.json').write_text(json.dumps(data, indent=2)+'\n')
with (R/'exports/thermal-route-vertices.csv').open('w', newline='') as f:
    w=csv.writer(f, lineterminator="\n");w.writerow(['route','vertex','x_m','y_m','z_m','status'])
    for route, points in [(x['id'], x['vertices_xyz_m']) for x in loops]+[(x['id'],x['vertices_xyz_m']) for x in data['common_pipes']]:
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
    if room['id'] in 'REQUIRES_PRIVATE_LOWER_LABEL_ROOMS': label[1] -= .55
    ax.text(*label, room['name'], fontsize=8, color=muted, ha='center', va='center',
            bbox=dict(facecolor='#fafaf6',edgecolor='none',alpha=.85,pad=1))
for l, color in zip(loops,[teal,orange]):
    p=l['vertices_xyz_m'];ax.plot([q[0] for q in p],[q[2] for q in p],color=color,lw=1.8,label=f"Potable branch {l['id']} · approximately 50 m")
for ap in aps:
    ax.scatter(ap['x'],ap['z'],marker='o',s=28,color=ink,zorder=4)
    ax.annotate(identity[ap['id']],(ap['x'],ap['z']),xytext=(5,-12),textcoords='offset points',fontsize=9,color=ink)
ax.plot([p[0] for p in riser[2:]],[p[2] for p in riser[2:]],ls='--',color=ink,lw=1.3)
ax.plot([p[0] for p in riser[:2]],[p[2] for p in riser[:2]],ls=':',color=ink,lw=1.5)
ax.scatter(M[0],M[2],marker='s',s=50,color=ink,zorder=5)
ax.annotate('M',(M[0],M[2]),xytext=(7,5),textcoords='offset points',fontweight='bold')
ax.scatter(partition_top[0],partition_top[2],marker='D',s=45,color=ink,zorder=5)
ax.annotate('Selected partition\ncavity unverified',(partition_top[0],partition_top[2]),xytext=(16,24),
            textcoords='offset points',fontsize=8,arrowprops={'arrowstyle':'-','color':ink})
ax.scatter(heater[0],heater[2],marker='o',s=45,facecolors='none',edgecolors=ink,zorder=5)
ax.annotate('Heater below\nassumed position',(heater[0],heater[2]),xytext=(15,-24),
            textcoords='offset points',fontsize=8,arrowprops={'arrowstyle':'-','color':ink})
ax.set(xlim='REQUIRES_PRIVATE_SITE_AXIS_XLIM',ylim='REQUIRES_PRIVATE_SITE_AXIS_YLIM',xlabel='Plan X (m)',ylabel='Plan Z (m)');ax.set_aspect('equal')
ax.spines[['top','right']].set_visible(False);ax.legend(loc='upper left',bbox_to_anchor=(1.08,-.015),frameon=False,fontsize=9)
side.text(0,1,'A ROUTING ENVELOPE, NOT CUT LOCATIONS',fontsize=13,fontweight='bold',color=ink,va='top')
notes=[
 ('100 m of potable attic PEX', 'Two parallel approximately 50 m potable branches.\nMains water rises, traverses A or B, then descends\nto the Rheem cold-inlet connection reference.\nActual supports and swept bends change these lengths.'),
 ('114 m of collector stock', '57 m per branch including planning allowances.\nSpare stock is not installed heat-collecting pipe.\nNo concealed tees or sharp elbows at the drawn corners.'),
 (f'{2*common_one:.2f} m up/down pair; {data["common_pair_planning_cut_m"]} m planning stock', f'Each way: {common_parts["garage_offset_m"]:.2f} m garage offset + {common_parts["partition_rise_m"]:.2f} m rise\n+ {common_parts["attic_path_m"]:.2f} m attic path = {common_one:.2f} m. Both pipes insulated.\nCandidate partition cavity is unverified;\ninspect it before designing penetrations.'),
 ('M: separate potable inlet/outlet headers', 'Private manifold coordinates unavailable; all provisional.\nEach branch connects the two distinct headers.\nTheir coincident map points do not mean a short circuit.\nProvide access, supports and leak containment.'),
 ('Water, ducts and radios share the attic', 'Keep service space around APs. Reroute conflicts\nafter locating joists, wiring, roof and HVAC members.\nNo unapproved drilling or notching of trusses.'),
 ('Rheem cold inlet reference endpoint', 'HydroBoost mixing connection: private installed arrangement unavailable.\nInlet limits and connection protection are unresolved.\nService bypass must address wet-pipe stagnation.\nT&P discharge remains separate. See figure 30.')]
y=.925
for title, body in notes:
    side.text(0,y,title,fontsize=12,fontweight='bold',color=teal,va='top')
    side.text(0,y-.032,body,fontsize=10.5,linespacing=1.45,color=ink,va='top');y-=.158
fig.suptitle('24 · Direct potable preheat: conceptual attic routing',x=.08,y=.98,ha='left',fontsize=21,color=ink)
fig.text(.08,.035,'Source: private plan and fixture reference unavailable; two parallel 50 m potable branches. No field measurements.\nNot geographic north. All dimensions are assumptions; potable-water and inlet-protection design is unresolved. Not an installation release.',fontsize=9,color=muted)
fig.subplots_adjust(top=.93,bottom=.13,left=.08,right=.96)
for ext in ['svg','png']:fig.savefig(R/f'thermal-figures/24-thermal-routing.{ext}',dpi=150,facecolor=fig.get_facecolor())
plt.close(fig)
assert abs(sum(x['angular_centerline_m'] for x in loops)-100)<1e-8
assert all(x['planning_cut_m']==57 for x in loops)
print('Thermal layout: two 50 m centerline templates; common pair %.3f m; figure 24 generated.'%(2*common_one))

# Normalize generated SVG whitespace without changing vector geometry.
for svg_path in (Path(__file__).resolve().parents[1] / 'thermal-figures').glob('24-*.svg'):
    svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")
