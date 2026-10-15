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
d['version']=6
d['user_confirmed'].update({
 'att_input':'fiber directly into gateway',
 'fiber_strands_available':2,
 'purchased_lan_optics':'user reports a purchased single-strand 10G pair, still unidentified; Amazon order B0DYSC8Y68 is a 1.25G BiDi SFP pair and does not establish 10G capability',
 'shed_equipment':['AT&T gateway with original optical termination','h3 OpenWrt EdgeRouter 4','Synology','LAN switch','sixth Mist AP']})
d['fiber'].update({
 'calculation_scope':'house LAN switch to shed LAN switch; NOT full AT&T service extension',
 'strands':[{'id':'A','service':'AT&T PON','termination':'original AT&T optical module and gateway in shed','active_ethernet_optics':False},
            {'id':'B','service':'10G Ethernet LAN','termination':'10G design target requires a verified complementary SFP+ BiDi pair; purchased Amazon B0DYSC8Y68 pair is 1.25G, user-reported 10G pair remains unidentified','active_ethernet_optics':True}],
 'spare_strands':0,
 'att_feeder_length_m':None,
 'att_feeder_basis':'current demarc location and path to shared outdoor duct unknown; field measure separately',
 'connector_status':'verify exact types/polish; do not directly mate APC and UPC',
 'redundancy':'two services share cable/duct, not redundant paths',
 'inventory_reference':'data/inventory.json',
 'ten_gigabit_optics_verified':False})
d['shed']={
 'router':{'name':'h3','model':'EdgeRouter 4','software':'OpenWrt','physical_port_limit_gbps':1},
 'gateway_model':None,'synology_model':None,'synology_nic_gbps':None,
 'ap':{'id':'A6','model':'Mist (AP63 assumed; confirm)','x':4.53,'z':-5.11,'height_above_yard_m':1.8,
       'basis':'proposed house-facing shed facade; outside metal cladding if present; coordinates and height unmeasured',
       'orientation':'face toward house; reproducible 90-degree housing rotation is an experiment, not verified pure H polarization',
       'role':'candidate 2.4GHz transmitter for associated ESP32-S3 CSI receiver; not a CSI receiver itself'},
 'local_cables':[{'id':'S01','from':'AT&T LAN','to':'h3 WAN','length_m':None},
                 {'id':'S02','from':'h3 LAN','to':'shed switch LAN','length_m':None},
                 {'id':'S03','from':'Synology NIC','to':'shed switch LAN','length_m':None},
                 {'id':'S04','from':'A6 Mist PoE','to':'shed switch PoE LAN','length_m':None}],
 'local_length_basis':'rack/device layout and penetrations not surveyed; excluded from house-switch copper totals'}
d['sensing']={
 'source':'ruview-home-sensing local records read 2026-10-14; not a live status check',
 'receiver_type':'ESP32-S3, 2.4GHz associated-only, single receive stream, 64 LLTF I/Q pairs',
 'receivers':[{'id':'N1','name':'living/dining clock','x':5.49,'y':1.50,'z':15.53},
              {'id':'N2','name':'kitchen fridge cabinet','x':7.24,'y':1.50,'z':6.38},
              {'id':'N3','name':'kitchen microwave','x':4.91,'y':1.50,'z':9.10}],
 'geometry_basis':'existing documented centres; phase centres/plan offsets approximate',
 'new_receiver':'recommended for simultaneous additional link; location to qualify, not installed by this task',
 'polarization':'unverified; compare controlled mounting orientations',
 'recognition_status':'experimental; no claimed improvement or qualified fall/posture/position detection'}
# Coordinates below remain provisional. The grouping and camera direction, not
# the surveyed position of the panel or a clear wall cavity, were confirmed.
garage=json.loads((r/'source/garage-context.json').read_text())
garage['risks']=[
 'Device grouping at the entrance panel and deep camera direction are user-confirmed; exact coordinates and heights remain approximate'
 if 'Requested sensor/meter/monitor locations are unknown' in risk else risk
 for risk in garage['risks']]
selected=next(s for s in garage['scenarios'] if s['id']==garage['selected_scenario'])
garage['selected_endpoints']=selected['endpoints']
d['garage']=garage
d['user_confirmed'].update({'garage_under_living':True,'garage_independent_copper_runs':4,'garage_switch':False,
 'garage_device_grouping':'water-level converter, Victron meter and Vue3 ESPHome at one panel near entrance',
 'garage_camera':'deep in garage, facing vehicle gates',
 'garage_coordinates':'provisional; entry interpreted as west pedestrian entry, not surveyed',
 'garage_cable_route':'four separate outdoor Ethernet runs via roof to a separate sealed attic penetration near the ventilation pipe at the corridor beginning approached from living/dining; exact geometry unmeasured'})
names={'G01':'Датчик уровня воды · Ethernet','G02':'Счётчик Victron · Ethernet',
       'G03':'Vue3 ESPHome · Ethernet','G04':'Камера гаража → ворота'}
for e in ends:e['floor']='upper'
for e in selected['endpoints']:
 x,y,z=e['position_xyz_upper_m']
 endpoint=point(e['id'],names[e['id']],'G',x,y,z,'camera' if e['id']=='G04' else 'iot',basis=e['basis'])
 endpoint.update(floor='garage',routing='outdoor_roof_and_garage_perimeter',
                 garage_lane_entry_xz=e['ceiling_lane_entry_xz_m'],
                 height_above_garage_floor_m=e['height_above_garage_floor_m'],
                 location_status=e['location_status'])
 if 'aim_reference' in e:endpoint['aim_reference']=e['aim_reference']
 ends.append(endpoint)
additional_cameras=json.loads((r/'source/additional-camera-placements.json').read_text())
d['additional_camera_placements']=additional_cameras
d['additional_camera_placements_reference']='source/additional-camera-placements.json'
for camera in additional_cameras['cameras']:
 x,y,z=camera['proposed_xyz_m']
 endpoint=point(camera['id'],camera['name'],camera['room'],x,y,z,'camera',basis=camera['placement_basis'])
 endpoint.update(floor='upper',power='PoE',placement_status='provisional',
                 user_description=camera['user_description'],ambiguities=camera['ambiguities'])
 ends.append(endpoint)
d['user_confirmed'].update({'additional_poe_cameras':6,'total_camera_cable_endpoints':9})
d['power_design_reference']='data/power-design.json'
d['switch_inventory_reference']='data/power-design.json#/switch'
d['user_confirmed'].update({'house_switch_supply':'direct battery DC over copper AWG12 from shed','battery_charge_upper_v':56.1,'battery_capacity_kwh':36,'sunny_day_solar_yield_up_to_kwh':16})
(r/'data/design.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
