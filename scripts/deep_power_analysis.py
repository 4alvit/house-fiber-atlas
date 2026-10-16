"""Independent static power audit; no imports from the earlier calculators.

PSE drop is a hypothetical pass-through voltage drop, not an efficiency tax.
Its heat is explicitly included in feeder current. Unknown loads stay unknown.
"""
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path


def bracket_root(function, low, high):
    """Bisection for an increasing function whose endpoints bracket zero."""
    assert function(low) <= 1e-10 and function(high) >= -1e-10
    for _ in range(72):
        middle = (low + high) / 2
        if function(middle) > 0:
            high = middle
        else:
            low = middle
    return (low + high) / 2


def circuit(source, resistance, own, pse, drop):
    """High-voltage steady-state root of Vs=V+R*(own/V+pse/(V-drop))."""
    assert source > drop >= 0 and resistance >= 0 and own >= 0 and pse >= 0
    if resistance == 0:
        voltage = source
    else:
        def derivative(v):
            return 1 - resistance * (own / v**2 + pse / (v - drop)**2)
        if derivative(source) <= 0:
            return {'solution_exists': False}
        minimum = bracket_root(derivative, drop + 1e-9, source)
        def balance(v):
            return v + resistance * (own/v + pse/(v-drop)) - source
        if balance(minimum) > 0:
            return {'solution_exists': False}
        voltage = bracket_root(balance, minimum, source)
    output_v = voltage - drop
    output_i = pse / output_v
    input_i = own / voltage + output_i
    return dict(solution_exists=True, input_voltage_v=voltage, pse_voltage_v=output_v,
                input_current_a=input_i, pse_current_a=output_i,
                pse_path_heat_w=drop*output_i,
                feeder_loss_w=input_i**2*resistance,
                input_power_w=own+pse+drop*output_i,
                battery_power_w=source*input_i,
                type2_voltage_margin_v=output_v-50)


def upper_bound(predicate, high):
    if not predicate(0):
        return None
    low = 0.0
    for _ in range(64):
        mid = (low+high)/2
        if predicate(mid): low=mid
        else: high=mid
    return low


def loop_r(length, temperature=60, contacts=.02, r_factor=1):
    # Independent copy of published imperial reference, converted explicitly.
    return 2*length*(1.662/304.8)*(1+.00385*(temperature-25))*r_factor+contacts


def evaluate(switch, source, camera=10, drop=0, temperature=60,
             length_factor=1, contacts=.02, r_factor=1, own=21, extras=None):
    extras = extras or {}
    powers = {}
    for endpoint in switch['endpoint_ids']:
        if endpoint in switch['ap_ids']: powers[endpoint]=30.0
        elif endpoint in switch['camera_ids']: powers[endpoint]=camera
        elif endpoint in extras: powers[endpoint]=extras[endpoint]
        else: powers[endpoint]=None
    pse = sum(v for v in powers.values() if v is not None)
    length = switch['one_way_m']*length_factor
    resistance = loop_r(length, temperature, contacts, r_factor)
    point = circuit(source,resistance,own,pse,drop)
    row = dict(switch_id=switch['id'], source_voltage_v=source,
               camera_pse_scenario_w=camera, own_power_scenario_w=own,
               pse_drop_scenario_v=drop, conductor_temperature_c=temperature,
               one_way_m=length, conductor_r_factor=r_factor,
               contact_loop_ohm=contacts, loop_ohm=resistance,
               powers_at_pse_w=powers, known_pse_w=pse, **point,
               other_loads_w=None, actual_consumption_w=None)
    if not point['solution_exists']:
        row.update(conditional_pass=False, failures=['no_static_solution'])
        return row
    v = point['pse_voltage_v']
    groups = []
    for group in switch['groups']:
        power = sum(powers[e] for e in group['endpoint_ids'] if powers[e] is not None)
        groups.append(dict(group_id=group['group_id'], pse_w=power, current_a=power/v,
                           current_margin_a=1.4-power/v,
                           unbudgeted_endpoint_ids=[e for e in group['endpoint_ids'] if powers[e] is None]))
    maximum_port_current=max(w for w in powers.values() if w is not None)/v
    failures=[]
    if not 48 <= point['input_voltage_v'] <= 57: failures.append('switch_input_range')
    if not 50-1e-10 <= v <= 57: failures.append('type2_pse_voltage')
    if maximum_port_current > .6+1e-10: failures.append('port_current')
    if any(g['current_a'] > 1.4+1e-10 for g in groups): failures.append('group_current')
    if point['pse_current_a'] > 2.8+1e-10: failures.append('total_poe_current')
    row.update(groups=groups, maximum_port_current_a=maximum_port_current,
               port_current_margin_a=.6-maximum_port_current,
               conditional_pass=not failures, failures=failures,
               full_budget_status='incomplete')
    target=max(50, max(w for w in powers.values() if w is not None)/.6,
               max(g['pse_w'] for g in groups)/1.4,pse/2.8)
    target_input=target+drop
    row['minimum_source_for_current_subset_v']=target_input+resistance*(own/target_input+pse/target)
    row['source_droop_to_boundary_v']=source-row['minimum_source_for_current_subset_v']
    return row

from routing_inputs import run, limit_members


def build(root, context, approved):
    ROOT = root
    SOURCES = [
        ('mikrotik_product', 'https://mikrotik.com/product/netpower_16p',
         'Separate voltage inputs; no onboard voltage converter; HV port/group limits; 16 W unattached.'),
        ('mikrotik_manual', 'https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P',
         'HV total 2.8 A, group 1.4 A, port 0.6 A; 21 W own-power figure; different LV/HV input functions.'),
        ('mikrotik_poe', 'https://manual.mikrotik.com/docs/hardware/poe-out/',
         'Overload protection, per-group priority, power monitoring; PSU must cover board and PD demand.'),
        ('juniper_power', 'https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html',
         'AP63 table: minimum at/full bt/25.2 W; prose: at required/25.5 W. Power Mode provides actual allocation.'),
        ('juniper_datasheet', 'https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html',
         '802.3at without PoE out, or 802.3bt; thermal ratings 55 C solar /65 C no solar.'),
        ('juniper_deployment', 'https://www.juniper.net/documentation/us/en/hardware/ap63/ap63.pdf',
         'ETH1 provides af PoE out only when PoE input is bt.'),
        ('ti_type2', 'https://www.ti.com/document-viewer/lit/html/SSZT530/GUID-C380D019-4CB4-409D-8526-06DF8E0F00BF',
         'Type2: PSE 50–57 V, 30 W; PD up to25.5 W; channel resistance12.5 ohm.'),
        ('southwire_awg12', 'https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028',
         'Reference copper resistance; NM-B dry-location product, not a selected outdoor cable.'),
        ('belden_heat', 'https://www.belden.com/blog/how-cable-temperature-impacts-reach',
         'PoE bundling and ambient temperature raise insertion loss; channel reach can need derating.'),
    ]


    def export(name, rows):
        flat=[{k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v
               for k,v in row.items()} for row in rows]
        fields=list(dict.fromkeys(k for row in flat for k in row))
        with (ROOT/f'exports/deep-power-{name}.csv').open('w',newline='') as file:
            writer=csv.DictWriter(file,fieldnames=fields,lineterminator='\n')
            writer.writeheader(); writer.writerows(flat)


    def main():
        names=['design.json','dual-results.json','dual-power-results.json','power-design.json','deep-route-analysis.json']
        raw={name:(ROOT/'data'/name).read_bytes() for name in names}
        data={name:json.loads(value) for name,value in raw.items()}
        assert data['power-design.json']['battery']['minimum_v']==approved['battery_minimum_v']
        plan=next(p for p in data['dual-results.json']['pairs'] if p['id']==context['baseline_pair'])
        power=data['dual-power-results.json']
        assert power['parameters']['grouping_reference_camera_pse_w']==approved['grouping_reference_camera_pse_w']
        switches=[]
        for switch in plan['switches']:
            feed=next(f for f in plan['dc_feeders'] if f['switch_id']==switch['id'])
            grouping=next(g for g in power['groupings'] if g['plan_id']==context['baseline_pair'] and g['switch_id']==switch['id'])
            switches.append(dict(**switch,one_way_m=feed['one_way_design_m'],groups=grouping['groups']))
        grid=[evaluate(s,source,cam,drop,temp)
              for source,temp,drop,cam,s in itertools.product([context['source_reference_v'],54,context['source_upper_v']],[25,60,75],[0,.25,.5,1],[5,10,15.4],switches)]
        variants=[('reference',{}),('cool_25C',{'temperature':25}),('hot_75C',{'temperature':75}),
                  ('contacts_zero',{'contacts':0}),('contacts_0.05',{'contacts':.05}),
                  ('contacts_0.10',{'contacts':.10}),('contacts_0.20',{'contacts':.20}),
                  ('length_minus10pct',{'length_factor':.9}),('length_plus10pct',{'length_factor':1.1}),
                  ('length_plus20pct',{'length_factor':1.2}),('copperR_plus10pct',{'r_factor':1.1}),
                  ('own_16W',{'own':16}),
                  ('combined_stress',{'temperature':75,'length_factor':1.1,'r_factor':1.1,'contacts':.05})]
        sensitivity=[dict(case=name,**evaluate(s, source=context['source_reference_v'],drop=drop,**values))
                     for name,values in variants for drop in [0,.5] for s in switches]
        conductors=[]
        for gauge,ohms in [(12,1.662),(10,1.040),(8,.653)]:
            for drop,temp,contacts,corridor_w,s in itertools.product([.5,1],[60,75],[.02,.05],[0,3],switches):
                extra={e:corridor_w for e in [context['corridor_e07'],context['corridor_e08'],context['corridor_e09']] if e in s['endpoint_ids']}
                row=evaluate(s, source=context['source_reference_v'],drop=drop,temperature=temp,contacts=contacts,r_factor=ohms/1.662,extras=extra)
                conductors.append(dict(gauge_awg_scenario=gauge,reference_ohm_per_1000ft=ohms,
                                       each_corridor_pse_scenario_w=corridor_w,
                                       note='resistance comparison only; actual wet-rated cable, terminals and protection not selected',**row))
        geometry_rows=[]
        geometry_cases=[]
        dense=data['deep-route-analysis.json']['dense_wall_search']
        for case,key in [(context['fixed_geometry_label'],'fixed_baseline_assignment'),(context['moved_geometry_label'],'refined_winners')]:
            candidate=dense[key][0]
            geometry_cases.append(dict(case=case,sites=candidate['sites'],materials=candidate['materials']))
            for alternative in candidate['switches']:
                sid=alternative['site_id']
                ids=sorted(e for e,site in candidate['endpoint_assignment'].items() if site==sid)
                limit_members(len(ids))
                original=next((s for s in switches if set(s['endpoint_ids'])==set(ids)),None)
                if original:
                    groups=original['groups']
                else:
                    # Independent exhaustive group partition at camera10W.
                    weights=[30 if e in alternative['ap_ids'] else 10 if e in alternative['camera_ids'] else 0 for e in ids]
                    candidates=[]
                    for mask in range(1,1<<len(ids),2):
                        count=mask.bit_count()
                        if count<=8 and len(ids)-count<=8:
                            p=sum(w for i,w in enumerate(weights) if mask>>i&1)
                            candidates.append(((max(p,sum(weights)-p),abs(len(ids)-2*count),mask),mask))
                    mask=min(candidates)[1]
                    groups=[dict(group_id=j+1,endpoint_ids=[e for i,e in enumerate(ids) if bool(mask>>i&1)==keep])
                            for j,keep in enumerate([True,False])]
                length=next(f['dc_one_way_m'] for f in candidate['materials']['independent_dc_feeders'] if f['site_id']==sid)
                s=dict(id=sid,endpoint_ids=ids,ap_ids=alternative['ap_ids'],camera_ids=alternative['camera_ids'],one_way_m=length,groups=groups)
                for gauge,ohms in [(12,1.662),(10,1.040),(8,.653)]:
                    for drop,cam in itertools.product([0,.5,1],[10,15.4]):
                        geometry_rows.append(dict(geometry_case=case,gauge_awg_scenario=gauge,
                                                  **evaluate(s, source=context['source_reference_v'],camera=cam,drop=drop,r_factor=ohms/1.662)))
        capacities=[]
        corridor=[]
        for drop,s in itertools.product([0,.25,.5,1],switches):
            limit=upper_bound(lambda camera:evaluate(s, source=context['source_reference_v'],camera=camera,drop=drop)['conditional_pass'],40)
            base=evaluate(s, source=context['source_reference_v'],drop=drop)
            # At camera10/AP30, PSE >=50 V controls allowable conductor resistance.
            target=50+drop
            current_at_boundary=21/target+context['reference_known_pse_w']/50
            max_loop=(context['source_reference_v']-target)/current_at_boundary
            max_length=(max_loop-.02)/(2*(1.662/304.8)*(1+.00385*35))
            capacities.append(dict(switch_id=s['id'],source_voltage_v=context['source_reference_v'],temperature_c=60,
                                   pse_drop_scenario_v=drop,uniform_camera_ceiling_pse_w=limit,
                                   camera_ceiling_with_extra_0_25v_margin_w=upper_bound(
                                       lambda c:evaluate(s, source=context['source_reference_v'],camera=c,drop=drop)['conditional_pass'] and evaluate(s, source=context['source_reference_v'],camera=c,drop=drop)['pse_voltage_v']>=50.25,40),
                                   camera_ceiling_with_extra_0_5v_margin_w=upper_bound(
                                       lambda c:evaluate(s, source=context['source_reference_v'],camera=c,drop=drop)['conditional_pass'] and evaluate(s, source=context['source_reference_v'],camera=c,drop=drop)['pse_voltage_v']>=50.5,40),
                                   minimum_source_camera10_v=base['minimum_source_for_current_subset_v'],
                                   max_loop_ohm_camera10=max_loop,max_one_way_m_camera10=max_length,
                                   max_contacts_ohm_camera10=max_loop-loop_r(s['one_way_m'],contacts=0),
                                   max_pse_drop_v_camera10=upper_bound(lambda d:evaluate(s, source=context['source_reference_v'],drop=d)['conditional_pass'],5),
                                   practical_guarantee=False,unbudgeted_load_w=None))
            if s['id']==context['corridor_switch']:
                ids=[context['corridor_e07'],context['corridor_e08'],context['corridor_e09']]
                bound=upper_bound(lambda w:evaluate(s, source=context['source_reference_v'],drop=drop,extras={e:w for e in ids})['conditional_pass'],30)
                for watts in [0,3,5,10]:
                    row=evaluate(s, source=context['source_reference_v'],drop=drop,extras={e:watts for e in ids})
                    corridor.append(dict(corridor_endpoint_ids=ids,each_corridor_pse_scenario_w=watts,
                                         equal_corridor_ceiling_pse_w=bound,
                                         actual_power_and_poe_support=None,**row))
        # A nominal48 V central regulator is checked explicitly, alongside54/56 V
        # hypotheticals. Efficiencies are sensitivities, not claims about a product.
        conversion=[]
        for source,drop in itertools.product([context['source_reference_v'],context['source_upper_v']],[0,.5]):
            direct=[evaluate(s,source=source,drop=drop) for s in switches]
            direct_w=sum(r['battery_power_w'] for r in direct)
            for output,efficiency in itertools.product([48,54,56],[.90,.95,.98]):
                regulated=[evaluate(s,source=output,drop=drop) for s in switches]
                converter_out=sum(r['battery_power_w'] for r in regulated)
                battery=converter_out/efficiency
                conversion.append(dict(battery_voltage_v=source,pse_drop_scenario_v=drop,
                                        regulator_output_scenario_v=output,efficiency_scenario=efficiency,
                                        direct_battery_w=direct_w,regulated_battery_w=battery,
                                        regulator_heat_w=battery-converter_out,
                                        daily_energy_penalty_kwh=24*(battery-direct_w)/1000,
                                        energy_parity_efficiency=converter_out/direct_w,
                                        voltage_conversion_required='boost' if output>source else 'buck',
                                        conditional_pass=all(r['conditional_pass'] for r in regulated),
                                        min_pse_voltage_v=min(r['pse_voltage_v'] for r in regulated),
                                        direct_conditional_pass=all(r['conditional_pass'] for r in direct),
                                        regulator_model=None,actual_efficiency=None,
                                        scope='only two house feeders; central regulator adds a shared failure point; exact48V output fails type2 supply'))
        # Independent PD/channel illustration; not added again to PSE-based grid.
        ap_channel=[]
        for volts,resistance in itertools.product([50,52,54],[0,3,6,12.5]):
            pd=25.5
            current=pd/volts if resistance==0 else 2*pd/(volts+math.sqrt(volts**2-4*resistance*pd))
            ap_channel.append(dict(pse_voltage_v=volts,channel_effective_loop_ohm=resistance,
                                   ap_pd_reference_w=pd,pse_required_w=volts*current,
                                   current_a=current,pd_voltage_v=volts-current*resistance,
                                   channel_heat_w=current**2*resistance,
                                   scope='PD illustration only; cable resistance hypothetical; do not add its loss to existing30W PSE reserve'))
        # Reproduce baseline independently, then check identities and monotonicity.
        for s in switches:
            prior=next(r for r in power['scenarios'] if r['plan_id']==context['baseline_pair'] and r['switch_id']==s['id']
                       and r['source_voltage_v']==context['source_reference_v'] and r['temperature_c']==60 and r['camera_pse_scenario_w']==10)
            now=evaluate(s, source=context['source_reference_v'])
            assert math.isclose(prior['switch_voltage_v'],now['input_voltage_v'],abs_tol=1e-9)
            assert math.isclose(prior['battery_power_w'],now['battery_power_w'],abs_tol=1e-9)
            previous=None
            for drop in [0,.25,.5,1]:
                row=evaluate(s, source=context['source_reference_v'],drop=drop)
                if previous:
                    assert row['pse_voltage_v']<previous['pse_voltage_v']
                    assert row['battery_power_w']>previous['battery_power_w']
                previous=row
        for row in grid+sensitivity+corridor+conductors+geometry_rows:
            assert row['solution_exists']
            assert math.isclose(row['battery_power_w'],row['own_power_scenario_w']+row['known_pse_w']+
                                row['pse_path_heat_w']+row['feeder_loss_w'],abs_tol=1e-8)
            assert math.isclose(row['source_voltage_v']-row['input_voltage_v'],
                                row['loop_ohm']*row['input_current_a'],abs_tol=1e-8)
        for row in capacities:
            switch=next(s for s in switches if s['id']==row['switch_id'])
            limit=row['uniform_camera_ceiling_pse_w']; drop=row['pse_drop_scenario_v']
            if limit is not None:
                assert evaluate(switch, source=context['source_reference_v'],camera=max(0,limit-1e-6),drop=drop)['conditional_pass']
                assert not evaluate(switch, source=context['source_reference_v'],camera=limit+1e-6,drop=drop)['conditional_pass']
        assert not circuit(10,1,26,0,0)['solution_exists']
        for row in conversion:
            if row['regulator_output_scenario_v']==48: assert not row['conditional_pass']
        endpoints={e['id']:e for e in data['design.json']['endpoints']}
        unknown_map=[dict(endpoint_id=e, name=endpoints[e]['name'], switch_id=s['id'],
                          group_id=g['group_id'], actual_power_w=None, poe_readiness=None)
                     for s in switches for g in s['groups'] for e in g['endpoint_ids']
                     if e not in s['ap_ids'] and e not in s['camera_ids']]
        result=dict(schema='house-fiber-atlas.deep-power-analysis.v1',date='2026-10-14',
                    source_sha256={k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},
                    sources=[dict(id=i,url=u,finding=f,checked='2026-10-14') for i,u,f in SOURCES],
                    known=context['known_site_summary'],
                    assumed=dict(ap_pse_reserve_w=30,camera_pse_scenarios_w=[5,10,15.4],
                                 own_power_reference_w=21,own_power_comparison_w=16,
                                 one_way_feeders_m=context['reference_feeder_lengths_m'],copper_reference_ohm_per_m=1.662/304.8,
                                 copper_temperature_coefficient_per_c=.00385,
                                 contacts_loop_reference_ohm=.02,pse_drop_scenarios_v=[0,.25,.5,1],
                                 source_is_stiff=True,pse_drop_is_uniform_and_load_independent=True),
                    unknown=dict(actual_camera_models_by_endpoint=None,actual_camera_pse_power_w=None,
                                 actual_pse_drop_v=None,actual_feeder_resistance_ohm=None,
                                 corridor_poe_support_and_power=None,other_endpoint_powers=None,
                                 transient_waveforms=None,psu_current_limits_and_protection=None,
                                 exact_ap_power_mode=None,ethernet_channel_resistances=None),
                    switches=switches,unbudgeted_endpoints=unknown_map,
                    scenarios=grid,sensitivity=sensitivity,capacities=capacities,conductor_comparison=conductors,
                    geometry_cases=geometry_cases,geometry_comparison=geometry_rows,
                    corridor_scenarios=corridor,conversion_comparison=conversion,ap_channel_illustration=ap_channel,
                    verification=dict(status='passed',baseline='independent reproduction of both existing10W rows',
                                      checks=['power conservation including PSE heat','feeder Ohm law','PSE-drop monotonicity',
                                              'ceiling boundary +/-1e-6W','no-solution circuit','48V regulator fails']),
                    full_budget_status='incomplete',
                    camera_registry_note=context['narrative_331_37'],
                    caveats=['No live devices contacted or configuration changed.',
                             'A conditional pass is not installation approval or a guarantee at the parameter boundary.',
                             'No assumed converter efficiency is stacked on top of the explicit PSE path loss.',
                             'AP channel illustration is a separate PD-based explanation, not an addition to30W PSE reserve.',
                             context['narrative_336_25'],
                             'HV limits are not increased by the separate LV supply. Combined-input cross-rail sharing is not specified here.'])
        (ROOT/'data/deep-power-analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
        for name,rows in [('scenarios',grid),('sensitivity',sensitivity),('capacities',capacities),
                          ('corridor',corridor),('conversion',conversion),('ap-channel',ap_channel),('conductors',conductors),
                          ('geometry',geometry_rows)]:
            export(name,rows)
        print(json.dumps({'status':'passed','scenario_rows':len(grid),'sensitivity_rows':len(sensitivity),
                          'conversion_rows':len(conversion),'full_budget_status':'incomplete'},indent=2))
    main()


if __name__ == '__main__':
    run('deep_power_analysis', build)
