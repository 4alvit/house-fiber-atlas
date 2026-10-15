"""Export room dimensions and the proposed home switch port schedule."""
import json,csv
from pathlib import Path
from shapely.geometry import Polygon
r=Path(__file__).resolve().parents[1];a=json.loads((r/'source/architecture.json').read_text());d=json.loads((r/'data/design.json').read_text())
with (r/'exports/room-dimensions.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['room','name','bounding_width_m','bounding_depth_m','polygon_area_m2','basis'])
 for room in a['rooms']:
  p=Polygon(room['polygon']);x0,z0,x1,z1=p.bounds
  w.writerow([room['id'],room['name'],round(x1-x0,3),round(z1-z0,3),round(p.area,3),'traced interior polygon; bounding box is not every wall length; not field survey'])
with (r/'exports/port-schedule.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['port','endpoint','name','note'])
 ends=[e for e in d['endpoints'] if e['kind']=='ap']+[e for e in d['endpoints'] if e['kind']!='ap']
 for i,e in enumerate(ends,1):w.writerow([i,e['id'],e['name'],'2.5GbE PoE; validate negotiated mode' if e['kind']=='ap' else 'PoE only if endpoint supports it'])
 for i in range(len(ends)+1,25):w.writerow([i,'SPARE','Резерв',''])
 w.writerow(['SFP+1','SHED','Оптика до шеда','10G BiDi on strand B; complementary pair; exact modules unverified'])
 w.writerow(['SFP+2','SPARE','Резерв',''])
with (r/'exports/shed-connections.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['connection','from','to','medium','length_m','note'])
 for link in d['shed']['local_cables']:
  w.writerow([link['id'],link['from'],link['to'],'copper',link['length_m'],'local layout unmeasured; excluded from house cable total'])
 w.writerow(['F-A','existing carrier fiber entry','original carrier optical termination at the remote endpoint','single-mode strand A','','passive PON extension; exact whole route unknown; no Ethernet switch'])
 w.writerow(['F-B','house switch SFP+','shed switch SFP+','single-mode strand B','','10G BiDi; route estimate in cable/fiber calculations'])
with (r/'exports/sensing-link-geometry.csv').open('w',newline='') as f:
 import math
 ap=d['shed']['ap'];ap_y=ap['height_above_yard_m']-d['parameters']['yard_below_upper_floor_m']
 w=csv.writer(f,lineterminator="\n");w.writerow(['candidate_transmitter','receiver','straight_3d_distance_m','status'])
 for node in d['sensing']['receivers']:
  w.writerow([ap['id'],node['id'],round(math.dist([ap['x'],ap_y,ap['z']],[node['x'],node['y'],node['z']]),2),'potential path only; requires actual associated BSSID; NOT measured RF range or coverage'])
print('Exported room dimensions and port assignments.')
