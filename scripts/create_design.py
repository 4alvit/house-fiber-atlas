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
d['version']=2
d['user_confirmed'].update({
 'att_input':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_ATT_INPUT',
 'fiber_strands_available':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_FIBER_STRANDS_AVAILABLE',
 'purchased_lan_optics':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_PURCHASED_LAN_OPTICS',
 'shed_equipment':'REQUIRES_PRIVATE_DESIGN_USER_CONFIRMED_SHED_EQUIPMENT'})
d['fiber'].update({
 'calculation_scope':'REQUIRES_PRIVATE_DESIGN_FIBER_CALCULATION_SCOPE',
 'strands':[{'id':'A','service':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_1_SERVICE','termination':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_1_TERMINATION','active_ethernet_optics':False},
            {'id':'B','service':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_2_SERVICE','termination':'REQUIRES_PRIVATE_DESIGN_FIBER_STRAND_2_TERMINATION','active_ethernet_optics':True}],
 'spare_strands':'REQUIRES_PRIVATE_DESIGN_FIBER_SPARE_STRANDS',
 'att_feeder_length_m':None,
 'att_feeder_basis':'current demarc location and path to shared outdoor duct unknown; field measure separately',
 'connector_status':'verify exact types/polish; do not directly mate APC and UPC',
 'redundancy':'two services share cable/duct, not redundant paths'})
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
 'local_length_basis':'rack/device layout and penetrations not surveyed; excluded from house copper total'}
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
(r/'data/design.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
