"""Potable mains-driven attic preheat: no tank, no HX, no pump.

Steady flowing-water scenarios only. A warm standby slug is a separate finite
inventory bound, not added to the steady case as if it were a transient solution.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
from analyze_attic_hydronics import collector, section_head, volume_l, RHO, CP, G

R=Path(__file__).resolve().parents[1]
COMMON_M=20.0  # Rounded planning model; surveyed-equivalent route remains unmeasured.

def scenario(length, air, coefficient, flow):
    thermal=collector('3/4',length,coefficient,flow,air,20)
    branch=section_head('3/4',length/2,flow/2,10)
    common=section_head('3/4',COMMON_M,flow,10)
    head=branch['head_m']+common['head_m']
    duration_h=150/flow/60
    heat=thermal['heat_w']*duration_h/1000
    return {
        'active_length_m':length,'parallel_branches':2,'common_total_m':COMMON_M,
        'attic_effective_c':air,'external_h_w_m2k':coefficient,
        'cold_inlet_c':20,'total_potable_flow_lpm':flow,
        'steady_outlet_c':thermal['outlet_c'],'steady_heat_w':thermal['heat_w'],
        'assumed_draw_l':150,'draw_duration_h':duration_h,
        'steady_useful_heat_kwh':heat,
        'avoided_hpwh_electric_kwh_at_cop3':heat/3,
        'circulation_pump_kwh':0,
        'control_energy_kwh':None,
        'active_pipe_water_l':volume_l('3/4',length),
        'total_added_pipe_water_l':volume_l('3/4',length+COMMON_M),
        'pipe_and_assumed_local_head_m':head,
        'pipe_and_assumed_local_loss_kpa':head*RHO*G/1000,
        'pipe_and_assumed_local_loss_psi':head*RHO*G/6894.757293168,
        'branch_velocity_m_s':branch['velocity_m_s'],'branch_re':branch['re'],
        'common_velocity_m_s':common['velocity_m_s'],'common_re':common['re'],
        'nominal_one_inventory_passage_min':volume_l('3/4',length+COMMON_M)/flow,
    }

def main():
    cases=[scenario(length,air,h,q) for length in [25,50,100,200]
           for air in [35,45,55] for h in [3,6,10] for q in [4,8,12]]
    ref=scenario(100,45,6,8)
    selected=[scenario(100,45,6,q) for q in [4,8,12]]
    for c in cases:
        assert c['cold_inlet_c']<c['steady_outlet_c']<c['attic_effective_c']
        direct_heat=RHO*(150/1000)*CP*(c['steady_outlet_c']-20)/3.6e6
        assert math.isclose(direct_heat,c['steady_useful_heat_kwh'],rel_tol=1e-12)
        assert c['pipe_and_assumed_local_loss_kpa']>0
    assert all(a['steady_outlet_c']>b['steady_outlet_c'] for a,b in zip(selected,selected[1:]))
    assert all(a['pipe_and_assumed_local_loss_kpa']<b['pipe_and_assumed_local_loss_kpa'] for a,b in zip(selected,selected[1:]))
    out={
        'schema':'house-fiber-atlas.direct-potable-preheat.v1','as_of':'2026-10-15',
        'status':'Owner-selected topology; physical installation and potable compatibility not established',
        'flow_path':['cold mains','insulated up-riser','two parallel potable PEX attic branches',
                     'insulated preheated down-riser','approved inlet-temperature arrangement','original Rheem cold inlet'],
        'dedicated_storage_l':0,'heat_exchanger_count':0,'circulation_pump_count':0,
        'flow_driver':'Water-main pressure during domestic draw',
        'owner_water_use_context':json.loads((R/'source/thermal-design-constraints.json').read_text())['owner_water_use_context'],
        'geometry_note':'100 m active reference plus 20 m rounded common pipe; drawn pair is approximately 19.755 m and unmeasured.',
        'assumptions':{
            'nominal_tube_in':'3/4 CTS','tube_potable_listing_verified':False,
            'common_pipe_m':COMMON_M,'branch_local_k':10,'common_local_k':10,
            'water_properties':'Representative 40 C water from the prior model; real cold-water pressure loss can differ.',
            'steady_boundary':'Uniform effective air/radiant surroundings; inlet 20 C; no actual weather or draw history.',
            'heat_transfer':'Same conservative laminar internal-film assumption as earlier model; h outside is unmeasured.',
            'hydraulic_exclusions':['supply-pressure variation','Rheem','water meter','backflow devices','strainers','temperature-control valves','real fittings and manifold data'],
            'electricity':'Avoided HPWH electricity at marginal COP, not net household savings; no circulation pump. Any control power, flushing water/energy and upstream pumping are unquantified.'},
        'reference':ref,'reference_flow_comparison':selected,'scenarios':cases,
        'standby':{
            'warm_collector_water_l':volume_l('3/4',100),
            'common_pipe_water_l':volume_l('3/4',COMMON_M),
            'all_added_potable_water_l':volume_l('3/4',120),
            'ideal_active_pipe_energy_above_20c_at_45c_kwh':volume_l('3/4',100)/1000*RHO*CP*25/3.6e6,
            'limitation':'Finite ideal initial inventory only. Outlet peak, mixing, wall storage, transport, losses and actual hygiene control are not modeled; do not add this bound to a steady curve as a validated draw yield.',
            'hygiene':'Owner reports frequent normal water use. Pipe length and volume alone do not establish stagnation. Assess actual inlet-branch turnover and attic temperature, with separate absence/bypass behavior. The downstream hot tank does not treat the HydroBoost cold mixing branch.'},
        'open_items':['Exact potable-rated pipe/fittings and temperature/pressure ratings',
                      'Rheem accepted preheated-inlet range and HydroBoost arrangement',
                      'Confirm inlet-branch turnover and temperature under owner-reported frequent use; define extended absence, bypass and return-to-service behavior',
                      'Temperature-limiting/bypass behavior without abandoned warm dead legs or trapped unrelieved heated water',
                      'Actual mains pressure and fixture duty after all components'],
        'sources':[
            {'title':'Rheem AP22654 Rev01, common cold inlet and HydroBoost','url':'https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf'},
            {'title':'CDC Monitoring Building Water','url':'https://www.cdc.gov/control-legionella/php/guidance/monitor-water-guidance.html'},
            {'title':'Uponor PEX installation guide, dimensions and potable installation','url':'https://www.uponor.com/getmedia/b88822e9-e713-432b-a495-d54bab71a37c/pex-piping-installguide-1223pdf?sitename=USA'}],
        'source_sha256':{p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in
                        ['scripts/analyze_attic_hydronics.py','scripts/numerical/hydronics.py','source/thermal-design-constraints.json']},
        'validation':{'temperature_bounds':'passed','heat_balance':'passed','pressure_monotonicity':'passed','scenario_count':len(cases)}
    }
    (R/'data/direct-potable-preheat.json').write_text(json.dumps(out,indent=2)+'\n')
    with (R/'exports/direct-potable-preheat.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(cases[0]),lineterminator='\n');w.writeheader();w.writerows(cases)
    print(json.dumps({'cases':len(cases),'reference':ref},indent=2))

if __name__=='__main__':main()
