"""An independent 3-4-5 route fixture; no household inputs or model execution.

The expected result is authored here: 5 m horizontal + 2 m rise + 1 m drop,
10% allowance and 1 m slack, hence 8 m geometric / 9.8 m design / 10 m cut.
The example approval is a test authority, not approval for private data.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from PIL import Image
from private_io import encode
from legacy_atlas_verification import contract
from thermal_report_bundle import write_bundle


def dataset():
    spec = contract()
    expected = {key: {'int':0,'float':0.0,'str':'Fictional example','list':[],
                      'tuple':[],'set':[],'dict':{}}[kind]
                for key,kind in spec['context_types'].items()}
    expected.update({'base.design_version':1,'base.endpoint_count':1,'base.candidate_count':1,
        'base.cable_count':1,'base.colocated_ids':['N'],'base.porch_description':'Example entry',
        'base.provider_input_description':'Example fiber input','base.ap_room_ids':['R'],
        'base.floor_counts':[['upper',1],['garage',0]],'base.historical_endpoint_count':1,
        'base.figure_count':1,'base.report_date':'2000-01-01'})
    square = [[0,0],[6,0],[6,6],[0,6]]
    candidate = {'id':'S','x':1,'y':1,'z':1}
    endpoint = {'id':'N','kind':'ap','floor':'upper','room':'R','x':4,'y':2,'z':5,'anchor':[4,5]}
    roof = {'roof_entry_xz':[1,1],'attic_entry_xyz':[1,3,1], 'roof_entry_xyz':[1,4,1],
            'roof_turn_xyz':[1,4,2],'eave_xyz':[2,0,2],'garage_exit_xyz':[2,0,1],
            'outdoor_route_xyz':[[1,4,1],[1,4,2],[2,0,2],[2,0,1]],
            'penetration':'Separate opening, never assume a clear cavity',
            'sensitivity_extra_common_outdoor_m':[0]}
    garage = {'elevations':{'garage_ceiling_service_y_upper_m':0},'roof_route':roof,
        'risers':[],'garage_polygon_xz_m':[[0,0],[2,0],[2,2],[0,2]],
        'garage_perimeter_ceiling_lane_xz_m':[[0,0],[2,0],[2,2],[0,2]],
        'active_route_mode':'outdoor_roof','route_contract':{'garage_switch':False},
        'wall_riser_comparison_reference':'data/example-history.json'}
    params = {'attic_cable_y_m':3,'switch_y_m':1,'copper_slack_switch_m':.5,
              'copper_slack_endpoint_m':.5,'route_allowance_fraction':.1}
    design = {'version':1,'parameters':params,'garage':garage,'endpoints':[endpoint],
        'candidates':[candidate],'additional_camera_placements':{'cameras':[]},
        'user_confirmed':{'garage_independent_copper_runs':0,'porch':'Example entry',
                          'att_input':'Example fiber input'},
        'fiber':{'strands':[{'active_ethernet_optics':False},{'service':'10G Ethernet LAN'}],
                 'spare_strands':0,'att_feeder_length_m':None,'ten_gigabit_optics_verified':False,
                 'house_drop_xz':[1,1],'waypoints_xz':[[1,1],[1,2]]},
        'shed':{'router':{'physical_port_limit_gbps':1}}}
    row = {'candidate':'S','endpoint':'N','floor':'upper','route_xyz':[[1,1,1],[1,3,1],[4,3,5],[4,2,5]],
        'path_xz':[[1,1],[4,5]],'geometric_m':8,'design_m':9.8,'cut_m':10,'slack_m':1,
        'attic_m':5,'up_m':2,'down_m':1,'riser_id':None,'garage_path_xz':[],
        'route_mode':'upper_attic','outdoor_route_xyz':[],'roof_entry_id':None,'roof_entry_xz':None}
    for key in ['attic_tail_m','external_tail_m','shaft_m','garage_m','garage_perimeter_m',
                'garage_wall_tail_m','garage_endpoint_tail_m','roof_entry_m','roof_m','exterior_m','outdoor_m']:
        row[key]=0
    fiber = {'route_xyz':[[1,1,1],[1,3,1],[1,3,2]],'geometric_m':3,'attic_m':1,'house_up_m':2,
             'house_descent_m':0,'outside_offset_m':0,'duct_m':0,'shed_tail_m':0,'shed_rise_m':0}
    summary = dict(candidate, copper_geometric_m=8,copper_design_m=9.8,copper_cut_m=10,
        upper_geometric_m=8,upper_design_m=9.8,upper_cut_m=10,upper_runs=1,
        garage_geometric_m=0,garage_design_m=0,garage_cut_m=0,garage_runs=0,
        extra_copper_vs_best_grid_m=5,fiber=fiber,garage_route_mode='outdoor_roof',
        historical_wall_comparison={'compared_endpoint_count':1,'copper_geometric_m':8,
            'current_common_endpoint_geometric_m':8,'current_common_endpoint_cut_m':10,'additional_geometry_m':0},
        additional_camera_runs=0,additional_camera_geometric_m=0,additional_camera_design_m=0,additional_camera_cut_m=0)
    result = {'design_version':1,'garage':garage,'cables':[row],'garage_riser_alternatives':[],
        'summary':[summary],'grid':[[1,1,8],[4,5,3]],
        'grid_min':{'x':4,'z':5,'copper_geometric_m':3,'endpoint_count':1},
        'garage_roof_sensitivity':[{'extra_common_outdoor_m_per_run':0,'candidate':'S',
            'added_total_geometry_m':0,'copper_geometric_m':8,'copper_design_m':9.8,'copper_cut_m':10}]}
    files = {'source/architecture.json':encode({'attic_footprint':square,'rooms':[{'id':'R','polygon':square}]}),
        'data/design.json':encode(design),'data/results.json':encode(result),
        'data/example-history.json':encode({'garage_riser_alternatives':[],
            'summary':[{'id':'S','fiber':fiber,'copper_geometric_m':8}]}),
        'README.md':b'[Example](figures/)\n','single-switch-comparison.html':b'<details>Fictional route</details>',
        'infrastructure/provisioning-receipt.json':encode({'repository':{'private':True}}),
        'exports/cable-schedule.csv':b'endpoint\nN\n','exports/additional-camera-placements.csv':b'endpoint\n',
        'exports/historical-garage-wall-riser-alternatives-v4.csv':b'endpoint\n',
        'exports/garage-roof-sensitivity.csv':b'extra\n0\n',
        'figures/example.svg':b'<svg xmlns="http://www.w3.org/2000/svg"><path d="M1 1L4 5"/></svg>'}
    buffer=io.BytesIO();Image.new('RGB',(2,2),'white').save(buffer,format='PNG');files['figures/example.png']=buffer.getvalue()
    return files, expected


def add_deep(files, expected):
    """One independently authored electrical case: 24 V, 2 ohm, 1 A, 22 W."""
    sha=lambda b:hashlib.sha256(b).hexdigest()
    expected.update({'deep.entry_switch':'S','deep.optical_cable_count':1,
        'deep.total_fiber_cut_m':5,'deep.shed_fiber_cut_m':2,'deep.inter_switch_fiber_cut_m':3,
        'deep.endpoint_count':1,'deep.copper_cut_m':12,'deep.rj45_counts':[1,0],
        'deep.sfp_counts':[1,2],'deep.feeder_lengths_m':[2,3],'deep.conductor_awg':10,
        'deep.selected_option':'awg10','deep.port_rows':1,'deep.route_count':1,
        'deep.failure_selector':'example failure','deep.failure_reference_counts':[1,0,0],
        'deep.refined_cut_m':12,'deep.refined_shed_fiber_m':3,'deep.closet_fiber_m':4,
        'deep.voltage_reference_rows':[['S',22]],'deep.voltage_source_v':24.0,
        'deep.voltage_pse_drop_v':0.0,'deep.voltage_temperature_c':20,'deep.voltage_camera_w':0,
        'deep.feeder_scenario_count':1,'deep.failure_scenario_count':1,'deep.radio_count':1,
        'deep.radio_rows':1,'deep.proposed_radio_mapping':{'F':'N'},'deep.placement_count':1,
        'deep.allowed_switch_ids':['S','T'],'deep.review_figure_pairs':1,'deep.dc_count':1})
    producer=b'# Fictional source identity, never executed.\n'
    files['source/example-producer.py']=producer
    sources={'source/example-producer.py':sha(producer)}
    electrical={'switch_id':'S','source_voltage_v':24,'pse_drop_scenario_v':0,
        'conductor_temperature_c':20,'camera_pse_scenario_w':0,'pse_voltage_v':22,
        'input_voltage_v':22,'input_current_a':1,'battery_power_w':24,'input_power_w':22,
        'feeder_loss_w':2,'loop_ohm':2,'own_power_scenario_w':0,'known_pse_w':22,
        'full_budget_status':'incomplete','option_id':'awg10'}
    power={'source_sha256':sources,'scenarios':[electrical],'sensitivity':[],
           'conductor_comparison':[],'geometry_comparison':[],'corridor_scenarios':[],
           'conversion_comparison':[]}
    feeders={'source_sha256':sources,'selected_option':'awg10','scenarios':[electrical],
             'sensitivity':[],'open_parallel_branch':[],'reference':[]}
    geometry={'source_sha256':{},'dense_wall_search':{'continuous_model_bounds':{'cut_lower_bound_m':12}}}
    failure={'root':'S','failure':'example failure','shed_reachable_ids':['N'],
        'attachment_unavailable_ids':[],'powered_switch_group_isolated_from_shed_ids':[],
        'shed_reachable_count':1,'shed_reachable_garage_count':0,'shed_reachable_camera_count':0}
    network={'source_sha256':{},'failure_domains':[failure]}
    row=dict(json.loads(files['data/results.json'])['cables'][0]);row['cut_m']=12
    selected={'entry_switch_id':'S','shed_uplink':{'entry_switch_id':'S'},'total_fiber_cut_m':5,
        'shed_fiber_cut_m':2,'inter_switch_fiber_cut_m':3,'cables':[row],
        'switches':[{'rj45_used':1,'sfp_plus_used':1},{'rj45_used':0,'sfp_plus_used':2}],
        'dc_feeders':[{'one_way_design_m':n,'conductor_awg':10,'conductors_per_polarity':1} for n in (2,3)],
        'endpoint_assignment':{'N':'S'}}
    decision={'source_sha256':{},'selected':selected,'topology':{'house_root':'S','shed_house_optical_cables':1},
        'power_decision':{'selected_conductor_awg':10,'live_parallel_awg10_approved':False},
        'refined_comparison':{'cut_m':12,'materials':{'shed_fiber_cut_m':3}},
        'closet_comparison':{'entry_switch_id':'S','total_fiber_cut_m':4}}
    radio={'access_points':[{'ap_name':'F','design_endpoint_id':None,
        'radio24':{'primary_channel':1},'radio5':{'primary_channel':36,'bonded_20mhz_channels':[36,40]}}]}
    placement={'source_sha256':{},'selected':{'assignment':{'F':'N'}},'search':{'assignments':1},
        'candidates':[{'assignment':{'F':'N'}}],'checks':{'example':True},
        'selected_room_schedule':[{'ap':'F','endpoint':'N','xyz_m':[4,2,5],
                                  'channel_24':1,'primary_5':36,'bonded_5_channels':[36,40]}]}
    models={'data/deep-power-analysis.json':power,'data/feeder-options.json':feeders,
        'data/deep-route-analysis.json':geometry,'data/deep-network-review.json':network,
        'data/final-decision.json':decision,'source/mist-radio-snapshot.json':radio,
        'data/mist-placement-analysis.json':placement}
    files.update({n:encode(v) for n,v in models.items()})
    files['exports/mist-radio-verification.json']=encode({'source_sha256':sha(files['source/mist-radio-snapshot.json']),
        'proposed_mapping':{'F':'N'},'placement_analysis_sha256':sha(files['data/mist-placement-analysis.json'])})
    files.update({'exports/final-port-schedule.csv':b'endpoint,switch,port\nN,S,1\n',
        'exports/final-routes-3d.dxf':b'\nPOLYLINE\n$INSUNITS\n70\n6',
        'exports/mist-radio-schedule.csv':b'radio\nF\n',
        'exports/mist-placement-candidates.csv':b'id\nexample\n'})
    embedded={'decision':decision,'power':[electrical],'failures':[failure],'radio_snapshot':radio,
              'radio_placement':placement,'schedule':[{'cut':12}]}
    js='const DATA='+json.dumps(embedded)+';'
    files['atlas.html']=(js+'<tbody id="mistPlacementRows"><tr></tr></tbody>Proposed room assignment; not an observed mapping').encode()
    files['house-fiber-atlas.canvas.tsx']=js.encode()
    files['explicit-companion.canvas.tsx']=js.encode()
    for n in ['radio-figures/22-mist-radio-snapshot','radio-figures/23-mist-placement-analysis','review-figures/example']:
        files[n+'.svg']=files['figures/example.svg'];files[n+'.png']=files['figures/example.png']
    return {'source/example-producer.py':'source/example-producer.py'}


def make(output):
    output=Path(output).absolute();files,expected=dataset();sha=lambda b:hashlib.sha256(b).hexdigest()
    attestation_roles=add_deep(files,expected)
    files['expected.json']=encode(expected)
    roles={n:{'path':str(output/n),'sha256':sha(b)} for n,b in files.items() if n!='expected.json'}
    directories={'figures':['figures/example.svg','figures/example.png'],'review-figures':['review-figures/example.svg','review-figures/example.png'],'thermal-figures':[]}
    m={'schema':'house-fiber-atlas.legacy-verifier-inputs.v1','mode':'current-baseline','files':roles,
       'directories':directories,'context':{'path':str(output/'expected.json'),'sha256':sha(files['expected.json'])},'attestation_roles':attestation_roles}
    a={'schema':'house-fiber-atlas.legacy-verifier-approval.v1','mode':'current-baseline',
       'file_sha256':{n:r['sha256'] for n,r in roles.items()},'directories':directories,
       'context_sha256':sha(files['expected.json']),'attestation_roles':attestation_roles}
    files.update({'inputs.json':encode(m),'approval.json':encode(a)})
    write_bundle(output,files,files)
    return output/'inputs.json',sha(files['inputs.json']),output/'approval.json',sha(files['approval.json'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();print(json.dumps([str(x) for x in make(args.output)]))
