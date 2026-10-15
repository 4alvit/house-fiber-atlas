import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
def point(id,name,room,x,y,z,kind,anchor=None,basis='proposed; coordinates require on-site confirmation'):
 return dict(id=id,name=name,room=room,x=x,y=y,z=z,kind=kind,anchor=anchor or [x,z],basis=basis)
a=json.loads((r/'source/architecture.json').read_text())
def center(id):
 from shapely.geometry import Polygon
 return list(Polygon(next(p['polygon'] for p in a['rooms'] if p['id']==id)).centroid.coords)[0]
ends=[point('E01','Розетка между окнами','B1',4.55,.35,.5,'socket',basis='NE corner between perpendicular W01/W02, not a flat wall midpoint'),
point('E02','Камера переднего порча','P',1.411,2.45,14.147,'camera',anchor=[1.67,14.147],basis='front_porch.py mounting area, height proposed; external final tail included'),
point('E03','Камера окон зала','L',4.0065,2.30,20.595,'camera',basis='central bay axis; exact window pier / mounting position still to confirm'),
point('E04','Телевизор в зале','L',5.69,1.50,17.82,'tv',basis='existing inventory X/Z, proposed outlet height'),
point('E05','Телевизор во второй спальне','B2',3.254,1.50,5.95,'tv',basis='existing inventory X/Z, proposed outlet height'),
point('E06','Телевизор в студии','B3',.235,1.70,12.93,'tv',basis='existing inventory X/Z, proposed outlet height'),
point('E07','Zigbee в коридоре','H',3.83,2.65,7.68,'iot',basis='ceiling before B2 door; Ethernet/PoE capability unconfirmed'),
point('E08','Samsung в коридоре','H',4.05,2.65,7.68,'iot',basis='near B2 door; exact product and power unconfirmed'),
point('E09','Резервная точка в коридоре','H',3.64,2.65,7.68,'reserve',basis='cable reserved; RF disabled during normal operation')]
for n,room in enumerate(['B1','B2','B3','K','L'],1):
 x,z=center(room)
 ends.append(point('A'+str(n),'Mist AP63 — '+next(p['name'] for p in a['rooms'] if p['id']==room),room,round(x,4),3.,round(z,4),'ap',basis='room polygon centroid; proposed attic support plane, height not surveyed'))
d={'name':'House Fiber Atlas','version':1,'user_confirmed':{'porch':'front entry','five_ap_rooms':['B1','B2','B3','K','L'],'living_ap_also_serves':'D (coverage must be measured)'},
'parameters':{'attic_cable_y_m':3.0,'switch_y_m':1.4,'ceiling_y_m':2.7,'route_allowance_fraction':.15,'copper_slack_switch_m':1.5,'copper_slack_endpoint_m':.5,'fiber_slack_house_m':3.0,'fiber_slack_shed_m':3.0,'yard_depth_m':7.0,'yard_below_upper_floor_m':2.86,'yard_elevation_basis':'independent design assumption, not a measured floor alignment; source display yard uses -1.8m','duct_depth_below_yard_m':.30,'duct_depth_basis':'modeling placeholder, not prescribed trench depth'},
'candidates':[
{'id':'V1','name':'Шкаф студии · сухая задняя стенка','x':.81,'y':1.4,'z':9.0443,'preferred':True,'basis':'North niche partition adjoining B2, rather than east BA1 wet wall. Reconfigure wardrobe backing.'},
{'id':'V2','name':'Вторая спальня · перегородка у TV','x':3.37597,'y':1.4,'z':6.90,'preferred':False,'basis':'East B2 partition before door D02; access from bedroom, keep panel clear of TV, grille and door'},
{'id':'V3','name':'Студия · перегородка у входа','x':3.37597,'y':1.4,'z':11.45,'preferred':False,'basis':'East B3 partition shared with dining room (not hall); furniture/access constraint'}],
'endpoints':ends,
'fiber':{'exit_xz':[4.55,0.0],'house_drop_xz':[4.55,-.20],'waypoints_xz':[[4.55,-.20],[3.50,-.20],[3.50,-5.00],[4.53,-5.00]],'shed_switch_xz':[4.53,-5.50],'shed_switch_above_yard_m':1.4,'basis':'Proposed protected perimeter/central-clear-lane duct, through provisional gap between play and solar zones; utility survey mandatory before routing. Outdoor ground geometry unmeasured.'}}
(r/'data/design.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
