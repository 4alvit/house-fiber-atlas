"""Screen extra 3/4-inch branches; preserve the prior comparison as a reference."""
from pathlib import Path
import csv
import hashlib
import json
import math
from analyze_preheat_improvements import simulate, steady, SCHEDULES
from analyze_attic_hydronics import volume_l, PIPES

R = Path(__file__).resolve().parents[1]
DESIGNS = [
    dict(id='two50', name='2 × 50 m', branches=2, length_m=100),
    dict(id='four25', name='4 × 25 m — same total pipe', branches=4, length_m=100),
    dict(id='four50', name='4 × 50 m — proposed expansion', branches=4, length_m=200),
    dict(id='six50', name='6 × 50 m — sensitivity only', branches=6, length_m=300),
    dict(id='eight50', name='8 × 50 m — sensitivity only', branches=8, length_m=400),
]
for d in DESIGNS:
    d.update(size='3/4', h=6, common_insulation_m=.013)


def warm_volume(trace, threshold=30):
    """Piecewise-linear integration over ~1 L samples, not a precise front solver."""
    points = [(0, trace[0]['outlet_c'])]
    points += [(p['cumulative_l'], p['outlet_c']) for p in trace]
    points.append((150, trace[-1]['outlet_c']))
    total = 0.0
    for (a, ta), (b, tb) in zip(points, points[1:]):
        if min(ta, tb) >= threshold:
            total += b-a
        elif max(ta, tb) > threshold:
            total += (b-a)*(max(ta, tb)-threshold)/abs(tb-ta)
    return total


def main():
    schedules = [s for s in SCHEDULES if s['id'] != 'morning']
    cases = []
    for d in DESIGNS:
        for schedule in schedules:
            for peak in [35, 45, 55]:
                c = simulate(d, schedule, peak)
                c['approx_litres_at_or_above_30c'] = warm_volume(c['draw_trace'])
                c['approx_draw_minutes_at_or_above_30c'] = c['approx_litres_at_or_above_30c']/8
                cases.append(c)
    rows = []
    for d in DESIGNS:
        for q in [4, 8, 12]:
            row = steady(d, q)
            row.update(branches=d['branches'], active_length_m=d['length_m'],
                       branch_length_m=d['length_m']/d['branches'], branch_flow_lpm=q/d['branches'],
                       active_water_l=volume_l('3/4', d['length_m']),
                       nominal_active_displacement_min=volume_l('3/4', d['length_m'])/q,
                       active_layout_area_m2_at_100mm=d['length_m']*.1,
                       active_layout_area_m2_at_150mm=d['length_m']*.15)
            di, do = PIPES['3/4']['id_m'], PIPES['3/4']['od_m']
            row['active_pex_mass_kg_assumed'] = math.pi/4*(do*do-di*di)*d['length_m']*940
            rows.append(row)
    ref = next(c for c in cases if (c['design_id'],c['schedule_id'],c['attic_peak_c']) == ('four50','sun',45))
    fine = simulate(DESIGNS[2], next(s for s in schedules if s['id']=='sun'),45,dx=1,step_scale=.5)
    refinement = dict(heat_delta_kwh=abs(fine['delivered_signed_heat_kwh']-ref['delivered_signed_heat_kwh']),
                      warm_volume_delta_l=abs(warm_volume(fine['draw_trace'])-ref['approx_litres_at_or_above_30c']))
    for schedule in schedules:
        for peak in [35,45,55]:
            a,b = [next(c for c in cases if (c['design_id'],c['schedule_id'],c['attic_peak_c'])==(i,schedule['id'],peak)) for i in ['two50','four25']]
            assert abs(a['delivered_signed_heat_kwh']-b['delivered_signed_heat_kwh'])<1e-10
    assert max(abs(c['energy_residual_j']) for c in cases)<1e-4
    assert refinement['heat_delta_kwh']/ref['delivered_signed_heat_kwh']<.01
    out = dict(as_of='2026-10-15', designs=DESIGNS, schedules=schedules, steady=rows, transient=cases,
        assumptions=dict(inlet_c=20, flow_lpm_during_draw=8, inlet_l_per_day=150,
          external_h_w_m2k=6, common_pipe_m=20, common_environment_c=23,
          source_profile='18°C overnight; selected peak at 14:00; 18°C at 22:00; prescribed unlimited effective heat source.',
          balance='Identical branches with equal flow. Actual tees, valves, header geometry, pressure and balance are not specified by this model.',
          timing='30°C is a comparison threshold, not a hot-water setpoint or health limit. Durations count flow time, not time between draws; threshold volumes are interpolated from roughly 1 L samples.',
          storage='Additional pipe adds both water volume and collection area. At fixed diameter, the approximate passive heating/cooling time constant does not improve merely by adding length.',
          layout='Length × spacing is a screening footprint only: headers, curves, access, roof structure and RF clearance need extra space.',
          scope='No separate tank, heat exchanger or pump. Factory Rheem assembly unchanged. Inlet acceptance and protection remain unresolved.'),
        refinement=refinement,
        source_sha256={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ['scripts/analyze_parallel_preheat.py','scripts/analyze_preheat_improvements.py','scripts/analyze_attic_hydronics.py','scripts/numerical/hydronics.py']})
    (R/'data/parallel-preheat-expansion.json').write_text(json.dumps(out,indent=2)+'\n')
    with (R/'exports/parallel-preheat-expansion.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(json.dumps(dict(refinement=refinement, comparison=[dict(name=d['name'],steady=next(r for r in rows if r['design_id']==d['id'] and r['flow_lpm']==8),sun=next({k:v for k,v in c.items() if k not in ['draw_trace','time_trace']} for c in cases if (c['design_id'],c['schedule_id'],c['attic_peak_c'])==(d['id'],'sun',45))) for d in DESIGNS]),indent=2))

if __name__=='__main__':
    main()
