"""Export dimensions, a hypothetical 24-port plan, and actual switch capacity."""
raise RuntimeError("Historical installation context unavailable; reproduce only from the preserved private archive.")
import json,csv
from pathlib import Path
from shapely.geometry import Polygon

from routing_inputs import run


def build(root, context, approved):
    r=root;a=json.loads((r/'source/architecture.json').read_text());d=json.loads((r/'data/design.json').read_text())
    power=json.loads((r/'data/power-design.json').read_text());hardware=power['switch']
    with (r/'exports/room-dimensions.csv').open('w',newline='') as f:
     w=csv.writer(f,lineterminator="\n");w.writerow(['room','name','bounding_width_m','bounding_depth_m','polygon_area_m2','basis'])
     for room in a['rooms']:
      p=Polygon(room['polygon']);x0,z0,x1,z1=p.bounds
      w.writerow([room['id'],room['name'],round(x1-x0,3),round(z1-z0,3),round(p.area,3),'traced interior polygon; bounding box is not every wall length; not field survey'])
    with (r/'exports/port-schedule.csv').open('w',newline='') as f:
     w=csv.writer(f,lineterminator="\n");w.writerow(['port','endpoint','name','note','allocation_basis'])
     ends=(sorted((e for e in d['endpoints'] if e['kind']=='ap'),key=lambda e:e['id'])
           +sorted((e for e in d['endpoints'] if e['kind']!='ap' and e.get('floor')!='garage'),key=lambda e:e['id'])
           +sorted((e for e in d['endpoints'] if e.get('floor')=='garage'),key=lambda e:e['id']))
     assert len(ends)<=24, 'Endpoint count exceeds proposed 24-port switch.'
     assert len({e['id'] for e in ends})==len(d['endpoints']), 'Duplicate or missing endpoint in port schedule.'
     for i,e in enumerate(ends,1):
      note='PoE required; actual netPower 16P RJ45 is limited to 1GbE, including AP63 links' if e['kind']=='ap' else 'PoE only if endpoint supports it'
      if e['id'].startswith(context['additional_camera_prefix']):note=context['narrative_21_34']
      if e['id'] in context['panel_endpoint_ids']:note=context['narrative_22_41']
      elif e['id']==context['deep_camera_id']:note=context['narrative_23_27']
      if e.get('floor')=='garage':note+=context['narrative_24_36']
      w.writerow([i,e['id'],e['name'],note,'Hypothetical 24-port target; NOT actual netPower 16P port assignment'])
     for i in range(len(ends)+1,25):w.writerow([i,'SPARE','Spare in hypothetical 24-port configuration only','','Hypothetical 24-port target; not the actual netPower 16P; see existing-switch-capacity.csv for live-hardware deficit'])
     w.writerow(['SFP+1','SHED','Fiber to shed',context['narrative_27_44'],'Hypothetical target assignment; actual netPower has 2 SFP+ cages'])
     w.writerow(['SFP+2','SPARE','Spare SFP+','','Hypothetical target assignment; not counted as a copper RJ45 port'])
    with (r/'exports/existing-switch-capacity.csv').open('w',newline='') as f:
     w=csv.writer(f,lineterminator="\n")
     w.writerow(['scenario','model','rj45_ports','rj45_speed_gbps','required_copper_lines','unassigned_line_count','spare_rj45_count','sfp_plus_cages','status'])
     w.writerow(['single_switch_comparison_hardware',hardware['manufacturer']+' '+hardware['model'],hardware['rj45_ports'],hardware['rj45_speed_gbps'],len(ends),max(0,len(ends)-hardware['rj45_ports']),max(0,hardware['rj45_ports']-len(ends)),hardware['sfp_plus_ports'],f"Single-switch comparison only: {max(0,len(ends)-hardware['rj45_ports'])} required copper lines cannot be connected simultaneously; endpoint prioritization/hardware expansion not decided"])
     w.writerow(['hypothetical_target','Unselected 24-port switch',24,'not selected',len(ends),max(0,len(ends)-24),max(0,24-len(ends)),2,'port-schedule.csv belongs to this target scenario only; not a purchase or actual port map'])
    with (r/'exports/shed-connections.csv').open('w',newline='') as f:
     w=csv.writer(f,lineterminator="\n");w.writerow(['connection','from','to','medium','length_m','note'])
     for link in d['shed']['local_cables']:
      w.writerow([link['id'],link['from'],link['to'],'copper',link['length_m'],'local layout unmeasured; excluded from house cable total'])
     w.writerow(['F-A','REQUIRES_PRIVATE_SERVICE_ENTRY_LABEL','REQUIRES_PRIVATE_SERVICE_TERMINATION_LABEL','single-mode strand A','','passive PON extension; exact whole route unknown; no Ethernet switch'])
     w.writerow(['F-B','house switch SFP+','shed switch SFP+','single-mode strand B','',context['narrative_39_84']])
    with (r/'exports/sensing-link-geometry.csv').open('w',newline='') as f:
     import math
     ap=d['shed']['ap'];ap_y=ap['height_above_yard_m']-d['parameters']['yard_below_upper_floor_m']
     w=csv.writer(f,lineterminator="\n");w.writerow(['candidate_transmitter','receiver','straight_3d_distance_m','status'])
     for node in d['sensing']['receivers']:
      w.writerow([ap['id'],node['id'],round(math.dist([ap['x'],ap_y,ap['z']],[node['x'],node['y'],node['z']]),2),'potential path only; requires actual associated BSSID; NOT measured RF range or coverage'])
    print('Exported room dimensions and port assignments.')

    # The actual three-switch topology supersedes the single-switch comparison above.
    if (r/'data/dual-results.json').exists() and (r/'data/dual-power-results.json').exists():
     dual=json.loads((r/'data/dual-results.json').read_text())
     dual_power=json.loads((r/'data/dual-power-results.json').read_text())
     if (r/'data/dual-balanced-power-results.json').exists():
      balanced=json.loads((r/'data/dual-balanced-alternatives.json').read_text())
      balanced_power=json.loads((r/'data/dual-balanced-power-results.json').read_text())
      dual['pairs']+=balanced['scenarios']
      dual_power['groupings']+=balanced_power['groupings']
     endpoint_names={e['id']:e['name'] for e in d['endpoints']}
     with (r/'exports/dual-switch-port-schedule.csv').open('w',newline='') as f:
      w=csv.writer(f,lineterminator='\n')
      w.writerow(['plan_id','switch_id','port','poe_group','endpoint','name','power_status','allocation_basis'])
      for pair in dual['pairs']:
       for switch in pair['switches']:
        grouping=next(g for g in dual_power['groupings'] if g['plan_id']==pair['id'] and g['switch_id']==switch['id']);groups=grouping['groups']
        for group in groups:
         by_port={p['port']:p for p in group['ports']}
         for port in range(1 if group['group_id']==1 else 9,9 if group['group_id']==1 else 17):
          slot=by_port.get(port);eid=slot['endpoint_id'] if slot else 'SPARE'
          w.writerow([pair['id'],switch['id'],port,group['group_id'],eid,endpoint_names.get(eid,'Spare RJ45'),slot['power_status'] if slot else 'unused',f"Proposed actual netPower 16P; fixed grouping at AP30W/camera{grouping['design_camera_pse_w']}W PSE reference; NOT configured"])
        other=next(s['id'] for s in pair['switches'] if s['id']!=switch['id'])
        w.writerow([pair['id'],switch['id'],'SFP+1','',other,'Indoor fiber to '+other,'not PoE','Separate 10G optical link; modules unverified'])
        entry=switch['id']==pair['shed_uplink']['entry_switch_id']
        w.writerow([pair['id'],switch['id'],'SFP+2','','SHED' if entry else 'SPARE','One optical link to shed' if entry else 'Spare SFP+','not PoE','10G goal; modules unverified' if entry else 'Unused in proposed topology'])
     with (r/'exports/dual-switch-capacity.csv').open('w',newline='') as f:
      w=csv.writer(f,lineterminator='\n')
      w.writerow(['plan_id','switch_id','model','rj45_ports','rj45_speed_gbps','required_lines','spare_rj45','sfp_plus_used','spare_sfp_plus','status'])
      for pair in dual['pairs']:
       for switch in pair['switches']:
        w.writerow([pair['id'],switch['id'],'MikroTik netPower 16P',16,1,switch['rj45_used'],switch['spare_rj45'],switch['sfp_plus_used'],switch['spare_sfp_plus'],'Capacity fits; full PoE power budget remains unverified'])
     print('Exported dual-switch port schedules and capacity; single-switch target CSV remains comparison only.')


if __name__ == '__main__':
    run('export_schedules', build)
