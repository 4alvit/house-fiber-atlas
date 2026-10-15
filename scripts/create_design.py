raise SystemExit('Historical private design inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
def point(id,name,room,x,y,z,kind,anchor=None,basis='proposed; coordinates require on-site confirmation'):
 return dict(id=id,name=name,room=room,x=x,y=y,z=z,kind=kind,anchor=anchor or [x,z],basis=basis)
a=json.loads((r/'source/architecture.json').read_text())
def center(id):
 from shapely.geometry import Polygon
 return list(Polygon(next(p['polygon'] for p in a['rooms'] if p['id']==id)).centroid.coords)[0]
ends=[point('E01','REQUIRES_PRIVATE_DESIGN_E01_ARG_1','REQUIRES_PRIVATE_DESIGN_E01_ARG_2','REQUIRES_PRIVATE_DESIGN_E01_ARG_3','REQUIRES_PRIVATE_DESIGN_E01_ARG_4','REQUIRES_PRIVATE_DESIGN_E01_ARG_5','REQUIRES_PRIVATE_DESIGN_E01_ARG_6',basis='REQUIRES_PRIVATE_DESIGN_E01_BASIS'),
point('E02','REQUIRES_PRIVATE_DESIGN_E02_ARG_1','REQUIRES_PRIVATE_DESIGN_E02_ARG_2','REQUIRES_PRIVATE_DESIGN_E02_ARG_3','REQUIRES_PRIVATE_DESIGN_E02_ARG_4','REQUIRES_PRIVATE_DESIGN_E02_ARG_5','REQUIRES_PRIVATE_DESIGN_E02_ARG_6',anchor='REQUIRES_PRIVATE_DESIGN_E02_ANCHOR',basis='height proposed; external final tail included'),
point('E03','REQUIRES_PRIVATE_DESIGN_E03_ARG_1','REQUIRES_PRIVATE_DESIGN_E03_ARG_2','REQUIRES_PRIVATE_DESIGN_E03_ARG_3','REQUIRES_PRIVATE_DESIGN_E03_ARG_4','REQUIRES_PRIVATE_DESIGN_E03_ARG_5','REQUIRES_PRIVATE_DESIGN_E03_ARG_6',basis='exact window pier / mounting position still to confirm'),
point('E04','REQUIRES_PRIVATE_DESIGN_E04_ARG_1','REQUIRES_PRIVATE_DESIGN_E04_ARG_2','REQUIRES_PRIVATE_DESIGN_E04_ARG_3','REQUIRES_PRIVATE_DESIGN_E04_ARG_4','REQUIRES_PRIVATE_DESIGN_E04_ARG_5','REQUIRES_PRIVATE_DESIGN_E04_ARG_6',basis='proposed outlet height'),
point('E05','REQUIRES_PRIVATE_DESIGN_E05_ARG_1','REQUIRES_PRIVATE_DESIGN_E05_ARG_2','REQUIRES_PRIVATE_DESIGN_E05_ARG_3','REQUIRES_PRIVATE_DESIGN_E05_ARG_4','REQUIRES_PRIVATE_DESIGN_E05_ARG_5','REQUIRES_PRIVATE_DESIGN_E05_ARG_6',basis='proposed outlet height'),
point('E06','REQUIRES_PRIVATE_DESIGN_E06_ARG_1','REQUIRES_PRIVATE_DESIGN_E06_ARG_2','REQUIRES_PRIVATE_DESIGN_E06_ARG_3','REQUIRES_PRIVATE_DESIGN_E06_ARG_4','REQUIRES_PRIVATE_DESIGN_E06_ARG_5','REQUIRES_PRIVATE_DESIGN_E06_ARG_6',basis='proposed outlet height'),
point('E07','REQUIRES_PRIVATE_DESIGN_E07_ARG_1','REQUIRES_PRIVATE_DESIGN_E07_ARG_2','REQUIRES_PRIVATE_DESIGN_E07_ARG_3','REQUIRES_PRIVATE_DESIGN_E07_ARG_4','REQUIRES_PRIVATE_DESIGN_E07_ARG_5','REQUIRES_PRIVATE_DESIGN_E07_ARG_6',basis='Ethernet/PoE capability unconfirmed'),
point('E08','REQUIRES_PRIVATE_DESIGN_E08_ARG_1','REQUIRES_PRIVATE_DESIGN_E08_ARG_2','REQUIRES_PRIVATE_DESIGN_E08_ARG_3','REQUIRES_PRIVATE_DESIGN_E08_ARG_4','REQUIRES_PRIVATE_DESIGN_E08_ARG_5','REQUIRES_PRIVATE_DESIGN_E08_ARG_6',basis='exact product and power unconfirmed'),
point('E09','REQUIRES_PRIVATE_DESIGN_E09_ARG_1','REQUIRES_PRIVATE_DESIGN_E09_ARG_2','REQUIRES_PRIVATE_DESIGN_E09_ARG_3','REQUIRES_PRIVATE_DESIGN_E09_ARG_4','REQUIRES_PRIVATE_DESIGN_E09_ARG_5','REQUIRES_PRIVATE_DESIGN_E09_ARG_6',basis='cable reserved; RF disabled during normal operation')]
for n,room in enumerate('REQUIRES_PRIVATE_DESIGN_AP_ROOM_ALLOCATION',1):
 x,z=center(room)
 ends.append(point('A'+str(n),'Mist AP63 — '+next(p['name'] for p in a['rooms'] if p['id']==room),room,round(x,4),'REQUIRES_PRIVATE_DESIGN_AP_SUPPORT_PLANE_Y_M',round(z,4),'ap',basis='room polygon centroid; proposed attic support plane, height not surveyed'))
d={'name':'House Fiber Atlas','version':1,'user_confirmed':{'porch':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_PORCH','five_ap_rooms':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_FIVE_AP_ROOMS','living_ap_also_serves':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_LIVING_AP_ALSO_SERVES'},
'parameters':{'attic_cable_y_m':'REQUIRES_PRIVATE_DESIGN_PARAMETERS_ATTIC_CABLE_Y_M','switch_y_m':'REQUIRES_PRIVATE_DESIGN_PARAMETERS_SWITCH_Y_M','ceiling_y_m':'REQUIRES_PRIVATE_DESIGN_PARAMETERS_CEILING_Y_M','route_allowance_fraction':.15,'copper_slack_switch_m':1.5,'copper_slack_endpoint_m':.5,'fiber_slack_house_m':3.0,'fiber_slack_shed_m':3.0,'yard_depth_m':'REQUIRES_PRIVATE_DESIGN_PARAMETERS_YARD_DEPTH_M','yard_below_upper_floor_m':'REQUIRES_PRIVATE_DESIGN_PARAMETERS_YARD_BELOW_UPPER_FLOOR_M','yard_elevation_basis':'independent design assumption, not a measured floor alignment','duct_depth_below_yard_m':.30,'duct_depth_basis':'modeling placeholder, not prescribed trench depth'},
'candidates':[
{'id':'V1','name':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_1_NAME','x':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_1_X','y':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_1_Y','z':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_1_Z','preferred':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_1_PREFERRED','basis':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_1_BASIS'},
{'id':'V2','name':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_2_NAME','x':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_2_X','y':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_2_Y','z':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_2_Z','preferred':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_2_PREFERRED','basis':'keep panel clear of TV, grille and door'},
{'id':'V3','name':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_3_NAME','x':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_3_X','y':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_3_Y','z':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_3_Z','preferred':'REQUIRES_PRIVATE_DESIGN_CANDIDATE_3_PREFERRED','basis':'furniture/access constraint'}],
'endpoints':ends,
'fiber':{'exit_xz':'REQUIRES_PRIVATE_DESIGN_FIBER_EXIT_XZ','house_drop_xz':'REQUIRES_PRIVATE_DESIGN_FIBER_HOUSE_DROP_XZ','waypoints_xz':'REQUIRES_PRIVATE_DESIGN_FIBER_WAYPOINTS_XZ','shed_switch_xz':'REQUIRES_PRIVATE_DESIGN_FIBER_SHED_SWITCH_XZ','shed_switch_above_yard_m':'REQUIRES_PRIVATE_DESIGN_FIBER_SHED_SWITCH_ABOVE_YARD_M','basis':'utility survey mandatory before routing. Outdoor ground geometry unmeasured.'}}
d['version']=6
d['user_confirmed'].update({
 'att_input':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_ATT_INPUT',
 'fiber_strands_available':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_FIBER_STRANDS_AVAILABLE',
 'purchased_lan_optics':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_PURCHASED_LAN_OPTICS',
 'shed_equipment':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_SHED_EQUIPMENT'})
d['fiber'].update({
 'calculation_scope':'REQUIRES_PRIVATE_DESIGN_FIBER_CALCULATION_SCOPE',
 'strands':[{'id':'A','service':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_1_SERVICE','termination':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_1_TERMINATION','active_ethernet_optics':False},
            {'id':'B','service':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_2_SERVICE','termination':'10G design target requires a verified complementary SFP+ BiDi pair','active_ethernet_optics':True}],
 'spare_strands':'REQUIRES_PRIVATE_DESIGN_FIBER_SPARE_STRANDS',
 'att_feeder_length_m':None,
 'att_feeder_basis':'current demarc location and path to shared outdoor duct unknown; field measure separately',
 'connector_status':'verify exact types/polish; do not directly mate APC and UPC',
 'redundancy':'two services share cable/duct, not redundant paths',
 'inventory_reference':'data/inventory.json',
 'ten_gigabit_optics_verified':False})
d['shed']={
 'router':{'name':'REQUIRES_PRIVATE_DESIGN_SHED_ROUTER_NAME','model':'REQUIRES_PRIVATE_DESIGN_SHED_ROUTER_MODEL','software':'REQUIRES_PRIVATE_DESIGN_SHED_ROUTER_SOFTWARE','physical_port_limit_gbps':'REQUIRES_PRIVATE_DESIGN_SHED_ROUTER_PHYSICAL_PORT_LIMIT_GBPS'},
 'gateway_model':None,'synology_model':None,'synology_nic_gbps':None,
 'ap':{'id':'A6','model':'REQUIRES_PRIVATE_DESIGN_SHED_AP_MODEL','x':'REQUIRES_PRIVATE_DESIGN_SHED_AP_X','z':'REQUIRES_PRIVATE_DESIGN_SHED_AP_Z','height_above_yard_m':'REQUIRES_PRIVATE_DESIGN_SHED_AP_HEIGHT_ABOVE_YARD_M',
       'basis':'outside metal cladding if present; coordinates and height unmeasured',
       'orientation':'reproducible 90-degree housing rotation is an experiment, not verified pure H polarization',
       'role':'candidate 2.4GHz transmitter for associated ESP32-S3 CSI receiver; not a CSI receiver itself'},
 'local_cables':[{'id':'S01','from':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_1_FROM','to':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_1_TO','length_m':None},
                 {'id':'S02','from':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_2_FROM','to':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_2_TO','length_m':None},
                 {'id':'S03','from':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_3_FROM','to':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_3_TO','length_m':None},
                 {'id':'S04','from':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_4_FROM','to':'REQUIRES_PRIVATE_DESIGN_SHED_CABLE_4_TO','length_m':None}],
 'local_length_basis':'rack/device layout and penetrations not surveyed; excluded from house-switch copper totals'}
d['sensing']={
 'source':'REQUIRES_PRIVATE_DESIGN_SENSING_SOURCE',
 'receiver_type':'ESP32-S3, 2.4GHz associated-only, single receive stream, 64 LLTF I/Q pairs',
 'receivers':[{'id':'N1','name':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_1_NAME','x':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_1_X','y':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_1_Y','z':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_1_Z'},
              {'id':'N2','name':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_2_NAME','x':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_2_X','y':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_2_Y','z':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_2_Z'},
              {'id':'N3','name':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_3_NAME','x':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_3_X','y':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_3_Y','z':'REQUIRES_PRIVATE_DESIGN_SENSING_RECEIVER_3_Z'}],
 'geometry_basis':'phase centres/plan offsets approximate',
 'new_receiver':'recommended for simultaneous additional link; location to qualify, not installed by this task',
 'polarization':'unverified; compare controlled mounting orientations',
 'recognition_status':'experimental; no claimed improvement or qualified fall/posture/position detection'}
# Coordinates below remain provisional. The grouping and camera direction, not
# the surveyed position of the panel or a clear wall cavity, were confirmed.
garage=json.loads((r/'source/garage-context.json').read_text())
garage['risks']=[
 'exact coordinates and heights remain approximate'
 if 'Requested sensor/meter/monitor locations are unknown' in risk else risk
 for risk in garage['risks']]
selected=next(s for s in garage['scenarios'] if s['id']==garage['selected_scenario'])
garage['selected_endpoints']=selected['endpoints']
d['garage']=garage
d['user_confirmed'].update({'garage_under_living':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_UNDER_LIVING','garage_independent_copper_runs':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_INDEPENDENT_COPPER_RUNS','garage_switch':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_SWITCH',
 'garage_device_grouping':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_DEVICE_GROUPING',
 'garage_camera':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_CAMERA',
 'garage_coordinates':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_COORDINATES',
 'garage_cable_route':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_GARAGE_CABLE_ROUTE'})
names={'G01':'REQUIRES_PRIVATE_DESIGN_GARAGE_ENDPOINT_NAMES_G01','G02':'REQUIRES_PRIVATE_DESIGN_GARAGE_ENDPOINT_NAMES_G02',
       'G03':'REQUIRES_PRIVATE_DESIGN_GARAGE_ENDPOINT_NAMES_G03','G04':'REQUIRES_PRIVATE_DESIGN_GARAGE_ENDPOINT_NAMES_G04'}
for e in ends:e['floor']='upper'
for e in selected['endpoints']:
 x,y,z=e['position_xyz_upper_m']
 endpoint=point(e['id'],names[e['id']],'REQUIRES_PRIVATE_DESIGN_GARAGE_ROOM',x,y,z,'camera' if e['id']=='REQUIRES_PRIVATE_DESIGN_GARAGE_CAMERA_ENDPOINT_ID' else 'iot',basis=e['basis'])
 endpoint.update(floor='garage',routing='REQUIRES_PRIVATE_DESIGN_GARAGE_ROUTING_SELECTION',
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
d['user_confirmed'].update({'additional_poe_cameras':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_ADDITIONAL_POE_CAMERAS','total_camera_cable_endpoints':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_TOTAL_CAMERA_CABLE_ENDPOINTS'})
d['power_design_reference']='data/power-design.json'
d['switch_inventory_reference']='data/power-design.json#/switch'
d['user_confirmed'].update({'house_switch_supply':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_HOUSE_SWITCH_SUPPLY','battery_charge_upper_v':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_BATTERY_CHARGE_UPPER_V','battery_capacity_kwh':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_BATTERY_CAPACITY_KWH','sunny_day_solar_yield_up_to_kwh':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_SUNNY_DAY_SOLAR_YIELD_UP_TO_KWH'})
(r/'data/design.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
