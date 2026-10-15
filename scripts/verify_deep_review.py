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
f=read('data/feeder-options.json')
for report in [g,n,p,f]:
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
assert all(x['conductor_awg']=='REQUIRES_PRIVATE_DEEP_CONDUCTOR_AWG' and x['conductors_per_polarity']==1 for x in q['dc_feeders'])
assert d['power_decision']['selected_conductor_awg']=='REQUIRES_PRIVATE_DEEP_SELECTED_CONDUCTOR_AWG'
assert d['power_decision']['live_parallel_awg10_approved'] is False
assert f['selected_option']=='REQUIRES_PRIVATE_DEEP_SELECTED_OPTION'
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
for row in f['scenarios']+f['sensitivity']+f['open_parallel_branch']:
    assert row['full_budget_status']=='incomplete'
    assert abs(row['battery_power_w']-row['input_power_w']-row['feeder_loss_w'])<1e-8
    vi=row['input_voltage_v'];vo=row['pse_voltage_v'];current=row['input_current_a']
    assert abs(row['source_voltage_v']-vi-row['loop_ohm']*current)<1e-8
    assert abs(current-row['own_power_scenario_w']/vi-row['known_pse_w']/vo)<1e-8
assert len(f['scenarios'])==864
assert len({tuple(x[k] for k in ['option_id','switch_id','source_voltage_v','camera_pse_scenario_w','pse_drop_scenario_v','conductor_temperature_c']) for x in f['scenarios']})==864
for option,drop,expected in 'REQUIRES_PRIVATE_DEEP_FEEDER_REFERENCE_ROWS':
    row=next(x for x in f['reference'] if x['option_id']==option and x['switch_id']=='REQUIRES_PRIVATE_DEEP_ENTRY_SWITCH' and x['pse_drop_scenario_v']==drop)
    assert abs(row['pse_voltage_v']-expected)<1e-8
# The same AWG10 reference was independently calculated in the earlier audit.
for old in p['conductor_comparison']:
    if old['each_corridor_pse_scenario_w']==0 and old['contact_loop_ohm']==.02:
        row=next(x for x in f['scenarios'] if x['option_id']=='awg'+str(old['gauge_awg_scenario']) and all(x[k]==old[k] for k in ['switch_id','source_voltage_v','camera_pse_scenario_w','pse_drop_scenario_v','conductor_temperature_c']))
        assert abs(row['pse_voltage_v']-old['pse_voltage_v'])<1e-10
html=(R/'atlas.html').read_text()
embedded=json.JSONDecoder().raw_decode(html.split('const DATA=',1)[1])[0]
assert embedded['decision']==d and len(embedded['power'])==864 and len(embedded['failures'])==16
radio=read('source/mist-radio-snapshot.json')
assert embedded['radio_snapshot']==radio
assert len(radio['access_points'])==5
radio_check=read('exports/mist-radio-verification.json')
assert radio_check['source_sha256']==hashlib.sha256((R/'source/mist-radio-snapshot.json').read_bytes()).hexdigest()
assert len(list(csv.DictReader((R/'exports/mist-radio-schedule.csv').open())))==10
assert all((R/f'radio-figures/22-mist-radio-snapshot.{ext}').exists() for ext in ['svg','png'])
placement=read('data/mist-placement-analysis.json')
for key,value in embedded['radio_placement'].items():assert value==placement[key],key
for name,digest in placement['source_sha256'].items():
    assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
assert embedded['radio_placement']['selected']['assignment']=='REQUIRES_PRIVATE_DEEP_PROPOSED_RADIO_MAPPING'
assert placement['search']['assignments']==120 and len(placement['candidates'])==120
assert len({tuple(sorted(x['assignment'].items())) for x in placement['candidates']})==120
assert all(placement['checks'].values())
assert len(list(csv.DictReader((R/'exports/mist-placement-candidates.csv').open())))==120
assert radio_check['proposed_mapping']==placement['selected']['assignment']
assert radio_check['placement_analysis_sha256']==hashlib.sha256((R/'data/mist-placement-analysis.json').read_bytes()).hexdigest()
assert all(ap['design_endpoint_id'] is None for ap in radio['access_points']), 'Observed source must not become a proposed mapping'
endpoints={x['id']:x for x in read('data/design.json')['endpoints']}
radios={x['ap_name']:x for x in radio['access_points']}
for row in placement['selected_room_schedule']:
    ap=radios[row['ap']];end=endpoints[row['endpoint']]
    assert row['xyz_m']==[end[k] for k in ['x','y','z']]
    assert row['channel_24']==ap['radio24']['primary_channel']
    assert row['primary_5']==ap['radio5']['primary_channel'] and row['bonded_5_channels']==ap['radio5']['bonded_20mhz_channels']
    assert q['endpoint_assignment'][row['endpoint']] in 'REQUIRES_PRIVATE_DEEP_ALLOWED_SWITCH_IDS'
assert all((R/f'radio-figures/23-mist-placement-analysis.{ext}').exists() for ext in ['svg','png'])
proposal_rows=re.search(r'<tbody id="mistPlacementRows">(.*?)</tbody>',html,re.S).group(1)
assert proposal_rows.count('<tr>')==5
assert 'Proposed room assignment' in html and 'not an observed mapping' in html
assert '__PLACEMENT_' not in html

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
assert len(list((R/'review-figures').glob('*.svg')))==5
assert len(list((R/'review-figures').glob('*.png')))==5
counts={key:len(p[key]) for key in ['scenarios','sensitivity','conductor_comparison','geometry_comparison','corridor_scenarios','conversion_comparison']}
dc=sum(v for k,v in counts.items() if k!='conversion_comparison')
assert dc==452 and counts['conversion_comparison']==36
report={'schema':'house-fiber-atlas.deep-verification.v1','status':'passed','engineering_design_not_commissioned':True,
    'routes':28,'ethernet_lines':24,'port_rows':36,'dc_scenario_count':dc,'conversion_scenario_count':36,
    'failure_scenario_count':16,'power_counts':counts,'new_figure_pairs':5,'current_feeder_scenario_count':864,'mist_placement_assignments':120,'mist_proposed_room_count':5,'selected_conductor':'REQUIRES_PRIVATE_DEEP_CONDUCTOR_DESCRIPTION',
    'checks':['input hashes','nested and flattened topology agree','cable XYZ lengths and cut formulas','port assignment and SFP roles',
              'failure partitions and garage priority','electrical reference and power conservation','REQUIRES_PRIVATE_DEEP_CHECK_CONDUCTOR_NARRATIVE','864 unique conductor scenarios','new gauge results agree with earlier independent comparison','embedded HTML/Canvas data agree','REQUIRES_PRIVATE_DEEP_CHECK_MAPPING_NARRATIVE','REQUIRES_PRIVATE_DEEP_CHECK_PLACEMENT_NARRATIVE','local HTML links exist'],
    'sha256':{name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in ['data/final-decision.json','atlas.html','house-fiber-atlas.canvas.tsx']}}
(R/'exports/deep-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
