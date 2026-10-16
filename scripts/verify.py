"""Check geometry, independent route costs and generated deliverables before delivery."""
import csv, json, math, re, xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
from shapely.geometry import Point, LineString, Polygon
from PIL import Image

from legacy_atlas_verification import run


def verify(inputs):
    R = inputs.root
    a = json.loads((R/'source/architecture.json').read_text())
    d = json.loads((R/'data/design.json').read_text())
    r = json.loads((R/'data/results.json').read_text())
    p = d['parameters']; g = d['garage']; gy = g['elevations']['garage_ceiling_service_y_upper_m']
    roof = g['roof_route']
    historical = json.loads((R/g['wall_riser_comparison_reference']).read_text())
    ends = {e['id']: e for e in d['endpoints']}
    candidates = {c['id']: c for c in d['candidates']}
    risers = {s['id']: s for s in g['risers']}
    garage_ends = [e for e in ends.values() if e['floor'] == 'garage']
    assert d['version'] == r['design_version'] == inputs.expected['base.design_version']
    assert len(d['endpoints']) == len(ends) == inputs.expected['base.endpoint_count']
    assert len(candidates) == inputs.expected['base.candidate_count'] and len(r['cables']) == inputs.expected['base.cable_count']
    assert len(garage_ends) == inputs.expected['base.garage_endpoint_count'] and len(risers) == inputs.expected['base.riser_count']
    assert len(r['garage_riser_alternatives']) == inputs.expected['base.historical_alternative_count']
    added_camera_ids={x['id'] for x in d['additional_camera_placements']['cameras']}
    assert added_camera_ids == inputs.expected['base.added_camera_ids']
    assert sum(e['kind']=='camera' for e in ends.values()) == inputs.expected['base.camera_count']
    for camera in d['additional_camera_placements']['cameras']:
        e=ends[camera['id']]
        assert e['floor']=='upper' and e['kind']=='camera' and e['power']=='PoE'
        assert [e['x'],e['y'],e['z']] == camera['proposed_xyz_m']
        assert e['ambiguities'] and camera['height_basis']
        assert camera['opening_provenance'] or camera['asset_provenance']
    assert g['active_route_mode'] == 'outdoor_roof'
    assert all(x['comparison_only'] and not x['selected'] for x in r['garage_riser_alternatives'])
    assert g['route_contract']['garage_switch'] is False
    assert d['user_confirmed']['garage_independent_copper_runs'] == inputs.expected['base.garage_independent_runs']
    assert len({tuple(ends[key][axis] for axis in ['x','y','z']) for key in inputs.expected['base.colocated_ids']}) == 1
    assert d['user_confirmed']['porch'] == inputs.expected['base.porch_description']
    assert d['user_confirmed']['att_input'] == inputs.expected['base.provider_input_description']
    assert len(d['fiber']['strands']) == 2 and d['fiber']['spare_strands'] == 0
    assert d['fiber']['att_feeder_length_m'] is None
    assert d['fiber']['strands'][0]['active_ethernet_optics'] is False
    assert d['fiber']['strands'][1]['service'] == '10G Ethernet LAN'
    assert d['fiber']['ten_gigabit_optics_verified'] is False
    assert d['shed']['router']['physical_port_limit_gbps'] == 1
    assert {e['room'] for e in ends.values() if e['kind'] == 'ap'} == inputs.expected['base.ap_room_ids']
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
    assert poly.contains(Point(roof['roof_entry_xz']))
    assert roof['attic_entry_xyz'] == [roof['roof_entry_xz'][0],p['attic_cable_y_m'],roof['roof_entry_xz'][1]]
    assert roof['roof_entry_xyz'][::2] == roof['roof_entry_xz']
    assert roof['garage_exit_xyz'][1] == gy
    assert roof['outdoor_route_xyz'] == [roof['roof_entry_xyz'],roof['roof_turn_xyz'],roof['eave_xyz'],roof['garage_exit_xyz']]
    assert 'Separate' in roof['penetration'] and 'never' in roof['penetration']
    assert len(historical['garage_riser_alternatives']) == inputs.expected['base.historical_alternative_count']
    for row in r['garage_riser_alternatives']:
        original = next(x for x in historical['garage_riser_alternatives'] if (x['candidate'],x['endpoint'],x['riser_id']) == (row['candidate'],row['endpoint'],row['riser_id']))
        assert all(row[key] == value for key,value in original.items() if key != 'selected')
        assert row['selected_in_wall_comparison'] == original['selected']

    # Each endpoint contributes one independently cabled route. Three co-located
    # panel ports remain three costs; the source does not gain an implicit switch.
    def options(e):
        up = p['attic_cable_y_m']-p['switch_y_m']
        if e['floor'] != 'garage':
            return [(tuple(e['anchor']), up+p['attic_cable_y_m']-e['y']+math.dist(e['anchor'], [e['x'], e['z']]))]
        # Current routing has one nominated roof entry, not a choice among old shafts.
        fixed = (up + math.dist(roof['attic_entry_xyz'],roof['roof_entry_xyz'])
                 + length(roof['outdoor_route_xyz'])
                 + math.dist(roof['garage_exit_xyz'],[roof['garage_exit_lane_xz'][0],gy,roof['garage_exit_lane_xz'][1]])
                 + perimeter_distance(roof['garage_exit_lane_xz'],e['garage_lane_entry_xz'])
                 + math.dist(e['garage_lane_entry_xz'],[e['x'],e['z']]) + gy-e['y'])
        return [(tuple(roof['roof_entry_xz']),fixed)]

    endpoint_options = [options(e) for e in ends.values()]
    def expected_total(q):
        return sum(min(direct_or_boundary(tuple(q), terminal)+fixed for terminal, fixed in choices)
                   for choices in endpoint_options)

    components = ['attic_m','attic_tail_m','external_tail_m','up_m','down_m','shaft_m','garage_m','roof_entry_m','roof_m','exterior_m']
    for row in r['cables'] + r['garage_riser_alternatives']:
        e = ends[row['endpoint']]; c = candidates[row['candidate']]
        assert row['floor'] == e['floor']
        assert all(math.isfinite(v) for xyz in row['route_xyz'] for v in xyz)
        assert all(clear(tuple(u), tuple(v)) for u, v in zip(row['path_xz'], row['path_xz'][1:]))
        assert row['route_xyz'][0] == [c['x'], c['y'], c['z']]
        assert row['route_xyz'][-1] == [e['x'], e['y'], e['z']]
        close(length(row['route_xyz']), row['geometric_m'])
        close(sum(row.get(key,0) for key in components), row['geometric_m'])
        close(row['attic_m'], length(row['path_xz']))
        close(row['up_m'], p['attic_cable_y_m']-c['y'])
        close(row['slack_m'], p['copper_slack_switch_m']+p['copper_slack_endpoint_m'])
        close(row['design_m'], row['geometric_m']*(1+p['route_allowance_fraction'])+row['slack_m'])
        assert row['cut_m'] == math.ceil(row['design_m'])
        if e['floor'] == 'garage' and not row.get('comparison_only',False):
            assert row['route_mode'] == 'outdoor_roof' and row['riser_id'] is None
            assert row['roof_entry_id'] == roof['id']
            assert row['roof_entry_xz'] == roof['roof_entry_xz'] == row['path_xz'][-1]
            assert row['outdoor_route_xyz'] == roof['outdoor_route_xyz']
            assert row['garage_path_xz'][0] == roof['garage_exit_lane_xz']
            assert row['garage_path_xz'][-1] == e['garage_lane_entry_xz']
            assert all(garage_poly.covers(LineString([u,v])) and ring.buffer(1e-7).covers(LineString([u,v]))
                       for u,v in zip(row['garage_path_xz'],row['garage_path_xz'][1:]) if math.dist(u,v)>1e-9)
            assert garage_poly.covers(LineString([e['garage_lane_entry_xz'],[e['x'],e['z']]]))
            close(row['garage_perimeter_m'],perimeter_distance(roof['garage_exit_lane_xz'],e['garage_lane_entry_xz']))
            close(length(row['garage_path_xz']),row['garage_perimeter_m'])
            close(row['garage_wall_tail_m'],math.dist(roof['garage_exit_xyz'],[roof['garage_exit_lane_xz'][0],gy,roof['garage_exit_lane_xz'][1]]))
            close(row['garage_endpoint_tail_m'],math.dist(e['garage_lane_entry_xz'],[e['x'],e['z']]))
            close(row['garage_m'],row['garage_perimeter_m']+row['garage_wall_tail_m']+row['garage_endpoint_tail_m'])
            close(row['roof_entry_m'],math.dist(roof['attic_entry_xyz'],roof['roof_entry_xyz']))
            close(row['roof_m'],sum(length(segment) for segment in roof['roof_segments']))
            close(row['exterior_m'],sum(length(segment) for segment in roof['exterior_segments']))
            close(row['outdoor_m'],row['roof_m']+row['exterior_m'])
            close(row['outdoor_m'],length(row['outdoor_route_xyz']))
            assert row['shaft_m'] == row['attic_tail_m'] == row['external_tail_m'] == 0
            close(row['down_m'],gy-e['y'])
            start=row['route_xyz'].index(roof['roof_entry_xyz'])
            assert row['route_xyz'][start-1] == roof['attic_entry_xyz']
            assert row['route_xyz'][start:start+len(roof['outdoor_route_xyz'])] == roof['outdoor_route_xyz']
            assert row['route_xyz'][start+len(roof['outdoor_route_xyz'])] == [roof['garage_exit_lane_xz'][0],gy,roof['garage_exit_lane_xz'][1]]
            anchor=tuple(roof['roof_entry_xz'])
        elif e['floor'] == 'garage':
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
            assert row['route_mode'] == 'upper_attic'
            assert row['outdoor_route_xyz'] == [] and row['roof_entry_id'] is None and row['roof_entry_xz'] is None
            assert all(row[key] == 0 for key in ['roof_entry_m','roof_m','exterior_m','outdoor_m'])
            anchor = tuple(e['anchor'])
        close(row['attic_m'], direct_or_boundary((c['x'],c['z']), anchor))

    for c in candidates.values():
        for e in garage_ends:
            alternatives = [x for x in r['garage_riser_alternatives'] if x['candidate'] == c['id'] and x['endpoint'] == e['id']]
            assert len(alternatives) == inputs.expected['base.riser_count'] and {x['riser_id'] for x in alternatives} == set(risers)
            selected = [x for x in alternatives if x['selected_in_wall_comparison']]
            assert len(selected) == 1
            close(min(x['geometric_m'] for x in alternatives), selected[0]['geometric_m'])

    for s in r['summary']:
        rows = [x for x in r['cables'] if x['candidate'] == s['id']]
        assert len(rows) == len({x['endpoint'] for x in rows}) == inputs.expected['base.endpoint_count']
        for field in ['geometric_m','design_m','cut_m']:
            close(sum(x[field] for x in rows), s['copper_'+field])
            for floor in ['upper','garage']:
                close(sum(x[field] for x in rows if x['floor'] == floor), s[floor+'_'+field])
        for floor, count in inputs.expected['base.floor_counts']:
            assert s[floor+'_runs'] == count
        close(s['copper_geometric_m'], expected_total([s['x'],s['z']]))
        close(s['extra_copper_vs_best_grid_m'], s['copper_geometric_m']-r['grid_min']['copper_geometric_m'])
        f = s['fiber']
        close(length(f['route_xyz']), f['geometric_m'])
        close(sum(f[k] for k in ['attic_m','house_up_m','house_descent_m','outside_offset_m','duct_m','shed_tail_m','shed_rise_m']), f['geometric_m'])
        assert s['garage_route_mode'] == 'outdoor_roof'
        old=next(x for x in historical['summary'] if x['id'] == s['id'])
        assert s['fiber'] == old['fiber'], 'Garage route update must not change fiber/power length proxy'
        close(s['historical_wall_comparison']['copper_geometric_m'],old['copper_geometric_m'])
        common_rows=[x for x in rows if x['endpoint'] not in added_camera_ids]
        assert len(common_rows)==s['historical_wall_comparison']['compared_endpoint_count']==inputs.expected['base.historical_endpoint_count']
        close(s['historical_wall_comparison']['current_common_endpoint_geometric_m'],sum(x['geometric_m'] for x in common_rows))
        close(s['historical_wall_comparison']['current_common_endpoint_cut_m'],sum(x['cut_m'] for x in common_rows))
        close(s['historical_wall_comparison']['additional_geometry_m'],sum(x['geometric_m'] for x in common_rows)-old['copper_geometric_m'])
        assert s['additional_camera_runs']==inputs.expected['base.added_camera_count']
        for field in ['geometric_m','design_m','cut_m']:
            close(s['additional_camera_'+field],sum(x[field] for x in rows if x['endpoint'] in added_camera_ids))

    assert len(r['garage_roof_sensitivity']) == inputs.expected['base.candidate_count']*len(roof['sensitivity_extra_common_outdoor_m'])
    for item in r['garage_roof_sensitivity']:
        extra=item['extra_common_outdoor_m_per_run']
        s=next(x for x in r['summary'] if x['id'] == item['candidate'])
        close(item['added_total_geometry_m'],inputs.expected['base.garage_independent_runs']*extra)
        close(item['copper_geometric_m'],s['copper_geometric_m']+inputs.expected['base.garage_independent_runs']*extra)
        close(item['copper_design_m'],s['copper_design_m']+inputs.expected['base.garage_independent_runs']*extra*(1+p['route_allowance_fraction']))
        close(item['copper_cut_m'],sum(math.ceil((x['geometric_m']+(extra if x['floor']=='garage' else 0))*(1+p['route_allowance_fraction'])+x['slack_m']) for x in r['cables'] if x['candidate']==s['id']))

    for x, z, total in r['grid']:
        assert poly.contains(Point(x,z))
        close(total, expected_total([x,z]))
    best = min(r['grid'], key=lambda row:row[2])
    assert r['grid_min']['endpoint_count'] == inputs.expected['base.endpoint_count']
    assert best[:2] == [r['grid_min']['x'],r['grid_min']['z']]
    close(best[2], r['grid_min']['copper_geometric_m'])
    for e in ends.values():
        if e['kind'] == 'ap':
            assert Polygon(next(room['polygon'] for room in a['rooms'] if room['id'] == e['room'])).contains(Point(e['x'],e['z']))
        if e['id'] in added_camera_ids:
            assert Polygon(next(room['polygon'] for room in a['rooms'] if room['id'] == e['room'])).contains(Point(e['x'],e['z']))
    for filename, count in [('cable-schedule.csv',inputs.expected['base.cable_count']),('additional-camera-placements.csv',inputs.expected['base.added_camera_count']),('historical-garage-wall-riser-alternatives-v4.csv',inputs.expected['base.historical_alternative_count']),('garage-roof-sensitivity.csv',len(r['garage_roof_sensitivity']))]:
        with (R/'exports'/filename).open() as f:
            assert len(list(csv.DictReader(f))) == count
    for suffix in ['svg','png']:
        files = list((R/'figures').glob('*.'+suffix))
        assert len(files) == inputs.expected['base.figure_count'], (suffix,len(files))
        for path in files:
            if suffix == 'svg':
                ET.fromstring(path.read_bytes())
            else:
                with inputs.image(path) as im:
                    im.verify()
    h = (R/'single-switch-comparison.html').read_text()
    assert h.count('<details>') == inputs.expected['base.figure_count']
    assert not re.search(r'<(?:script|img)[^>]+src=[\"\']https?',h)
    assert 'fetch(' not in h
    for href in re.findall(r'\]\(([^)]+)\)',(R/'README.md').read_text()):
        if not href.startswith('http'):
            assert (R/href).exists(), href
    receipt = json.loads((R/'infrastructure/provisioning-receipt.json').read_text())
    assert receipt['repository']['private'] is True
    verification = {
        'date_local':inputs.expected['base.report_date'],'design_version':inputs.expected['base.design_version'],'routes':inputs.expected['base.cable_count'],'garage_routes':inputs.expected['base.garage_route_count'],'camera_endpoints':inputs.expected['base.camera_count'],
        'historical_garage_riser_alternatives':inputs.expected['base.historical_alternative_count'],'independent_route_cost_checks':inputs.expected['base.report_independent_route_cost_checks'],
        'grid_points_checked':len(r['grid']),'fiber_routes':inputs.expected['base.candidate_count'],'figures':inputs.expected['base.figure_count'],'figure_formats':['SVG','PNG'],
        'accounting':'passed','route_containment':'attic paths and garage ceiling perimeter paths passed within assumed geometry; wall transitions checked separately',
        'garage_routing':inputs.expected['base.report_garage_routing'],
        'garage_roof_sensitivity':inputs.expected['base.report_garage_roof_sensitivity'],
        'portable_html':'passed, embedded SVG/data, no external requests',
        'prior_upper_only_review':inputs.expected['base.report_prior_upper_only_review'],
        'limitations':'No physical survey, empty wall cavity, construction clearance, equipment port compatibility or RF coverage test performed'}
    (R/'exports/verification.json').write_text(json.dumps(verification,indent=2)+'\n')



if __name__ == '__main__':
    run('base', verify)
