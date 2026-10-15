"""Check geometry, independent route costs and generated deliverables before delivery."""
raise SystemExit('Historical private layout validation expectations are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import csv, json, math, re, xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
from shapely.geometry import Point, LineString, Polygon
from PIL import Image

R = Path(__file__).resolve().parents[1]
a = json.loads((R/'source/architecture.json').read_text())
d = json.loads((R/'data/design.json').read_text())
r = json.loads((R/'data/results.json').read_text())
p = d['parameters']; g = d['garage']; gy = g['elevations']['garage_ceiling_service_y_upper_m']
ends = {e['id']: e for e in d['endpoints']}
candidates = {c['id']: c for c in d['candidates']}
risers = {s['id']: s for s in g['risers']}
garage_ends = [e for e in ends.values() if e['floor'] == 'garage']
assert d['version'] == r['design_version'] == 4
assert len(d['endpoints']) == len(ends) == 18
assert len(candidates) == 3 and len(r['cables']) == 54
assert len(garage_ends) == 4 and len(risers) == 4
assert len(r['garage_riser_alternatives']) == 48
assert g['route_contract']['garage_switch'] is False
assert d['user_confirmed']['garage_independent_copper_runs'] == 'REQUIRES_PRIVATE_BASE_GARAGE_INDEPENDENT_RUNS'
assert len({tuple(ends[key][axis] for axis in ['x','y','z']) for key in 'REQUIRES_PRIVATE_BASE_COLOCATED_IDS'}) == 1
assert d['user_confirmed']['porch'] == 'REQUIRES_PRIVATE_BASE_PORCH_DESCRIPTION'
assert d['user_confirmed']['att_input'] == 'REQUIRES_PRIVATE_BASE_PROVIDER_INPUT_DESCRIPTION'
assert len(d['fiber']['strands']) == 2 and d['fiber']['spare_strands'] == 0
assert d['fiber']['att_feeder_length_m'] is None
assert d['fiber']['strands'][0]['active_ethernet_optics'] is False
assert d['fiber']['strands'][1]['service'] == '10G Ethernet LAN'
assert d['fiber']['ten_gigabit_optics_verified'] is False
assert d['shed']['router']['physical_port_limit_gbps'] == 1
assert {e['room'] for e in ends.values() if e['kind'] == 'ap'} == 'REQUIRES_PRIVATE_BASE_AP_ROOM_IDS'
assert d['fiber']['house_drop_xz'] == d['fiber']['waypoints_xz'][0], 'Conflicting fiber drop coordinates'
assert all(c['y'] == p['switch_y_m'] for c in candidates.values()), 'Grid baseline requires equal mounting heights'
assert r['garage'] == g

poly = Polygon(a['attic_footprint'])
safe = poly.buffer(1e-7)
garage_poly = Polygon(g['garage_polygon_xz_m']).buffer(1e-7)
lane = g['garage_perimeter_ceiling_lane_xz_m']
ring = LineString(lane + [lane[0]])

def close(actual, expected):
    assert math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-8), (actual, expected)

def length(path):
    return sum(math.dist(u, v) for u, v in zip(path, path[1:]))

def clear(u, v):
    return u == v or safe.covers(LineString([u, v]))

# A separate all-pairs boundary solver checks the calculation's Dijkstra paths,
# including every reported optimization-grid point. It uses source geometry,
# not the generated path vertices or component totals.
vertices = [tuple(v) for v in a['attic_footprint']]
n = len(vertices)
distance = [[math.dist(u, v) if clear(u, v) else math.inf for v in vertices] for u in vertices]
for k in range(n):
    for i in range(n):
        for j in range(n):
            distance[i][j] = min(distance[i][j], distance[i][k] + distance[k][j])

@lru_cache(None)
def to_terminal(end):
    visible = [(j, math.dist(v, end)) for j, v in enumerate(vertices) if clear(v, end)]
    return tuple(min(distance[i][j] + tail for j, tail in visible) for i in range(n))

@lru_cache(None)
def direct_or_boundary(start, end):
    if clear(start, end):
        return math.dist(start, end)
    tails = to_terminal(end)
    return min(math.dist(start, v) + tails[i] for i, v in enumerate(vertices) if clear(start, v))

def perimeter_distance(start, end):
    assert ring.distance(Point(start)) < 1e-7 and ring.distance(Point(end)) < 1e-7
    delta = abs(ring.project(Point(start)) - ring.project(Point(end)))
    return min(delta, ring.length-delta)

for shaft in risers.values():
    assert poly.contains(Point(shaft['attic_anchor_xz_m']))
    x, z = shaft['shaft_xz_m']
    x0, z0, x1, z1 = shaft['shared_wall_overlap_bounds_xz_m']
    assert x0 <= x <= x1 and z0 <= z <= z1

# Each endpoint contributes one independently cabled route. Three co-located
# panel ports remain three costs; the source does not gain an implicit switch.
def options(e):
    up = p['attic_cable_y_m']-p['switch_y_m']
    if e['floor'] != 'garage':
        return [(tuple(e['anchor']), up+p['attic_cable_y_m']-e['y']+math.dist(e['anchor'], [e['x'], e['z']]))]
    choices = []
    for shaft in risers.values():
        fixed = (up + math.dist(shaft['attic_anchor_xz_m'], shaft['shaft_xz_m'])
                 + p['attic_cable_y_m']-gy
                 + math.dist(shaft['shaft_xz_m'], shaft['garage_ceiling_entry_xz_m'])
                 + perimeter_distance(shaft['garage_ceiling_entry_xz_m'], e['garage_lane_entry_xz'])
                 + math.dist(e['garage_lane_entry_xz'], [e['x'],e['z']]) + gy-e['y'])
        choices.append((tuple(shaft['attic_anchor_xz_m']), fixed))
    return choices

endpoint_options = [options(e) for e in ends.values()]
def expected_total(q):
    return sum(min(direct_or_boundary(tuple(q), terminal)+fixed for terminal, fixed in choices)
               for choices in endpoint_options)

components = ['attic_m','attic_tail_m','external_tail_m','up_m','down_m','shaft_m','garage_m']
for row in r['cables'] + r['garage_riser_alternatives']:
    e = ends[row['endpoint']]; c = candidates[row['candidate']]
    assert row['floor'] == e['floor']
    assert all(math.isfinite(v) for xyz in row['route_xyz'] for v in xyz)
    assert all(clear(tuple(u), tuple(v)) for u, v in zip(row['path_xz'], row['path_xz'][1:]))
    assert row['route_xyz'][0] == [c['x'], c['y'], c['z']]
    assert row['route_xyz'][-1] == [e['x'], e['y'], e['z']]
    close(length(row['route_xyz']), row['geometric_m'])
    close(sum(row[key] for key in components), row['geometric_m'])
    close(row['attic_m'], length(row['path_xz']))
    close(row['up_m'], p['attic_cable_y_m']-c['y'])
    close(row['slack_m'], p['copper_slack_switch_m']+p['copper_slack_endpoint_m'])
    close(row['design_m'], row['geometric_m']*(1+p['route_allowance_fraction'])+row['slack_m'])
    assert row['cut_m'] == math.ceil(row['design_m'])
    if e['floor'] == 'garage':
        shaft = risers[row['riser_id']]; sx, sz = shaft['shaft_xz_m']
        assert row['path_xz'][-1] == shaft['attic_anchor_xz_m']
        assert row['garage_path_xz'][0] == shaft['garage_ceiling_entry_xz_m']
        assert row['garage_path_xz'][-1] == e['garage_lane_entry_xz']
        assert all(garage_poly.covers(LineString([u,v])) and ring.buffer(1e-7).covers(LineString([u,v]))
                   for u,v in zip(row['garage_path_xz'],row['garage_path_xz'][1:]))
        assert garage_poly.covers(LineString([e['garage_lane_entry_xz'],[e['x'],e['z']]]))
        close(row['garage_perimeter_m'], perimeter_distance(shaft['garage_ceiling_entry_xz_m'], e['garage_lane_entry_xz']))
        close(length(row['garage_path_xz']), row['garage_perimeter_m'])
        close(row['garage_wall_tail_m'], math.dist(shaft['shaft_xz_m'], shaft['garage_ceiling_entry_xz_m']))
        close(row['garage_endpoint_tail_m'], math.dist(e['garage_lane_entry_xz'], [e['x'],e['z']]))
        close(row['garage_m'], row['garage_perimeter_m']+row['garage_wall_tail_m']+row['garage_endpoint_tail_m'])
        close(row['attic_tail_m'], math.dist(shaft['attic_anchor_xz_m'],shaft['shaft_xz_m']))
        close(row['shaft_m'], p['attic_cable_y_m']-gy)
        close(row['down_m'], gy-e['y'])
        close(row['external_tail_m'], 0.)
        vertical = ([sx,p['attic_cable_y_m'],sz], [sx,gy,sz])
        assert vertical in list(zip(row['route_xyz'],row['route_xyz'][1:])), 'Missing wall shaft; no direct descent through room permitted'
        anchor = tuple(shaft['attic_anchor_xz_m'])
    else:
        assert row['riser_id'] is None and row['garage_path_xz'] == []
        assert all(row[key] == 0 for key in ['garage_m','garage_perimeter_m','garage_wall_tail_m','garage_endpoint_tail_m','shaft_m','attic_tail_m'])
        close(row['down_m'], p['attic_cable_y_m']-e['y'])
        close(row['external_tail_m'], math.dist(e['anchor'], [e['x'],e['z']]))
        assert row['path_xz'][-1] == e['anchor']
        anchor = tuple(e['anchor'])
    close(row['attic_m'], direct_or_boundary((c['x'],c['z']), anchor))

for c in candidates.values():
    for e in garage_ends:
        alternatives = [x for x in r['garage_riser_alternatives'] if x['candidate'] == c['id'] and x['endpoint'] == e['id']]
        assert len(alternatives) == 4 and {x['riser_id'] for x in alternatives} == set(risers)
        selected = [x for x in alternatives if x['selected']]
        assert len(selected) == 1
        row = next(x for x in r['cables'] if x['candidate'] == c['id'] and x['endpoint'] == e['id'])
        assert selected[0]['riser_id'] == row['riser_id']
        close(min(x['geometric_m'] for x in alternatives), row['geometric_m'])

for s in r['summary']:
    rows = [x for x in r['cables'] if x['candidate'] == s['id']]
    assert len(rows) == len({x['endpoint'] for x in rows}) == 18
    for field in ['geometric_m','design_m','cut_m']:
        close(sum(x[field] for x in rows), s['copper_'+field])
        for floor in ['upper','garage']:
            close(sum(x[field] for x in rows if x['floor'] == floor), s[floor+'_'+field])
    for floor, count in 'REQUIRES_PRIVATE_BASE_FLOOR_COUNTS':
        assert s[floor+'_runs'] == count
    close(s['copper_geometric_m'], expected_total([s['x'],s['z']]))
    close(s['extra_copper_vs_best_grid_m'], s['copper_geometric_m']-r['grid_min']['copper_geometric_m'])
    f = s['fiber']
    close(length(f['route_xyz']), f['geometric_m'])
    close(sum(f[k] for k in ['attic_m','house_up_m','house_descent_m','outside_offset_m','duct_m','shed_tail_m','shed_rise_m']), f['geometric_m'])

for x, z, total in r['grid']:
    assert poly.contains(Point(x,z))
    close(total, expected_total([x,z]))
best = min(r['grid'], key=lambda row:row[2])
assert r['grid_min']['endpoint_count'] == 18
assert best[:2] == [r['grid_min']['x'],r['grid_min']['z']]
close(best[2], r['grid_min']['copper_geometric_m'])
for e in ends.values():
    if e['kind'] == 'ap':
        assert Polygon(next(room['polygon'] for room in a['rooms'] if room['id'] == e['room'])).contains(Point(e['x'],e['z']))
for filename, count in [('cable-schedule.csv',54),('garage-riser-alternatives.csv',48)]:
    with (R/'exports'/filename).open() as f:
        assert len(list(csv.DictReader(f))) == count
for suffix in ['svg','png']:
    files = list((R/'figures').glob('*.'+suffix))
    assert len(files) == 12, (suffix,len(files))
    for path in files:
        if suffix == 'svg':
            ET.parse(path)
        else:
            with Image.open(path) as im:
                im.verify()
h = (R/'atlas.html').read_text()
assert h.count('<details>') == 12
assert not re.search(r'<(?:script|img)[^>]+src=[\"\']https?',h)
assert 'fetch(' not in h
for href in re.findall(r'\]\(([^)]+)\)',(R/'README.md').read_text()):
    if not href.startswith('http'):
        assert (R/href).exists(), href
receipt = json.loads((R/'infrastructure/provisioning-receipt.json').read_text())
assert receipt['repository']['private'] is True
verification = {
    'date_local':'2026-10-14','design_version':4,'routes':54,'garage_routes':'REQUIRES_PRIVATE_BASE_GARAGE_ROUTES',
    'garage_riser_alternatives':48,'independent_route_cost_checks':'Every candidate/endpoint route independently checked against boundary-graph shortest paths and lower-floor perimeter costs',
    'grid_points_checked':len(r['grid']),'fiber_routes':3,'figures':12,'figure_formats':['SVG','PNG'],
    'accounting':'passed','route_containment':'attic paths and garage ceiling perimeter paths passed within assumed geometry; wall transitions checked separately',
    'garage_routing':'Configured lower-floor routing and garage perimeter independently checked; no implicit downstream switch',
    'portable_html':'passed, embedded SVG/data, no external requests',
    'prior_upper_only_review':'Prior upper-only review retained as historical comparison; current routes independently checked',
    'limitations':'No physical survey, empty wall cavity, construction clearance, equipment port compatibility or RF coverage test performed'}
(R/'exports/verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
