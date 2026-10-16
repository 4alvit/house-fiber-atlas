"""Owner-selected AWG10 revision; parallel copper is a comparison, not a wiring approval.

Keep the original AWG12 audit immutable. Common terminal/contact resistance is
not halved in the ideal parallel comparison. All unknown loads stay unknown.
"""
import csv
import hashlib
import itertools
import json
from pathlib import Path

from deep_power_analysis import evaluate, upper_bound

from routing_inputs import run


def build(root, context, approved):
    R = root


    def main():
        baseline = json.loads((R / 'data/deep-power-analysis.json').read_text())
        options = context['conductor_options']
        def calc(option, switch, **kwargs):
            kwargs.setdefault('source', context['source_reference_v'])
            return dict(option_id=option['id'], **evaluate(switch,
                r_factor=option['ohms_per_1000ft']/1.662/option['parallel_count'], **kwargs))

        grid = [calc(o, s, source=v, temperature=t, camera=c, drop=d)
                for o, v, t, c, d, s in itertools.product(options, [context['source_reference_v'],54,context['source_upper_v']], [25,60,75],
                    [5,10,15.4], [0,.25,.5,1], baseline['switches'])]
        reference = [r for r in grid if r['source_voltage_v']==context['source_reference_v'] and r['conductor_temperature_c']==60
                     and r['camera_pse_scenario_w']==10 and r['pse_drop_scenario_v'] in [.5,1]]
        capacities = []
        for o, s in itertools.product(options, baseline['switches']):
            capacities.append(dict(option_id=o['id'], switch_id=s['id'],
                max_pse_drop_v=upper_bound(lambda d:calc(o,s,drop=d)['conditional_pass'],5),
                uniform_camera_ceiling_at_drop_0_5_w=upper_bound(lambda c:calc(o,s,drop=.5,camera=c)['conditional_pass'],40),
                full_budget_status='incomplete'))
        sensitivity = []
        for o, s, (name, args) in itertools.product([options[context['selected_option_index']],options[context['parallel_option_index']]], baseline['switches'], [
                ('reference',{}), ('contacts_0_05',{'contacts':.05}),
                ('length_plus10pct',{'length_factor':1.1}),
                ('combined_hot_long_contacts',{'temperature':75,'length_factor':1.1,'contacts':.05}),
                ('corridor_each3W',{'extras':{context['corridor_e07']:3,context['corridor_e08']:3,context['corridor_e09']:3}})]):
            sensitivity.append(dict(case=name, **calc(o,s,drop=.5,**args)))
        # Both healthy branches assumed identical. A branch opening returns the
        # complete load to the remaining AWG10 pair, not half the previous current.
        open_branch = [dict(case='one_parallel_branch_open', healthy_parallel_option=context['parallel_option'],
                           surviving_option=context['selected_option'], **calc(options[context['selected_option_index']],s,drop=d))
                       for s,d in itertools.product(baseline['switches'],[.5,1])]
        data = dict(schema='house-fiber-atlas.feeder-options.v1', date='2026-10-15',
            source_sha256={n:hashlib.sha256((R/n).read_bytes()).hexdigest() for n in
                          ['data/deep-power-analysis.json','scripts/deep_power_analysis.py','scripts/calculate_feeder_options.py']},
            owner_decision=context['narrative_55_23'],
            selected_option=context['selected_option'], installation_status='Conductor selected; full load, termination and protection design pending.',
            options=options, scenarios=grid, reference=reference, capacities=capacities,
            sensitivity=sensitivity, open_parallel_branch=open_branch,
            material=context['material_quantities'],
            assumptions=context['scenario_assumptions'],
            parallel_status='Electrical sensitivity only. No finding that this PoE power feeder qualifies for the smaller-than-1/0 AWG parallel-conductor exception. No current-rating uplift assigned.',
            suggested_duplicate_use='Optional spare independent cable per switch, disconnected and insulated at both ends; manual replacement only. No live parallel or automatic redundancy assumed.',
            sources=[dict(id='southwire_reference',url='https://cabletechsupport.southwire.com/en/tile/42/spec/10028/?country=US',
                          claim='DC resistance at 25 C: AWG10 1.040 ohm/1000ft. NM-B dry locations only; actual available cable not identified.'),
                     dict(id='mikrotik_manual',url='https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P',
                          claim='HV/LV are different supply ranges, not duplicate HV inputs.'),
                     dict(id='nfpa_parallel_record',url='https://docinfofiles.nfpa.org/files/AboutTheCodes/70/70_A2022_NEC_P06_SD_MeetingAgenda_10_21.pdf',
                          claim='Official NEC development record for 310.10(G): general 1/0 minimum and limited smaller-conductor exceptions. Not proof of locally adopted rules.')])
        (R/'data/feeder-options.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        for name, rows in [('scenarios',grid),('reference',reference),('capacities',capacities),
                           ('sensitivity',sensitivity),('branch-open',open_branch)]:
            with (R/f'exports/feeder-{name}.csv').open('w',newline='') as f:
                flat=[{k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v
                       for k,v in row.items()} for row in rows]
                writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in flat for k in row)),lineterminator='\n')
                writer.writeheader();writer.writerows(flat)
        print(json.dumps({'scenarios':len(grid),'reference':[{
            k:r[k] for k in ['option_id','switch_id','pse_drop_scenario_v','pse_voltage_v','feeder_loss_w','battery_power_w']}
            for r in reference],'capacities':capacities},ensure_ascii=False,indent=2))
    main()


if __name__ == '__main__':
    run('calculate_feeder_options', build)
