"""Generate two conceptual room-ventilation layouts, independently of cable routing.

Lengths are shortest zero-width centerlines in the traced attic footprint plus
an assumed ceiling descent. They are not installed duct or purchase lengths.
"""
raise SystemExit('Historical private room-layout inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import csv
import hashlib
import heapq
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon as PatchPolygon
from shapely.geometry import LineString, Point, Polygon


ROOT = Path(__file__).resolve().parents[1]
INK, MUTED = '#173443', '#657680'
SUPPLY, EXTRACT, AP = '#1675a8', '#c47722', '#67707e'


def path_length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def shortest_path(start, end, footprint):
    """Visibility-graph shortest path; no rafters or equipment obstacles modeled."""
    start, end = tuple(start), tuple(end)
    poly = Polygon(footprint).buffer(1e-9)
    assert poly.covers(Point(start)) and poly.covers(Point(end))
    def visible(a, b):
        return a == b or poly.covers(LineString([a, b]))
    if visible(start, end):
        return [list(start), list(end)]
    nodes = [start, end] + [tuple(p) for p in footprint]
    graph = [[] for _ in nodes]
    for i, a in enumerate(nodes):
        for j, b in enumerate(nodes[:i]):
            if visible(a, b):
                distance = math.dist(a, b)
                graph[i].append((j, distance))
                graph[j].append((i, distance))
    heap, distances, previous = [(0, 0)], {0: 0}, {}
    while heap:
        distance, i = heapq.heappop(heap)
        if distance > distances[i] + 1e-10:
            continue
        if i == 1:
            break
        for j, weight in graph[i]:
            proposed = distance + weight
            if proposed < distances.get(j, math.inf) - 1e-10:
                distances[j], previous[j] = proposed, i
                heapq.heappush(heap, (proposed, j))
    path = [1]
    while path[-1] != 0:
        path.append(previous[path[-1]])
    return [list(nodes[i]) for i in reversed(path)]


def furniture_polygon(item):
    p, size = item['position_m'], item['dimensions_m']
    angle = math.radians(item['rotation_deg'])
    points = []
    for x, z in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        dx, dz = x * size['width'] / 2, z * size['depth'] / 2
        points.append([p['x'] + dx * math.cos(angle) + dz * math.sin(angle),
                       p['z'] - dx * math.sin(angle) + dz * math.cos(angle)])
    return points


def generate_data():
    architecture_path = ROOT / 'source/architecture.json'
    design_path = ROOT / 'data/design.json'
    furniture_path = ROOT.parent / 'REQUIRES_PRIVATE_FURNITURE_ARCHIVE.json'
    study_path = ROOT / 'research/room-ventilation-design.md'
    architecture = json.loads(architecture_path.read_text())
    design = json.loads(design_path.read_text())
    furniture_model = json.loads(furniture_path.read_text())
    room_polygons = {r['id']: Polygon(r['polygon']) for r in architecture['rooms']}
    ceiling_y, attic_y = 'REQUIRES_PRIVATE_CEILING_HEIGHT', 'REQUIRES_PRIVATE_ROUTE_HEIGHT'
    service = ['REQUIRES_PRIVATE_SERVICE_X', attic_y, 'REQUIRES_PRIVATE_SERVICE_Z']
    aps = [{k: e[k] for k in ['id', 'room', 'x', 'y', 'z']}
           for e in design['endpoints'] if e['kind'] == 'ap']
    furniture_ids = 'REQUIRES_PRIVATE_FURNITURE_SELECTION'
    furniture = []
    for item in furniture_model['inventory']:
        if item['id'] in furniture_ids:
            fields = {k: item[k] for k in ['id', 'name', 'room', 'position_m',
                                          'dimensions_m', 'rotation_deg', 'notes']}
            fields['polygon_xz_m'] = furniture_polygon(item)
            fields['status'] = 'Photo-estimated furniture footprint, not field measured.'
            furniture.append(fields)
    assert len(furniture) == len(furniture_ids)
    proposals = [
        ('S1', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'supply', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted. Diffuser throw must avoid the bed.'),
        ('S2', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'supply', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted. Confirm chair/dresser clearance and throw.'),
        ('S3', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'supply', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted. Check curtains, chairs and throw.'),
        ('S4', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'supply', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted. avoid directing a cold jet at seating.'),
        ('R1', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'extract', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted.'),
        ('R2', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'extract', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted.'),
        ('R3', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'extract', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted. exact throw and acoustic behavior unverified.'),
        ('R4', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'extract', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted.'),
        ('RC', 'REQUIRES_PRIVATE_TERMINAL_ROOM', 'extract', 'REQUIRES_PRIVATE_TERMINAL_X', 'REQUIRES_PRIVATE_TERMINAL_Z', 'REQUIRES_PRIVATE_TERMINAL_OPENING',
         'Private placement omitted. Carries the sum of all four supply flows.'),
    ]
    terminals = []
    for ident, room, function, x, z, opening, basis in proposals:
        point = Point(x, z)
        assert room_polygons[room].contains(point), (ident, 'outside room')
        overlaps = [f['id'] for f in furniture if f['room'] == room and
                    Polygon(f['polygon_xz_m']).covers(point)]
        assert not overlaps, (ident, overlaps)
        nearest = min(aps, key=lambda ap: math.hypot(ap['x'] - x, ap['z'] - z))
        terminals.append(dict(id=ident, room=room, function=function, xyz=[x, ceiling_y, z],
                              opening_reference=opening, basis=basis,
                              status='Conceptual point, not an approved cutout or diffuser placement.',
                              ceiling='REQUIRES_PRIVATE_CEILING_DESCRIPTION',
                              nearest_ap_id=nearest['id'],
                              nearest_ap_plan_distance_m=math.hypot(nearest['x'] - x, nearest['z'] - z),
                              above_selected_furniture_ids=overlaps))
    options = []
    for ident, title, selected_ids, note in [
        ('A', 'Paired supply and extract in every room', ['S1', 'S2', 'S3', 'S4', 'R1', 'R2', 'R3', 'R4'],
         'Eight room terminals. Dedicated room extracts reduce dependence on door transfer paths; balancing and acoustic treatment still required.'),
        ('B', 'Four supplies and one central extract', ['S1', 'S2', 'S3', 'S4', 'RC'],
         'Five room terminals. Supplied rooms require designed and measured closed-door transfer paths. RC carries total system flow; its duct/terminal cannot be assumed equal to a room branch.'),
    ]:
        routes = []
        for terminal in terminals:
            if terminal['id'] not in selected_ids:
                continue
            x, _, z = terminal['xyz']
            path = shortest_path([service[0], service[2]], [x, z], architecture['attic_footprint'])
            xyz = [[px, attic_y, pz] for px, pz in path] + [terminal['xyz']]
            line = LineString(path)
            route = dict(option=ident, terminal_id=terminal['id'], room=terminal['room'],
                         function=terminal['function'], path_xz=path, route_xyz=xyz,
                         attic_m=path_length(path), descent_m=attic_y - ceiling_y,
                         geometric_m=path_length(xyz),
                         endpoint_x_m=x, endpoint_y_m=ceiling_y, endpoint_z_m=z,
                         flow_direction='service_to_terminal' if terminal['function'] == 'supply' else 'terminal_to_service',
                         coordinate_order='Service reference to terminal; extract air flows in reverse.',
                         minimum_ap_center_plan_distance_m=min(line.distance(Point(a['x'], a['z'])) for a in aps))
            assert abs(route['geometric_m'] - route['attic_m'] - route['descent_m']) < 1e-9
            assert route['geometric_m'] >= math.dist(service, terminal['xyz']) - 1e-9
            assert Polygon(architecture['attic_footprint']).buffer(1e-8).covers(line)
            routes.append(route)
        options.append(dict(id=ident, title=title, note=note, terminal_ids=selected_ids,
                            terminal_count=len(routes), supply_count=4, extract_count=len(routes)-4,
                            routes=routes, total_branch_geometric_m=sum(r['geometric_m'] for r in routes),
                            supply_geometric_m=sum(r['geometric_m'] for r in routes if r['function']=='supply'),
                            extract_geometric_m=sum(r['geometric_m'] for r in routes if r['function']=='extract'),
                            longest_branch_geometric_m=max(r['geometric_m'] for r in routes),
                            total_descent_m=sum(r['descent_m'] for r in routes)))
    assert [o['terminal_count'] for o in options] == [8, 5]
    paths = [architecture_path, design_path, study_path, furniture_path]
    data = dict(
        schema_version=1, generated_by='scripts/render_room_ventilation_layout.py', reviewed_on='2026-10-15',
        frame='X right, Z down original plan, Y up; metres; not geographic north.',
        source_sha256={str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else '../REQUIRES_PRIVATE_FURNITURE_ARCHIVE.json':
                       hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        service_zone=dict(id='SZ', reference_xyz=service, footprint=None,
                          status='Conceptual service zone. Not an approved attic installation site.',
                          unknown=['unit body dimensions', 'ambient-temperature limits', 'mounting orientation',
                                   'structural support', 'filter/core service envelope', 'port offsets', 'drain requirements']),
        ceiling_y_m=ceiling_y, attic_route_y_m=attic_y, terminal_cutout_dimensions=None,
        method='Zero-width shortest visibility paths inside the assumed connected attic footprint, then a vertical descent. All separate supply/extract branch references coincide at SZ solely for this comparison.',
        limitations=[
            'This is a geometric lower-bound branch comparison, not a duct sizing, fan-pressure or purchase schedule.',
            'Real manifolds, unit connections, bends, silencers, finite duct width, supports and clearances add length and space.',
            'Crossings and overlapping lines are independent ducts, not tees or shared air paths; vertical clearance is not modeled.',
            'Roof shape, insulation depth, joists, obstructions and service access are unmeasured; the route plane is only assumed.',
            'Two unsurveyed outdoor ducts (outdoor intake and exhaust discharge) are excluded, not assigned zero length.',
            'The central-extract option also excludes unselected/unmeasured room transfer grilles or jump ducts.',
            'AP centers are shown for coordination. Reported separations are geometry only, not verified clearance requirements.',
            'Furniture and bed bounds are photo estimates; avoiding their plan footprint does not prove acceptable diffuser throw.',
            'No connection to HPWH process-air ducts, attic ventilation, garage air, range hood or dryer exhaust is proposed.',
            'Ceiling material requires private site records; inspect before selecting cutouts.'
        ],
        outdoor_connections=[dict(id='OA', function='Outdoor air intake to unit', route_xyz=None, length_m=None, status='Unsurveyed and excluded'),
                             dict(id='EA', function='Unit exhaust to outdoors', route_xyz=None, length_m=None, status='Unsurveyed and excluded')],
        plan=dict(rooms=architecture['rooms'], openings=architecture['openings'], attic_footprint=architecture['attic_footprint']),
        aps=aps, furniture=furniture, terminals=terminals, options=options,
        difference_A_minus_B_branch_m=options[0]['total_branch_geometric_m']-options[1]['total_branch_geometric_m'],
        checks=dict(room_containment=True, selected_furniture_overlap=False, paths_inside_model_footprint=True,
                    xyz_lengths_match_components=True, cable_topology_modified=False))
    return data


def draw_map(ax, data, option):
    target = 'REQUIRES_PRIVATE_TARGET_ROOMS'
    for room in data['plan']['rooms']:
        if room['id'] in 'REQUIRES_PRIVATE_ROOM_SELECTION':
            continue
        ax.add_patch(PatchPolygon(room['polygon'], closed=True, facecolor='#edf5f7' if room['id'] in target else '#f5f4f0',
                                  edgecolor='#91a2a8', lw=.75, zorder=0))
        px, pz = room['label']
        if room['id'] in 'REQUIRES_PRIVATE_ROOM_SELECTION':
            px, pz = 'REQUIRES_PRIVATE_ROOM_LABEL_POSITIONS'[room['id']]
        ax.text(px, pz, room['id'], fontsize=9, weight='bold', color=MUTED, ha='center', va='center', zorder=4)
    for opening in data['plan']['openings']:
        x0, z0, x1, z1 = opening['rect_m']
        color = '#57a9c0' if opening['type']=='window' else 'white'
        if z1-z0 > x1-x0:
            ax.plot([(x0+x1)/2]*2, [z0,z1], color=color, lw=3, zorder=2)
        else:
            ax.plot([x0,x1], [(z0+z1)/2]*2, color=color, lw=3, zorder=2)
    for furniture in data['furniture']:
        ax.add_patch(PatchPolygon(furniture['polygon_xz_m'], facecolor='#dfd9e9', edgecolor='#ac9ebd',
                                  lw=.65, hatch='///', alpha=.55, zorder=1))
    for route in option['routes']:
        path = route['path_xz']
        color = SUPPLY if route['function']=='supply' else EXTRACT
        ax.plot([p[0] for p in path], [p[1] for p in path], c=color, lw=1.5,
                ls='-' if route['function']=='supply' else '--', alpha=.85, zorder=3)
        # Air direction is independent of stored path order.
        a,b=path[-2],path[-1]
        p=[a[i]+.67*(b[i]-a[i]) for i in [0,1]]
        q=[a[i]+.76*(b[i]-a[i]) for i in [0,1]]
        if route['function']=='extract':p,q=q,p
        ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='-|>', color=color, lw=1.2), zorder=4)
    for ap in data['aps']:
        ax.scatter(ap['x'],ap['z'],marker='s',facecolor='white',edgecolor=AP,s=29,zorder=5)
        ax.annotate(ap['id'],(ap['x'],ap['z']),xytext=(6,-11),textcoords='offset points',fontsize=7.5,color=AP)
    for terminal in data['terminals']:
        if terminal['id'] not in option['terminal_ids']:continue
        x,_,z=terminal['xyz'];color=SUPPLY if terminal['function']=='supply' else EXTRACT
        ax.scatter(x,z,marker='o' if terminal['function']=='supply' else '^',s=65,c=color,edgecolor='white',lw=.8,zorder=6)
        offsets={'S1':(-22,-2),'R1':(-22,-2),'S2':(-23,3),'R2':(-23,3),'S3':(-22,3),
                 'R3':(-23,3),'S4':(9,0),'R4':(9,0),'RC':(12,-4)}
        ax.annotate(terminal['id'],(x,z),xytext=offsets[terminal['id']],textcoords='offset points',
                    fontsize=9,weight='bold',color=color,zorder=7)
    sx,_,sz=data['service_zone']['reference_xyz']
    ax.scatter(sx,sz,marker='D',s=85,c=INK,edgecolor='white',zorder=8)
    ax.annotate('SZ',(sx,sz),xytext=(12,11),textcoords='offset points',weight='bold',fontsize=9,color=INK)
    ax.set_xlim(-.55,'REQUIRES_PRIVATE_PLAN_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_PLAN_EXTENT',-.45);ax.set_aspect('equal')
    ax.set_xlabel('X, m');ax.set_ylabel('Z, m · front of house ↓')
    ax.set_xticks(range(0,'REQUIRES_PRIVATE_PLAN_TICK_EXTENT',2));ax.set_yticks(range(0,'REQUIRES_PRIVATE_PLAN_TICK_EXTENT',2));ax.tick_params(labelsize=8)
    ax.grid(alpha=.12);ax.spines[['top','right']].set_visible(False)
    ax.set_title(f"OPTION {option['id']} · {option['terminal_count']} room terminals\n"
                 f"{option['total_branch_geometric_m']:.1f} m modeled branch centerlines",fontsize=12,color=INK,weight='bold',pad=12)


def render(data):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','svg.hashsalt':'room-ventilation-27'})
    fig=plt.figure(figsize=(17.8,13.4),facecolor='white')
    gs=fig.add_gridspec(1,3,width_ratios=[1,1,1.08],left=.045,right=.98,top=.885,bottom=.16,wspace=.19)
    for i,option in enumerate(data['options']):draw_map(fig.add_subplot(gs[i]),data,option)
    ax=fig.add_subplot(gs[2]);ax.axis('off')
    ax.text(0,1,'HOW TO READ THIS PLAN',va='top',fontsize=14,weight='bold',color=INK)
    ax.text(0,.955,'Four supplies are shared by both options.\nA adds four separate room extracts.\nB uses one central extract (RC).',va='top',fontsize=11,linespacing=1.6,color=INK)
    handles=[Line2D([0],[0],color=SUPPLY,marker='o',label='Supply air to room'),
             Line2D([0],[0],color=EXTRACT,ls='--',marker='^',label='Extract air from room'),
             Line2D([0],[0],color=INK,marker='D',ls='',label='SZ: conceptual service reference'),
             Line2D([0],[0],color=AP,marker='s',markerfacecolor='white',ls='',label='Existing AP cable center'),
             PatchPolygon([[0,0],[1,0],[1,1]],facecolor='#dfd9e9',hatch='///',edgecolor='#ac9ebd',label='Estimated bed / sofa / desk')]
    ax.legend(handles=handles,loc='upper left',bbox_to_anchor=(-.015,.86),frameon=False,fontsize=10,handlelength=2.4,labelspacing=.85)
    ax.text(0,.66,'BRANCH LENGTHS · geometry only',fontsize=12,weight='bold',color=INK)
    ax.text(0,.622,'ID     Room / function',fontsize=10,weight='bold',color=MUTED)
    ax.text(.99,.622,'3D length',ha='right',fontsize=10,weight='bold',color=MUTED)
    lengths={r['terminal_id']:r['geometric_m'] for o in data['options'] for r in o['routes']}
    names='REQUIRES_PRIVATE_ROOM_NAMES'
    y=.581
    for t in data['terminals']:
        c=SUPPLY if t['function']=='supply' else EXTRACT
        ax.text(0,y,t['id'],weight='bold',color=c)
        ax.text(.12,y,names[t['room']],fontsize=10,color=INK)
        ax.text(.99,y,f"{lengths[t['id']]:.2f} m",ha='right',fontsize=10,color=c)
        y-=.033
    ax.text(0,.245,'SERVICE ZONE IS NOT AN EQUIPMENT FOOTPRINT',fontsize=10.5,weight='bold',color=EXTRACT)
    ax.text(0,.218,'Unit size, heat limits, port locations and access\nare unknown. Confirm an approved location.\nRoute and terminal heights require private site records.\nNo opening size or approved cutout is shown.',va='top',fontsize=10,linespacing=1.6,color=INK)
    ax.text(0,.09,'B NEEDS CLOSED-DOOR TRANSFER PATHS',fontsize=10.5,weight='bold',color=INK)
    ax.text(0,.061,'RC carries all four room flows. Transfer grilles /\njump ducts are not designed or counted here.\nTwo outdoor ducts, fittings and unit tails excluded.',va='top',fontsize=10,linespacing=1.6,color=INK)
    fig.suptitle('27 · Four-room ventilation: two conceptual attic layouts',x=.045,ha='left',y=.975,fontsize=21,weight='bold',color=INK)
    fig.text(.045,.928,'SEPARATE AIR CIRCUIT · no connection to the water heater, attic vents, garage air, range hood or dryer',fontsize=11,color=MUTED)
    fig.text(.045,.043,'Shortest zero-width paths in the traced attic footprint + assumed descents. Independent branches; line crossings are not tees.\nUnsurveyed joists, finite duct sizes, insulation and bends may change every route. Furniture is photo-estimated; diffuser throw remains unverified.\nCeiling material requires private site records. Survey and select real boots before cutting.',fontsize=10,color=MUTED,linespacing=1.5)
    out=ROOT/'thermal-figures';out.mkdir(exist_ok=True)
    for suffix in ['svg','png']:
        fig.savefig(out/f'27-room-ventilation-layout.{suffix}',dpi=180,metadata={'Date':None} if suffix=='svg' else None)
    plt.close(fig)


def main():
    data=generate_data()
    (ROOT/'data/room-ventilation-layout.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    fields=['option','terminal_id','room','function','endpoint_x_m','endpoint_y_m','endpoint_z_m',
            'attic_m','descent_m','geometric_m','flow_direction','minimum_ap_center_plan_distance_m','path_xz','route_xyz']
    with (ROOT/'exports/room-ventilation-routes.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');writer.writeheader()
        for option in data['options']:
            for row in option['routes']:
                writer.writerow({k:json.dumps(row[k],separators=(',',':')) if isinstance(row[k],list) else row[k] for k in fields})
    render(data)
    for option in data['options']:
        print(f"{option['id']}: {option['terminal_count']} terminals; {option['total_branch_geometric_m']:.3f} m total; longest {option['longest_branch_geometric_m']:.3f} m")


if __name__=='__main__':
    main()

# Normalize generated SVG whitespace without changing vector geometry.
for svg_path in (Path(__file__).resolve().parents[1] / 'thermal-figures').glob('27-*.svg'):
    svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")
