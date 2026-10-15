"""Cross-file consistency checks for the engineering deliverable, not live tests."""
raise SystemExit('Historical private engineering validation expectations are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import csv
import hashlib
import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path

R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text())
d=read('data/final-decision.json');q=d['selected']
p=read('data/deep-power-analysis.json');g=read('data/deep-route-analysis.json');n=read('data/deep-network-review.json')
for name,digest in d['source_sha256'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
for report in [g,n,p]:
    for name,digest in report['source_sha256'].items():
        path=R/name
        if not path.exists():path=R/'data'/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
assert d['topology']['house_root']=='REQUIRES_PRIVATE_DEEP_ENTRY_SWITCH' and d['topology']['shed_house_optical_cables']==1
assert q['entry_switch_id']==q['shed_uplink']['entry_switch_id']=='REQUIRES_PRIVATE_DEEP_ENTRY_SWITCH'
assert q['total_fiber_cut_m']=='REQUIRES_PRIVATE_DEEP_TOTAL_FIBER_CUT_M' and q['shed_fiber_cut_m']=='REQUIRES_PRIVATE_DEEP_SHED_FIBER_CUT_M' and q['inter_switch_fiber_cut_m']=='REQUIRES_PRIVATE_DEEP_INTER_SWITCH_FIBER_CUT_M'
assert len(q['cables'])==24 and len({c['endpoint'] for c in q['cables']})==24
assert sum(c['cut_m'] for c in q['cables'])=='REQUIRES_PRIVATE_DEEP_COPPER_CUT_M'
assert [s['rj45_used'] for s in q['switches']]=='REQUIRES_PRIVATE_DEEP_RJ45_COUNTS'
assert [s['sfp_plus_used'] for s in q['switches']]=='REQUIRES_PRIVATE_DEEP_SFP_COUNTS'
assert [f['one_way_design_m'] for f in q['dc_feeders']]=='REQUIRES_PRIVATE_DEEP_FEEDER_LENGTHS_M'
for c in q['cables']:
    length=sum(math.dist(a,b) for a,b in zip(c['route_xyz'],c['route_xyz'][1:]))
    assert abs(length-c['geometric_m'])<1e-6,c['endpoint']
    assert c['cut_m']==math.ceil(c['geometric_m']*1.15+2)
ports=list(csv.DictReader((R/'exports/final-port-schedule.csv').open()))
assert len(ports)==36
actual={r['endpoint']:r['switch'] for r in ports if r['port'].isdigit() and r['endpoint']!='SPARE'}
assert actual==q['endpoint_assignment']
assert sum(r['endpoint']=='SPARE' and r['port'].isdigit() for r in ports)==8
dx=(R/'exports/final-routes-3d.dxf').read_text();assert dx.count('\nPOLYLINE\n')==28 and '$INSUNITS\n70\n6' in dx
allids=set(actual)
for x in n['failure_domains']:
    sets=[set(x[k]) for k in ['shed_reachable_ids','attachment_unavailable_ids','powered_switch_group_isolated_from_shed_ids']]
    assert set.union(*sets)==allids
    assert sum(len(v) for v in sets)==24
x=next(x for x in n['failure_domains'] if x['root']=='REQUIRES_PRIVATE_DEEP_ENTRY_SWITCH' and x['failure']=='REQUIRES_PRIVATE_DEEP_FAILURE_SELECTOR')
assert (x['shed_reachable_count'],x['shed_reachable_garage_count'],x['shed_reachable_camera_count'])=='REQUIRES_PRIVATE_DEEP_FAILURE_REFERENCE_COUNTS'
assert g['dense_wall_search']['continuous_model_bounds']['cut_lower_bound_m']=='REQUIRES_PRIVATE_DEEP_CUT_LOWER_BOUND_M'
assert d['refined_comparison']['cut_m']=='REQUIRES_PRIVATE_DEEP_COPPER_CUT_M' and d['refined_comparison']['materials']['shed_fiber_cut_m']=='REQUIRES_PRIVATE_DEEP_SHED_FIBER_CUT_M'
assert d['closet_comparison']['entry_switch_id']=='REQUIRES_PRIVATE_DEEP_ENTRY_SWITCH' and d['closet_comparison']['total_fiber_cut_m']=='REQUIRES_PRIVATE_DEEP_TOTAL_FIBER_CUT_M'
for sw,expected in 'REQUIRES_PRIVATE_DEEP_VOLTAGE_REFERENCE_ROWS':
    row=next(x for x in p['scenarios'] if x['switch_id']==sw and x['source_voltage_v']=='REQUIRES_PRIVATE_DEEP_SOURCE_VOLTAGE_V' and x['pse_drop_scenario_v']==.5 and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10)
    assert abs(row['pse_voltage_v']-expected)<1e-8
for row in p['scenarios']:
    assert abs(row['battery_power_w']-row['input_power_w']-row['feeder_loss_w'])<1e-8
    assert row['full_budget_status']=='incomplete'
html=(R/'atlas.html').read_text()
embedded=json.JSONDecoder().raw_decode(html.split('const DATA=',1)[1])[0]
assert embedded['decision']==d and len(embedded['power'])==216 and len(embedded['failures'])==16
assert embedded['schedule'][0]['cut']==q['cables'][0]['cut_m']
assert 'fetch(' not in html and '<script src=' not in html
canvas=(R/'house-fiber-atlas.canvas.tsx').read_text()
assert json.JSONDecoder().raw_decode(canvas.split('const DATA=',1)[1])[0]==embedded
assert canvas==Path('/REQUIRES_PRIVATE_ATLAS_OUTPUT/house-fiber-atlas.canvas.tsx').read_text()
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            href=dict(attrs).get('href','')
            if href and not href.startswith(('http','#','data:')):
                assert (R/href.split('#')[0]).exists(),href
Links().feed(html)
for path in (R/'review-figures').glob('*.svg'):
    assert '<svg' in path.read_text()
assert len(list((R/'review-figures').glob('*.svg')))==4
assert len(list((R/'review-figures').glob('*.png')))==4
counts={key:len(p[key]) for key in ['scenarios','sensitivity','conductor_comparison','geometry_comparison','corridor_scenarios','conversion_comparison']}
dc=sum(v for k,v in counts.items() if k!='conversion_comparison')
assert dc==452 and counts['conversion_comparison']==36
report={'schema':'house-fiber-atlas.deep-verification.v1','status':'passed','engineering_design_not_commissioned':True,
    'routes':28,'ethernet_lines':24,'port_rows':36,'dc_scenario_count':dc,'conversion_scenario_count':36,
    'failure_scenario_count':16,'power_counts':counts,'new_figure_pairs':4,
    'checks':['input hashes','nested and flattened topology agree','cable XYZ lengths and cut formulas','port assignment and SFP roles',
              'failure partitions and garage priority','electrical reference and power conservation','embedded HTML/Canvas data agree','local HTML links exist'],
    'sha256':{name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in ['data/final-decision.json','atlas.html','house-fiber-atlas.canvas.tsx']}}
(R/'exports/deep-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
