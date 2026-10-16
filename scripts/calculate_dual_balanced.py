"""Separate one-move AP/camera balance study; never rewrites the main28 pairs."""
import copy
import csv
import hashlib
import json
import math
from pathlib import Path

from routing_inputs import run


def build(root, context, approved):
    R=root
    path=R/'data/dual-results.json'
    before=path.read_bytes();source=json.loads(before)
    costs={(x['candidate'],x['endpoint']):x for x in source['candidate_cables']}
    scenarios=[];trials=[]
    for pair_id,kind,target,target_counts in context['transfers']:
        base=next(p for p in source['pairs'] if p['id']==pair_id)
        evaluated=[]
        for old in base['cables']:
            if old['switch_id']!=context['source_switch'] or old['kind']!=kind:continue
            new=costs[target,old['endpoint']]
            evaluated.append(dict(base_pair_id=pair_id,endpoint=old['endpoint'],kind=kind,from_switch=context['source_switch'],to_switch=target,
                                  delta_geometric_m=new['geometric_m']-old['geometric_m'],delta_design_m=new['design_m']-old['design_m'],
                                  delta_cut_m=new['cut_m']-old['cut_m']))
        evaluated.sort(key=lambda t:(t['delta_geometric_m'],t['delta_cut_m'],t['endpoint']))
        chosen=evaluated[0];scenario=copy.deepcopy(base)
        scenario_id=pair_id+'_move_'+chosen['endpoint']
        scenario.update(id=scenario_id,base_pair_id=pair_id,moved_endpoint=chosen['endpoint'],from_switch=context['source_switch'],to_switch=target,
                        delta_geometric_m=chosen['delta_geometric_m'],delta_design_m=chosen['delta_design_m'],delta_cut_m=chosen['delta_cut_m'],
                        base_copper_geometric_m=base['copper_geometric_m'],base_copper_cut_m=base['copper_cut_m'],
                        selection_scope=context['narrative_29_36'],
                        target_ap_camera_counts=target_counts,
                        known_subset_target='AP/camera count redistribution for separate battery-floor and PSE validation; not an electrical feasibility claim')
        scenario['endpoint_assignment'][chosen['endpoint']]=target
        scenario['cables']=[dict(copy.deepcopy(costs[scenario['endpoint_assignment'][old['endpoint']],old['endpoint']]),pair_id=scenario_id) for old in base['cables']]
        for sw in scenario['switches']:
            subset=[row for row in scenario['cables'] if row['switch_id']==sw['id']]
            sw.update(endpoint_ids=[row['endpoint'] for row in subset],rj45_used=len(subset),spare_rj45=16-len(subset),
                      ap_ids=[row['endpoint'] for row in subset if row['kind']=='ap'],camera_ids=[row['endpoint'] for row in subset if row['kind']=='camera'],
                      longest_cut_m=max(row['cut_m'] for row in subset),
                      poe_status=context['narrative_39_29'])
            for field in ['geometric_m','design_m','cut_m']:sw['copper_'+field]=sum(row[field] for row in subset)
        for field in ['geometric_m','design_m','cut_m']:scenario['copper_'+field]=sum(row[field] for row in scenario['cables'])
        scenario['longest_cut_m']=max(row['cut_m'] for row in scenario['cables'])
        scenario['assignment_objective']='Single-transfer AP/camera balancing sensitivity; no longer the unconstrained geometric optimum of the base pair'
        scenario['base_assignment_count_variants']=scenario.pop('assignment_count_variants')
        scenario['single_move_candidates_count']=len(evaluated)
        scenario['base_copper_cut_rank']=scenario.pop('copper_cut_rank')
        scenario['base_geometric_rank']=scenario.pop('geometric_rank')
        for trial in evaluated:trial['selected']=trial['endpoint']==chosen['endpoint']
        scenario['evaluated_single_moves']=evaluated
        trials+=evaluated;scenarios.append(scenario)

    # Independent accounting against the source table and explicit one-change scope.
    for s in scenarios:
        base=next(p for p in source['pairs'] if p['id']==s['base_pair_id'])
        changed=[key for key in base['endpoint_assignment'] if base['endpoint_assignment'][key]!=s['endpoint_assignment'][key]]
        assert changed==[s['moved_endpoint']]
        assert len(s['cables'])==len({row['endpoint'] for row in s['cables']})==approved['endpoint_count']
        assert sorted((len(sw['ap_ids']),len(sw['camera_ids'])) for sw in s['switches'])==[tuple(counts) for counts in s['target_ap_camera_counts']]
        assert all(sw['rj45_used']<=16 and sw['spare_rj45']==16-sw['rj45_used'] for sw in s['switches'])
        assert sum(sw['rj45_used'] for sw in s['switches'])==approved['endpoint_count']
        for key in ['shed_uplink','inter_switch_fiber','dc_feeders']:
            assert s[key]==base[key]
        for row in s['cables']:
            assert math.isclose(sum(math.dist(a,b) for a,b in zip(row['route_xyz'],row['route_xyz'][1:])),row['geometric_m'],abs_tol=1e-8)
        assert math.isclose(s['copper_geometric_m']-base['copper_geometric_m'],s['delta_geometric_m'],abs_tol=1e-8)
        assert s['copper_cut_m']-base['copper_cut_m']==s['delta_cut_m']
        assert s['delta_geometric_m']==min(t['delta_geometric_m'] for t in s['evaluated_single_moves'])
    assert path.read_bytes()==before
    output=dict(schema='house-fiber-atlas.dual-balanced-alternatives.v1',source='data/dual-results.json',source_sha256=hashlib.sha256(before).hexdigest(),
                status=context['narrative_70_19'],
                scenarios=scenarios,verification=context['narrative_71_45'],
                caveat=context['narrative_72_19'])
    (R/'data/dual-balanced-alternatives.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
    summary=[]
    for s in scenarios:
        summary.append({k:s[k] for k in ['id','base_pair_id','moved_endpoint','from_switch','to_switch','delta_geometric_m','delta_design_m','delta_cut_m','copper_geometric_m','copper_design_m','copper_cut_m','longest_cut_m']}|
                       {'ports':'; '.join(sw['id']+':'+str(sw['rj45_used']) for sw in s['switches']),
                        'ap_camera_counts':'; '.join(sw['id']+':'+str(len(sw['ap_ids']))+'AP/'+str(len(sw['camera_ids']))+'camera' for sw in s['switches'])})
    for filename,rows in [('dual-balanced-alternatives.csv',summary),('dual-balanced-single-move-candidates.csv',trials)]:
        with (R/'exports'/filename).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    run('calculate_dual_balanced', build)
