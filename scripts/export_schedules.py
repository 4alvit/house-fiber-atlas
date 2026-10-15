"""Export dimensions, a hypothetical 24-port plan, and actual switch capacity."""
import json,csv
from pathlib import Path
from shapely.geometry import Polygon
r=Path(__file__).resolve().parents[1];a=json.loads((r/'source/architecture.json').read_text());d=json.loads((r/'data/design.json').read_text())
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
  if e['id'] in ('G01','G02','G03'):note='Garage common panel near entrance; separate cable per device; Ethernet/PoE capability must be verified'
  elif e['id']=='G04':note='Deep garage camera aimed at vehicle gates; exact position/PoE model unverified'
  if e.get('floor')=='garage':note+='; planned exterior wall/roof route via separate sealed penetration beside vent R1; not through active vent interior'
  w.writerow([i,e['id'],e['name'],note,'Hypothetical 24-port target; NOT actual netPower 16P port assignment'])
 for i in range(len(ends)+1,25):w.writerow([i,'SPARE','Резерв только целевого 24-портового варианта','','Hypothetical 24-port target; actual netPower 16P has zero spare and a two-line deficit'])
 w.writerow(['SFP+1','SHED','Оптика до шеда','Target 10G BiDi on strand B; complementary SFP+ pair unverified; located purchase is 1.25G SFP','Hypothetical target assignment; actual netPower has 2 SFP+ cages'])
 w.writerow(['SFP+2','SPARE','Резерв SFP+','','Hypothetical target assignment; not counted as a copper RJ45 port'])
with (r/'exports/existing-switch-capacity.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n")
 w.writerow(['scenario','model','rj45_ports','rj45_speed_gbps','required_copper_lines','unassigned_line_count','spare_rj45_count','sfp_plus_cages','status'])
 w.writerow(['actual_hardware',hardware['manufacturer']+' '+hardware['model'],hardware['rj45_ports'],hardware['rj45_speed_gbps'],len(ends),max(0,len(ends)-hardware['rj45_ports']),max(0,hardware['rj45_ports']-len(ends)),hardware['sfp_plus_ports'],'Two required copper lines cannot be connected simultaneously; endpoint prioritization/hardware expansion not decided'])
 w.writerow(['hypothetical_target','Unselected 24-port switch',24,'not selected',len(ends),max(0,len(ends)-24),max(0,24-len(ends)),2,'port-schedule.csv belongs to this target scenario only; not a purchase or actual port map'])
with (r/'exports/shed-connections.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['connection','from','to','medium','length_m','note'])
 for link in d['shed']['local_cables']:
  w.writerow([link['id'],link['from'],link['to'],'copper',link['length_m'],'local layout unmeasured; excluded from house cable total'])
 w.writerow(['F-A','existing AT&T fiber entry','original AT&T optical termination in shed','single-mode strand A','','passive PON extension; exact whole route unknown; no Ethernet switch'])
 w.writerow(['F-B','house switch SFP+','shed switch SFP+','single-mode strand B','','Target 10G BiDi; 10G SFP+ pair unverified; route estimate differs from purchased 304.8m assembly length'])
with (r/'exports/sensing-link-geometry.csv').open('w',newline='') as f:
 import math
 ap=d['shed']['ap'];ap_y=ap['height_above_yard_m']-d['parameters']['yard_below_upper_floor_m']
 w=csv.writer(f,lineterminator="\n");w.writerow(['candidate_transmitter','receiver','straight_3d_distance_m','status'])
 for node in d['sensing']['receivers']:
  w.writerow([ap['id'],node['id'],round(math.dist([ap['x'],ap_y,ap['z']],[node['x'],node['y'],node['z']]),2),'potential path only; requires actual associated BSSID; NOT measured RF range or coverage'])
print('Exported room dimensions and port assignments.')
