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
 w.writerow(['SFP+1','SHED','Оптика до шеда','10GBASE-LR OS2 duplex'])
 w.writerow(['SFP+2','SPARE','Резерв',''])
print('Exported room dimensions and port assignments.')
