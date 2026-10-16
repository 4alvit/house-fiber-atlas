"""Cross-file consistency checks for the engineering deliverable, not live tests."""
import csv
import hashlib
import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path

from legacy_atlas_verification import run


def verify(inputs):
    R=inputs.root
    def read(p):return json.loads((R/p).read_text())
    d=read('data/final-decision.json');q=d['selected']
    p=read('data/deep-power-analysis.json');g=read('data/deep-route-analysis.json');n=read('data/deep-network-review.json')
    for name,digest in d['source_sha256'].items():assert hashlib.sha256(inputs.source_bytes(name)).hexdigest()==digest,name
    f=read('data/feeder-options.json')
    for report in [g,n,p,f]:
        for name,digest in report['source_sha256'].items():
            assert hashlib.sha256(inputs.source_bytes(name)).hexdigest()==digest,name
    assert d['topology']['house_root']==inputs.expected['deep.entry_switch'] and d['topology']['shed_house_optical_cables']==inputs.expected['deep.optical_cable_count']
    assert q['entry_switch_id']==q['shed_uplink']['entry_switch_id']==inputs.expected['deep.entry_switch']
    assert q['total_fiber_cut_m']==inputs.expected['deep.total_fiber_cut_m'] and q['shed_fiber_cut_m']==inputs.expected['deep.shed_fiber_cut_m'] and q['inter_switch_fiber_cut_m']==inputs.expected['deep.inter_switch_fiber_cut_m']
    assert len(q['cables'])==inputs.expected['deep.endpoint_count'] and len({c['endpoint'] for c in q['cables']})==inputs.expected['deep.endpoint_count']
    assert sum(c['cut_m'] for c in q['cables'])==inputs.expected['deep.copper_cut_m']
    assert [s['rj45_used'] for s in q['switches']]==inputs.expected['deep.rj45_counts']
    assert [s['sfp_plus_used'] for s in q['switches']]==inputs.expected['deep.sfp_counts']
    assert [f['one_way_design_m'] for f in q['dc_feeders']]==inputs.expected['deep.feeder_lengths_m']
    assert all(x['conductor_awg']==inputs.expected['deep.conductor_awg'] and x['conductors_per_polarity']==1 for x in q['dc_feeders'])
    assert d['power_decision']['selected_conductor_awg']==inputs.expected['deep.conductor_awg']
    assert d['power_decision']['live_parallel_awg10_approved'] is False
    assert f['selected_option']==inputs.expected['deep.selected_option']
    for c in q['cables']:
        length=sum(math.dist(a,b) for a,b in zip(c['route_xyz'],c['route_xyz'][1:]))
        assert abs(length-c['geometric_m'])<1e-6,c['endpoint']
        assert c['cut_m']==math.ceil(c['geometric_m']*1.15+2)
    ports=list(csv.DictReader((R/'exports/final-port-schedule.csv').open()))
    assert len(ports)==inputs.expected['deep.port_rows']
    actual={r['endpoint']:r['switch'] for r in ports if r['port'].isdigit() and r['endpoint']!='SPARE'}
    assert actual==q['endpoint_assignment']
    assert sum(r['endpoint']=='SPARE' and r['port'].isdigit() for r in ports)==inputs.expected['deep.spare_ports']
    dx=(R/'exports/final-routes-3d.dxf').read_text();assert dx.count('\nPOLYLINE\n')==inputs.expected['deep.route_count'] and '$INSUNITS\n70\n6' in dx
    allids=set(actual)
    for x in n['failure_domains']:
        sets=[set(x[k]) for k in ['shed_reachable_ids','attachment_unavailable_ids','powered_switch_group_isolated_from_shed_ids']]
        assert set.union(*sets)==allids
        assert sum(len(v) for v in sets)==inputs.expected['deep.endpoint_count']
    x=next(x for x in n['failure_domains'] if x['root']==inputs.expected['deep.entry_switch'] and x['failure']==inputs.expected['deep.failure_selector'])
    assert (x['shed_reachable_count'],x['shed_reachable_garage_count'],x['shed_reachable_camera_count'])==inputs.expected['deep.failure_reference_counts']
    assert g['dense_wall_search']['continuous_model_bounds']['cut_lower_bound_m']==inputs.expected['deep.refined_cut_m']
    assert d['refined_comparison']['cut_m']==inputs.expected['deep.refined_cut_m'] and d['refined_comparison']['materials']['shed_fiber_cut_m']==inputs.expected['deep.refined_shed_fiber_m']
    assert d['closet_comparison']['entry_switch_id']==inputs.expected['deep.entry_switch'] and d['closet_comparison']['total_fiber_cut_m']==inputs.expected['deep.closet_fiber_m']
    for sw,expected in inputs.expected['deep.voltage_reference_rows']:
        row=next(x for x in p['scenarios'] if x['switch_id']==sw and x['source_voltage_v']==inputs.expected['deep.voltage_source_v'] and x['pse_drop_scenario_v']==inputs.expected['deep.voltage_pse_drop_v'] and x['conductor_temperature_c']==inputs.expected['deep.voltage_temperature_c'] and x['camera_pse_scenario_w']==inputs.expected['deep.voltage_camera_w'])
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
    assert len(f['scenarios'])==inputs.expected['deep.feeder_scenario_count']
    assert len({tuple(x[k] for k in ['option_id','switch_id','source_voltage_v','camera_pse_scenario_w','pse_drop_scenario_v','conductor_temperature_c']) for x in f['scenarios']})==inputs.expected['deep.feeder_scenario_count']
    for option,drop,expected in inputs.expected['deep.feeder_reference_rows']:
        row=next(x for x in f['reference'] if x['option_id']==option and x['switch_id']==inputs.expected['deep.entry_switch'] and x['pse_drop_scenario_v']==drop)
        assert abs(row['pse_voltage_v']-expected)<1e-8
    # The same AWG10 reference was independently calculated in the earlier audit.
    for old in p['conductor_comparison']:
        if old['each_corridor_pse_scenario_w']==inputs.expected['deep.comparison_corridor_w'] and old['contact_loop_ohm']==inputs.expected['deep.comparison_contact_ohm']:
            row=next(x for x in f['scenarios'] if x['option_id']=='awg'+str(old['gauge_awg_scenario']) and all(x[k]==old[k] for k in ['switch_id','source_voltage_v','camera_pse_scenario_w','pse_drop_scenario_v','conductor_temperature_c']))
            assert abs(row['pse_voltage_v']-old['pse_voltage_v'])<1e-10
    html=(R/'atlas.html').read_text()
    embedded=json.JSONDecoder().raw_decode(html.split('const DATA=',1)[1])[0]
    assert embedded['decision']==d and len(embedded['power'])==inputs.expected['deep.feeder_scenario_count'] and len(embedded['failures'])==inputs.expected['deep.failure_scenario_count']
    radio=read('source/mist-radio-snapshot.json')
    assert embedded['radio_snapshot']==radio
    assert len(radio['access_points'])==inputs.expected['deep.radio_count']
    radio_check=read('exports/mist-radio-verification.json')
    assert radio_check['source_sha256']==hashlib.sha256((R/'source/mist-radio-snapshot.json').read_bytes()).hexdigest()
    assert len(list(csv.DictReader((R/'exports/mist-radio-schedule.csv').open())))==inputs.expected['deep.radio_rows']
    assert all((R/f'radio-figures/22-mist-radio-snapshot.{ext}').exists() for ext in ['svg','png'])
    placement=read('data/mist-placement-analysis.json')
    for key,value in embedded['radio_placement'].items():assert value==placement[key],key
    for name,digest in placement['source_sha256'].items():
        assert hashlib.sha256(inputs.source_bytes(name)).hexdigest()==digest,name
    assert embedded['radio_placement']['selected']['assignment']==inputs.expected['deep.proposed_radio_mapping']
    assert placement['search']['assignments']==inputs.expected['deep.placement_count'] and len(placement['candidates'])==inputs.expected['deep.placement_count']
    assert len({tuple(sorted(x['assignment'].items())) for x in placement['candidates']})==inputs.expected['deep.placement_count']
    assert all(placement['checks'].values())
    assert len(list(csv.DictReader((R/'exports/mist-placement-candidates.csv').open())))==inputs.expected['deep.placement_count']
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
        assert q['endpoint_assignment'][row['endpoint']] in inputs.expected['deep.allowed_switch_ids']
    assert all((R/f'radio-figures/23-mist-placement-analysis.{ext}').exists() for ext in ['svg','png'])
    proposal_rows=re.search(r'<tbody id="mistPlacementRows">(.*?)</tbody>',html,re.S).group(1)
    assert proposal_rows.count('<tr>')==inputs.expected['deep.radio_count']
    assert 'Proposed room assignment' in html and 'not an observed mapping' in html
    assert '__PLACEMENT_' not in html

    assert embedded['schedule'][0]['cut']==q['cables'][0]['cut_m']
    assert 'fetch(' not in html and '<script src=' not in html
    canvas=(R/'house-fiber-atlas.canvas.tsx').read_text()
    assert json.JSONDecoder().raw_decode(canvas.split('const DATA=',1)[1])[0]==embedded
    assert canvas==inputs.companion_text()
    class Links(HTMLParser):
        def handle_starttag(self,tag,attrs):
            if tag=='a':
                href=dict(attrs).get('href','')
                if href and not href.startswith(('http','#','data:')):
                    assert (R/href.split('#')[0]).exists(),href
    Links().feed(html)
    for path in (R/'review-figures').glob('*.svg'):
        assert '<svg' in path.read_text()
    assert len(list((R/'review-figures').glob('*.svg')))==inputs.expected['deep.review_figure_pairs']
    assert len(list((R/'review-figures').glob('*.png')))==inputs.expected['deep.review_figure_pairs']
    counts={key:len(p[key]) for key in ['scenarios','sensitivity','conductor_comparison','geometry_comparison','corridor_scenarios','conversion_comparison']}
    dc=sum(v for k,v in counts.items() if k!='conversion_comparison')
    assert dc==inputs.expected['deep.dc_count'] and counts['conversion_comparison']==inputs.expected['deep.conversion_count']
    report={'schema':'house-fiber-atlas.deep-verification.v1','status':'passed','engineering_design_not_commissioned':True,
        'routes':inputs.expected['deep.route_count'],'ethernet_lines':inputs.expected['deep.endpoint_count'],'port_rows':inputs.expected['deep.port_rows'],'dc_scenario_count':dc,'conversion_scenario_count':inputs.expected['deep.conversion_count'],
        'failure_scenario_count':inputs.expected['deep.failure_scenario_count'],'power_counts':counts,'new_figure_pairs':inputs.expected['deep.review_figure_pairs'],'current_feeder_scenario_count':inputs.expected['deep.feeder_scenario_count'],'mist_placement_assignments':inputs.expected['deep.placement_count'],'mist_proposed_room_count':inputs.expected['deep.radio_count'],'selected_conductor':inputs.expected['deep.conductor_description'],
        'checks':['input hashes','nested and flattened topology agree','cable XYZ lengths and cut formulas','port assignment and SFP roles',
                  'failure partitions and garage priority','electrical reference and power conservation',inputs.expected['deep.check_conductor_narrative'],inputs.expected['deep.check_scenarios_narrative'],'new gauge results agree with earlier independent comparison','embedded HTML/Canvas data agree',inputs.expected['deep.check_mapping_narrative'],inputs.expected['deep.check_placement_narrative'],'local HTML links exist'],
        'sha256':{name:hashlib.sha256((R/name).read_bytes()).hexdigest() for name in ['data/final-decision.json','atlas.html','house-fiber-atlas.canvas.tsx']}}
    (R/'exports/deep-verification.json').write_text(json.dumps(report,indent=2)+'\n')



if __name__ == '__main__':
    run('deep', verify)
