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
(r/'data/design.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
