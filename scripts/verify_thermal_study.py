"""Check meaningful cross-artifact invariants; no claim of physical commissioning."""
raise SystemExit('Historical private validation expectations are unavailable in this sanitized source; use the preserved private archive for reproduction.')
from pathlib import Path
import csv
import hashlib
import json
import math
import re

R=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((R/p).read_text())
h=read('data/attic-hydronic-analysis.json');d=h['reference_day']
v=read('data/ventilation-heat-recovery.json');g=read('data/thermal-layout.json')
rooms=read('data/room-ventilation-layout.json')
c=read('data/hydronic-constructability.json');constraints=read('source/thermal-design-constraints.json')
close=lambda a,b:math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-8)
loss=d['active_heat_loss_kwh']+d['hold_heat_loss_kwh']+d['draw_heat_loss_kwh']
assert close(d['collected_heat_kwh'],loss+d['loop_heat_stranded_at_stop_kwh']+d['useful_potable_heat_kwh']+d['buffer_heat_remaining_kwh'])
assert close(d['net_electric_saving_kwh_at_cop3'],d['useful_potable_heat_kwh']/3-d['collector_pump_kwh_at_20w']-d['controller_kwh_at_2w_24h'])
assert h['reference_thermal_cold']['heat_w']>h['reference_thermal_warm']['heat_w']>0
assert all(s['useful_potable_heat_kwh']<=s['collected_heat_kwh']+1e-8 for s in h['storage_scenarios'])
for a in [35,45,55]:
    for hc in [3,6,10]:
        for length in [50,100,200]:
            assert len([s for s in h['storage_scenarios'] if s['air_and_surroundings_c']==a and s['external_h_w_m2k']==hc and s['collector_length_m']==length and s['hx_ua_w_k']==600])==1
for loop in g['loops']:
    p=loop['vertices_xyz_m'];assert p[0]==p[-1]
    assert close(sum(math.dist(a,b) for a,b in zip(p,p[1:])),'REQUIRES_PRIVATE_LOOP_GEOMETRY_M')
    assert loop['planning_cut_m']=='REQUIRES_PRIVATE_PLANNING_CUT_M'
assert close(g['common_pair_geometry_m'],2*g['common_one_way_geometry_m'])
assert g['heater_floor_point_xyz_m']=='REQUIRES_PRIVATE_HEATER_FLOOR_POINT_XYZ_M'
assert g['collector_planning_cut_total_m']=='REQUIRES_PRIVATE_COLLECTOR_PLANNING_CUT_TOTAL_M'
assert g['common_pair_planning_cut_m']=='REQUIRES_PRIVATE_COMMON_PAIR_PLANNING_CUT_M'
assert len(list(csv.DictReader((R/'exports/room-ventilation-routes.csv').open())))=='REQUIRES_PRIVATE_ROOM_ROUTE_COUNT'
for m in v['room_ventilation_scenarios']['flow_modes']:
    assert m['total_supply_m3_h']==4*m['per_room_supply_m3_h']==m['total_extract_m3_h']
for document in [g,rooms]:
    for p,sha in document.get('source_sha256',{}).items():
        local=R/p
        if local.exists():assert hashlib.sha256(local.read_bytes()).hexdigest()==sha,(p,'stale source')

html=(R/'thermal-study.html').read_text()
embedded=json.loads(re.search(r'<script>const DATA=(.*?);const Q=',html,re.S).group(1).replace('<\\/','</'))
assert embedded['hydronic']==h
assert embedded['constructability']==c and embedded['constraints']==constraints
assert c['reference_script_sha256']==hashlib.sha256((R/'scripts/analyze_attic_hydronics.py').read_bytes()).hexdigest()
assert [r['buffer_l'] for r in c['buffer_cases']]==[50,100,200,300]
for r in c['buffer_cases']:
    assert close(r['net_electric_saving_kwh_at_cop3'],r['useful_potable_heat_kwh']/3-r['collector_pump_kwh_at_20w']-r['controller_kwh_at_2w_24h'])
assert c['best_sampled_buffer_for_this_one_draw_l']==max(c['buffer_cases'],key=lambda r:r['useful_potable_heat_kwh'])['buffer_l']
assert constraints['buffer_volume_selected_l'] is None
assert constraints['primary_attic_heat_recovery']=='closed hydronic PEX collector'
assert next(o for o in v['options'] if o['id']=='D')['status'].startswith('primary')
assert next(o for o in v['options'] if o['id']=='B')['status'].startswith('comparison')
assert re.search(r'<tbody id="bufferRows">(.*?)</tbody>',html,re.S).group(1).count('<tr>')==4
assert '__BUFFER_ROWS__' not in html and html.count('<svg')==6
assert embedded['ventilation']==v['room_ventilation_scenarios']
assert embedded['layout']==g and embedded['room_layout']==rooms
assert embedded['heater']['model']=='REQUIRES_PRIVATE_MODEL'
assert embedded['ventilator']['ordered_variant_verbatim']=='REQUIRES_PRIVATE_ORDERED_VARIANT_VERBATIM'
assert '__FIG' not in html and '__DATA__' not in html
assert not re.search(r'[А-Яа-яЁё]',html)
for href in re.findall(r'href="([^"]+)"',html):
    if not href.startswith(('https:','http:','#','mailto:')):assert (R/href.split('#')[0]).exists(),href
managed=Path('/REQUIRES_PRIVATE_ATLAS_OUTPUT/thermal-study.canvas.tsx')
assert managed.read_bytes()==(R/'thermal-study.canvas.tsx').read_bytes()
for bad in ['orderId=', 'rowan_msg_id', 'unsubscribe?token=', 'HOMEASSISTANT_TOKEN', 'private-owner@example.invalid']:
    assert bad not in html and bad not in (R/'thermal-study.canvas.tsx').read_text(),bad
inputs=['data/attic-hydronic-analysis.json','data/thermal-layout.json','data/room-ventilation-layout.json',
        'data/ventilation-heat-recovery.json','source/heat-pump-water-heater.json','source/room-ventilator.json',
        'source/thermal-design-constraints.json','data/hydronic-constructability.json',
        'thermal-study.html','thermal-study.canvas.tsx']
receipt={'status':'passed','scope':'Calculated energy balances, geometry lengths, scenario coverage, data freshness, links and redaction; not physical commissioning',
         'storage_cases':len(h['storage_scenarios']),'room_routes':'REQUIRES_PRIVATE_ROOM_ROUTE_COUNT',
         'source_sha256':{p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in inputs}}
(R/'exports/thermal-study-verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Thermal study checks passed: energy conservation, 27 selectable cases, routes, metadata, links and redaction.')
