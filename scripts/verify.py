"""Check the generated deliverable and dimensional accounting before delivery."""
raise SystemExit('Historical private layout validation expectations are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import json,math,re,xml.etree.ElementTree as ET,hashlib
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon
from PIL import Image
R=Path(__file__).resolve().parents[1]
a=json.loads((R/'source/architecture.json').read_text());d=json.loads((R/'data/design.json').read_text());r=json.loads((R/'data/results.json').read_text())
assert len(d['endpoints'])==14 and len({e['id'] for e in d['endpoints']})==14
assert len(d['candidates'])==3 and len(r['cables'])==42
assert d['user_confirmed']['porch']=='REQUIRES_PRIVATE_BASE_PORCH_DESCRIPTION'
assert d['user_confirmed']['att_input']=='REQUIRES_PRIVATE_BASE_PROVIDER_INPUT_DESCRIPTION'
assert len(d['fiber']['strands'])==2 and d['fiber']['spare_strands']==0
assert d['fiber']['att_feeder_length_m'] is None
assert d['fiber']['strands'][0]['active_ethernet_optics'] is False
assert d['fiber']['strands'][1]['service']=='10G Ethernet LAN'
assert d['shed']['router']['physical_port_limit_gbps']==1
assert {e['room'] for e in d['endpoints'] if e['kind']=='ap'}=='REQUIRES_PRIVATE_BASE_AP_ROOM_IDS'
assert d['fiber']['house_drop_xz']==d['fiber']['waypoints_xz'][0], 'Fiber exterior drop has two conflicting coordinates'
assert all(c['y']==d['parameters']['switch_y_m'] for c in d['candidates']), 'Grid baseline uses one fixed mounting height; update grid comparison for unequal heights'
poly=Polygon(a['attic_footprint']).buffer(1e-7)
for row in r['cables']:
 assert all(math.isfinite(v) for xyz in row['route_xyz'] for v in xyz)
 assert all(poly.covers(LineString([u,v])) for u,v in zip(row['path_xz'],row['path_xz'][1:]))
 total=sum(math.dist(u,v) for u,v in zip(row['route_xyz'],row['route_xyz'][1:]))
 assert math.isclose(total,row['geometric_m'],abs_tol=1e-8)
 assert math.isclose(row['design_m'],total*(1+d['parameters']['route_allowance_fraction'])+row['slack_m'],abs_tol=1e-8)
 assert row['cut_m']==math.ceil(row['design_m'])
for s in r['summary']:
 rows=[x for x in r['cables'] if x['candidate']==s['id']]
 assert sum(x['cut_m'] for x in rows)==s['copper_cut_m']
 f=s['fiber'];assert math.isclose(sum(math.dist(u,v) for u,v in zip(f['route_xyz'],f['route_xyz'][1:])),f['geometric_m'],abs_tol=1e-8)
 assert math.isclose(sum(f[k] for k in ['attic_m','house_up_m','house_descent_m','outside_offset_m','duct_m','shed_tail_m','shed_rise_m']),f['geometric_m'],abs_tol=1e-8)
for x in d['endpoints']:
 if x['kind']=='ap':assert Polygon(next(room['polygon'] for room in a['rooms'] if room['id']==x['room'])).contains(Point(x['x'],x['z']))
for suffix in ['svg','png']:
 files=list((R/'figures').glob('*.'+suffix));assert len(files)==9,(suffix,len(files))
 for p in files:
  if suffix=='svg':ET.parse(p)
  else:
   with Image.open(p) as im:im.verify()
h=(R/'atlas.html').read_text();assert h.count('<details>')==9
assert not re.search(r'<(?:script|img)[^>]+src=[\"\']https?',h)
assert 'fetch(' not in h
for href in re.findall(r'\]\(([^)]+)\)',(R/'README.md').read_text()):
 if not href.startswith('http'):assert (R/href).exists(),href
receipt=json.loads((R/'infrastructure/provisioning-receipt.json').read_text());assert receipt['repository']['private'] is True
verification={'date_local':'2026-10-14','routes':42,'fiber_routes':3,'figures':9,'figure_formats':['SVG','PNG'],'accounting':'passed','route_containment':'passed within assumed footprint','portable_html':'passed, embedded SVG/data, no external requests','independent_shortest_path_review':'research/independent-calculation-check.json','limitations':'No physical survey, construction clearance or RF coverage test performed'}
(R/'exports/verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps(verification,indent=2))
