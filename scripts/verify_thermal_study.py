"""Check current direct-preheat artifacts; no claim of physical commissioning."""
raise SystemExit('Historical private validation expectations are unavailable in this sanitized source; use the preserved private archive for reproduction.')
from pathlib import Path
import csv
import hashlib
import itertools
import json
import math
import re

R=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((R/p).read_text())
direct=read('data/direct-potable-preheat.json')
v=read('data/ventilation-heat-recovery.json');g=read('data/thermal-layout.json')
rooms=read('data/room-ventilation-layout.json')
constraints=read('source/thermal-design-constraints.json')
close=lambda a,b:math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-8)

# Independently check the exported steady model's units, energy balance and grid.
cases=direct['scenarios']
keys=['active_length_m','attic_effective_c','external_h_w_m2k','total_potable_flow_lpm']
assert {tuple(s[k] for k in keys) for s in cases}==set(itertools.product([25,50,100,200],[35,45,55],[3,6,10],[4,8,12]))
assert len(cases)==108
for s in cases:
    assert s['cold_inlet_c']<s['steady_outlet_c']<s['attic_effective_c']
    assert close(s['draw_duration_h'],s['assumed_draw_l']/s['total_potable_flow_lpm']/60)
    assert close(s['steady_useful_heat_kwh'],s['steady_heat_w']*s['draw_duration_h']/1000)
    # Same representative 40 C properties, explicitly declared by the model.
    assert close(s['steady_useful_heat_kwh'],992*s['assumed_draw_l']/1000*4179*(s['steady_outlet_c']-s['cold_inlet_c'])/3.6e6)
    assert close(s['avoided_hpwh_electric_kwh_at_cop3'],s['steady_useful_heat_kwh']/3)
    assert close(s['pipe_and_assumed_local_loss_psi']*6.894757293168,s['pipe_and_assumed_local_loss_kpa'])
    assert close(s['nominal_one_inventory_passage_min'],s['total_added_pipe_water_l']/s['total_potable_flow_lpm'])
    assert s['circulation_pump_kwh']==0 and s['control_energy_kwh'] is None
for length,air,h in itertools.product([25,50,100,200],[35,45,55],[3,6,10]):
    rows=sorted([s for s in cases if (s['active_length_m'],s['attic_effective_c'],s['external_h_w_m2k'])==(length,air,h)],key=lambda s:s['total_potable_flow_lpm'])
    assert all(a['steady_outlet_c']>b['steady_outlet_c'] for a,b in zip(rows,rows[1:]))
    assert all(a['pipe_and_assumed_local_loss_kpa']<b['pipe_and_assumed_local_loss_kpa'] for a,b in zip(rows,rows[1:]))
with (R/'exports/direct-potable-preheat.csv').open() as f:
    exported=list(csv.DictReader(f))
assert len(exported)==len(cases)
for row,s in zip(exported,cases):
    assert set(row)==set(s)
    for key,value in s.items():
        assert (row[key]=='' if value is None else close(float(row[key]),value)),key
assert direct['dedicated_storage_l']==direct['heat_exchanger_count']==direct['circulation_pump_count']==0
assert constraints['buffer_volume_selected_l']==constraints['heat_exchanger_count']==constraints['circulation_pump_count']==0
assert constraints['primary_attic_heat_recovery']=='direct potable cold-inlet preheat through attic PEX'
assert g['circuit_type']=='direct_potable_mains_preheat'

# Same physical routes, now with explicit flow direction through both common pipes.
for loop in g['loops']:
    p=loop['vertices_xyz_m'];assert p[0]==p[-1]
    assert close(sum(math.dist(a,b) for a,b in zip(p,p[1:])),'REQUIRES_PRIVATE_LOOP_GEOMETRY_M')
    assert loop['planning_cut_m']=='REQUIRES_PRIVATE_PLANNING_CUT_M'
up,down=g['common_pipes']
assert up['id']=='potable_up_riser' and down['id']=='preheated_down_riser'
assert up['vertices_xyz_m']==list(reversed(down['vertices_xyz_m']))
for p in g['common_pipes']:
    assert close(sum(math.dist(a,b) for a,b in zip(p['vertices_xyz_m'],p['vertices_xyz_m'][1:])),p['geometry_m'])
assert close(g['common_pair_geometry_m'],2*g['common_one_way_geometry_m'])
assert g['heater_floor_point_xyz_m']=='REQUIRES_PRIVATE_HEATER_FLOOR_POINT_XYZ_M'
assert g['collector_planning_cut_total_m']=='REQUIRES_PRIVATE_COLLECTOR_PLANNING_CUT_TOTAL_M' and g['common_pair_planning_cut_m']=='REQUIRES_PRIVATE_COMMON_PAIR_PLANNING_CUT_M'
assert len(list(csv.DictReader((R/'exports/room-ventilation-routes.csv').open())))=='REQUIRES_PRIVATE_ROOM_ROUTE_COUNT'
for m in v['room_ventilation_scenarios']['flow_modes']:
    assert m['total_supply_m3_h']==4*m['per_room_supply_m3_h']==m['total_extract_m3_h']
for document in [direct,g,rooms]:
    for p,sha in document.get('source_sha256',{}).items():
        local=R/p
        if local.exists():assert hashlib.sha256(local.read_bytes()).hexdigest()==sha,(p,'stale source')

html=(R/'thermal-study.html').read_text()
embedded=json.loads(re.search(r'<script>const DATA=(.*?);const Q=',html,re.S).group(1).replace('<\\/','</'))
assert embedded['direct']==direct and embedded['constraints']==constraints
assert 'hydronic' not in embedded and 'constructability' not in embedded
assert next(o for o in v['options'] if o['id']=='D')['status'].startswith('primary')
assert 'Direct potable' in next(o for o in v['options'] if o['id']=='D')['name']
assert next(o for o in v['options'] if o['id']=='B')['status'].startswith('comparison')
assert 'bufferRows' not in html and html.count('<svg')==4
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
inputs=['scripts/analyze_direct_preheat.py','scripts/build_thermal_study.py','scripts/verify_thermal_study.py',
        'data/direct-potable-preheat.json','exports/direct-potable-preheat.csv',
        'data/thermal-layout.json','data/room-ventilation-layout.json','data/ventilation-heat-recovery.json',
        'source/heat-pump-water-heater.json','source/room-ventilator.json','source/thermal-design-constraints.json',
        'research/direct-inlet-preheat.md','thermal-figures/30-direct-potable-preheat.svg',
        'thermal-study.html','thermal-study.canvas.tsx']
receipt={'status':'passed','scope':'Direct-preheat steady heat balance, scenario grid, geometry, data freshness, links and redaction; not physical commissioning',
         'direct_preheat_cases':len(cases),'room_routes':'REQUIRES_PRIVATE_ROOM_ROUTE_COUNT',
         'source_sha256':{p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in inputs}}
(R/'exports/thermal-study-verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Thermal study checks passed: 108 direct-preheat cases, heat balance, routes, metadata, links and redaction.')
