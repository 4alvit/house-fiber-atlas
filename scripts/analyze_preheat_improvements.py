"""Compare direct-potable collectors with an explicit transient screening model.

Two temperatures per cell: water and PEX wall. Upwind finite-volume advection
followed by exact local two-node heat exchange. Equal branches are aggregated;
this assumes equal flow, not a balancing guarantee. No buffer, HX, pump or valve
control is introduced. Synthetic days are examples, not measured forecasts.
"""
from pathlib import Path
import csv, hashlib, json, math
import numpy as np
from analyze_attic_hydronics import PIPES, RHO, CP, KW, KPEX, G, collector, section_head, volume_l

R=Path(__file__).resolve().parents[1]
DAY=86400.0
DESIGNS=[
 {'id':'base','name':'Baseline: 2 × 50 m, ¾ in','size':'3/4','length_m':100,'branches':2,'h':6,'common_insulation_m':.013,'role':'Existing geometric reference'},
 {'id':'compact','name':'Compact pilot: 2 × 25 m, ¾ in','size':'3/4','length_m':50,'branches':2,'h':6,'common_insulation_m':.013,'role':'Less material and volume; baseline for surface trial'},
 {'id':'split','name':'Shorter branches: 4 × 25 m, ¾ in','size':'3/4','length_m':100,'branches':4,'h':6,'common_insulation_m':.013,'role':'Lower branch pressure loss; more manifold ports'},
 {'id':'slim','name':'Lower volume: 4 × 25 m, ½ in','size':'1/2','length_m':100,'branches':4,'h':6,'common_insulation_m':.013,'role':'Lower water volume but less external area and heat'},
 {'id':'slim140','name':'Similar area: 4 × 35 m, ½ in','size':'1/2','length_m':140,'branches':4,'h':6,'common_insulation_m':.013,'role':'Similar bare-tube area; more tube and connections'},
 {'id':'surface','name':'Surface target: 2 × 25 m, ¾ in','size':'3/4','length_m':50,'branches':2,'h':12,'common_insulation_m':.013,'role':'Hypothetical doubled effective external coefficient, NOT a proven plate product'},
 {'id':'bare_risers','name':'Baseline with uninsulated risers','size':'3/4','length_m':100,'branches':2,'h':6,'common_insulation_m':0,'role':'Riser insulation sensitivity only'},
]
SCHEDULES=[
 {'id':'distributed','name':'Four draws: 07 / 12 / 18 / 21','draws':[[7,30],[12,30],[18,60],[21,30]]},
 {'id':'sun','name':'One 150 L draw at 14:00','draws':[[14,150]]},
 {'id':'evening','name':'One 150 L draw at 20:00','draws':[[20,150]]},
 {'id':'morning','name':'One 150 L draw at 07:00','draws':[[7,150]]},
]


def zone(size,length,branches,h,insulation,dx):
    pipe=PIPES[size];di,do=pipe['id_m'],pipe['od_m']
    # Same aggregate grid for thermally equivalent equal-branch layouts.
    # Individual branch cell length is aggregate_length / branches.
    n=math.ceil(length/dx)
    aggregate_length=length/n
    area_w=math.pi*di**2/4;area_p=math.pi*(do**2-di**2)/4
    cw=RHO*CP*area_w*aggregate_length
    # Declared representative properties; sensitivity, not selected pipe data.
    cp=940*2300*area_p*aggregate_length
    ri=1/(3.66*KW/di*math.pi*di)
    rw=math.log(do/di)/(2*math.pi*KPEX)
    outer=do+2*insulation
    re=1/(h*math.pi*outer)
    if insulation:re+=math.log(outer/do)/(2*math.pi*.035)
    gi=aggregate_length/(ri+rw/2);go=aggregate_length/(re+rw/2)
    M=np.array([[-gi/cw,gi/cw],[gi/cp,-(gi+go)/cp]])
    eigen,basis=np.linalg.eig(M)
    eigen=np.real_if_close(eigen);basis=np.real_if_close(basis)
    assert not np.iscomplexobj(eigen) and not np.iscomplexobj(basis)
    return {'n':n,'cw':cw,'cp':cp,'eigen':eigen,'basis':basis,'inv':np.linalg.inv(basis)}


def attic(t,peak):
    hour=(t%DAY)/3600
    if 6<hour<22:return 18+(peak-18)*math.sin(math.pi*(hour-6)/16)**2
    return 18.0


def simulate(d,schedule,peak=45,dx=2.0,step_scale=1.0,trace=True):
    zones=[zone('3/4',10,1,6,d['common_insulation_m'],dx),
           zone(d['size'],d['length_m'],d['branches'],d['h'],0,dx),
           zone('3/4',10,1,6,d['common_insulation_m'],dx)]
    cursor=0
    for z in zones:z['slice']=slice(cursor,cursor+z['n']);cursor+=z['n']
    cw=np.concatenate([np.full(z['n'],z['cw']) for z in zones])
    cp=np.concatenate([np.full(z['n'],z['cp']) for z in zones])
    water=np.full(cursor,20.0);wall=water.copy()
    cache={}
    def energy():return float(np.dot(cw,water-20)+np.dot(cp,wall-20))
    def exchange(z,dt,ambient):
        key=(id(z),round(dt,9))
        if key not in cache:cache[key]=(z['basis']*np.exp(z['eigen']*dt))@z['inv']
        sl=z['slice'];a=water[sl]-ambient;b=wall[sl]-ambient;M=cache[key]
        water[sl]=ambient+M[0,0]*a+M[0,1]*b
        wall[sl]=ambient+M[1,0]*a+M[1,1]*b
    periods=[]
    for day in range(3):
        for hour,litres in schedule['draws']:
            start=day*DAY+hour*3600;periods.append((start,start+litres/8*60))
    edges=sorted(set([0.,DAY,2*DAY,3*DAY]+[x for period in periods for x in period]))
    total_delivered=total_env=0.0;volume=peak_out=0.0
    positive=negative=0.0;third_start=None;daily=[];drawtrace=[]
    t=0.0;nextsample=2*DAY
    for left,right in zip(edges,edges[1:]):
        assert abs(t-left)<1e-5
        flowing=any(a<=left+.001<b for a,b in periods)
        cap=RHO*CP*8/60000 if flowing else 0
        maxdt=min(1.0*step_scale,.45*float(cw.min())/cap) if flowing else 60*step_scale
        while t<right-1e-7:
            if abs(t-2*DAY)<1e-6:third_start=energy()
            dt=min(maxdt,right-t)
            ambient=attic(t+dt/2,peak)
            out=float(water[-1])
            before=energy()
            if flowing:
                prior=np.concatenate(([20.0],water[:-1]))
                water+=dt*cap*(prior-water)/cw
            after_adv=energy()
            exchange(zones[0],dt,23);exchange(zones[1],dt,ambient);exchange(zones[2],dt,23)
            env=energy()-after_adv
            delivered=cap*(out-20)*dt
            assert abs((after_adv-before)+delivered)<1e-5
            if t>=2*DAY-1e-6:
                total_delivered+=delivered;total_env+=env
                positive+=max(0,delivered);negative+=min(0,delivered)
                if flowing:
                    volume+=8/60*dt;peak_out=max(peak_out,out)
                    if trace and (not drawtrace or volume-drawtrace[-1]['cumulative_l']>=.99):
                        drawtrace.append({'cumulative_l':round(volume,4),'hour':round((t-2*DAY)/3600,5),'outlet_c':out})
                if trace and t>=nextsample-1e-5:
                    daily.append({'hour':(t-2*DAY)/3600,'attic_c':ambient,'collector_mean_water_c':float(water[zones[1]['slice']].mean()),'outlet_pipe_water_c':float(water[-1]),'delivered_heat_kwh':total_delivered/3.6e6})
                    nextsample+=600
            t+=dt
    residual=third_start+total_env-total_delivered-energy()
    assert abs(residual)<1e-4
    assert abs(volume-150)<1e-6
    return {'design_id':d['id'],'schedule_id':schedule['id'],'attic_peak_c':peak,
            'inlet_volume_l':volume,'delivered_signed_heat_kwh':total_delivered/3.6e6,
            'positive_heat_kwh':positive/3.6e6,'negative_heat_kwh':negative/3.6e6,
            'avoided_heater_electric_kwh_cop3':total_delivered/3.6e6/3,
            'draw_volume_weighted_outlet_c':20+total_delivered/(RHO*.150*CP),
            'peak_draw_outlet_c':peak_out,'environment_heat_kwh':total_env/3.6e6,
            'storage_change_kwh':(energy()-third_start)/3.6e6,'energy_residual_j':residual,
            'time_trace':daily,'draw_trace':drawtrace}


def steady(d,q):
    c=collector(d['size'],d['length_m'],d['h'],q,45,20)
    b=section_head(d['size'],d['length_m']/d['branches'],q/d['branches'],10,.001002/.000653)
    common=section_head('3/4',20,q,10,.001002/.000653)
    return {'design_id':d['id'],'flow_lpm':q,'steady_outlet_c':c['outlet_c'],'steady_heat_w':c['heat_w'],
            'ua_w_k':c['ua_w_k'],'external_resistance_fraction':c['external_resistance_fraction'],
            'total_water_l':volume_l(d['size'],d['length_m'])+volume_l('3/4',20),
            'active_tube_area_m2':c['surface_area_m2'],
            'pressure_20c_viscosity_kpa':(b['head_m']+common['head_m'])*RHO*G/1000,
            'pressure_20c_viscosity_psi':(b['head_m']+common['head_m'])*RHO*G/6894.757293168}


def main():
    cases=[simulate(d,s,p) for d in DESIGNS for s in SCHEDULES for p in [35,45,55]]
    for c in cases:
        assert 18-1e-8<=c['draw_volume_weighted_outlet_c']<=max(23,c['attic_peak_c'])+1e-8
        assert all(18-1e-8<=p['outlet_c']<=max(23,c['attic_peak_c'])+1e-8 for p in c['draw_trace'])
    ref=next(c for c in cases if (c['design_id'],c['schedule_id'],c['attic_peak_c'])==('base','distributed',45))
    fine=simulate(DESIGNS[0],SCHEDULES[0],45,dx=1,step_scale=.5,trace=False)
    diff=abs(fine['delivered_signed_heat_kwh']-ref['delivered_signed_heat_kwh'])
    assert diff<.025,('grid sensitivity exceeds 0.025 kWh',diff)
    steady_cases=[steady(d,q) for d in DESIGNS for q in [4,8,12]]
    out={'schema':'house-fiber-atlas.preheat-improvements.v1','as_of':'2026-10-15',
         'status':'Synthetic engineering comparison; no component approval, savings forecast or field validation',
         'designs':DESIGNS,'schedules':SCHEDULES,'steady':steady_cases,'transient':cases,
         'assumptions':{
             'flow_lpm_during_draw':8,'total_inlet_water_l_per_day':150,'inlet_c':20,'common_environment_c':23,
             'attic_profile':'18 C overnight; 18 + (peak-18)*sin(pi*(hour-6)/16)^2 from 06:00 to 22:00; peak at 14:00.',
             'report_day':'Third repeated synthetic day after two warm-up days; not claimed exact periodic equilibrium.',
             'pex_density_kg_m3':940,'pex_specific_heat_j_kgk':2300,'wall_properties_status':'Representative assumed values, not selected product data; baseline water properties retained.',
             'common_pipe':'Two 10 m 3/4-in pipes; 13 mm insulation k=0.035 W/mK except bare-riser sensitivity.',
             'external_h':'Combined effective convection/radiation at one effective source temperature. h12 changes conductance only; no added plate mass, contact or fin-efficiency model. It is a sensitivity target, not a measured fin/plate gain.',
             'hydraulics':'Same reference density with water viscosity at 20 C. Assumed K10 each branch/common path; actual valves/manifolds/meter/heater excluded.',
             'limitations':['Equal branch flow assumed','No automatic bypass or inlet limiting valve simulated','No heater tank, HydroBoost mixing ratio or thermostat simulation','Same 150 L inlet volume, not necessarily equal household mixed-hot-water service','No condensation, structural, freeze or product-certification model','No household-cooling or fan-energy credit','Actual roof/air temperature, draw timing and material thermal properties are unmeasured']},
         'numerics':{'method':'Explicit conservative upwind advection + exact local two-node water/wall heat exchange','max_cell_aggregate_length_m':2,'flow_dt_s':1,'standby_dt_s':60,'max_advection_cfl':.45,
                     'refinement_check':'Baseline distributed/45 C, 1 m cells and half time steps','heat_change_kwh_on_refinement':diff,
                     'heat_change_fraction':diff/max(abs(ref['delivered_signed_heat_kwh']),1e-12),
                     'peak_outlet_change_c_on_refinement':abs(fine['peak_draw_outlet_c']-ref['peak_draw_outlet_c']),
                     'max_energy_residual_j':max(abs(c['energy_residual_j']) for c in cases)},
         'source_sha256':{p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ['scripts/analyze_attic_hydronics.py','scripts/numerical/hydronics.py','scripts/analyze_preheat_improvements.py','source/thermal-design-constraints.json']}}
    (R/'data/preheat-improvements.json').write_text(json.dumps(out,indent=2)+'\n')
    for name,rows in [('preheat-design-comparison',steady_cases),('preheat-transient-comparison',[{k:v for k,v in c.items() if k not in ['time_trace','draw_trace']} for c in cases])]:
        with (R/f'exports/{name}.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(json.dumps({'transient_cases':len(cases),'steady_cases':len(steady_cases),'reference_heat_kwh':ref['delivered_signed_heat_kwh'],'reference_peak_c':ref['peak_draw_outlet_c'],'refinement_heat_difference_kwh':diff,'max_energy_residual_j':out['numerics']['max_energy_residual_j']},indent=2))

if __name__=='__main__':main()
