"""Power checks for the separate, one-endpoint-move alternatives."""
import hashlib
import json
from calculate_dual_power import calculate, analyze_limits, write_csv


def main(ROOT, context):
    names=['design.json','dual-balanced-alternatives.json','power-design.json']
    raw={name:(ROOT/'data'/name).read_bytes() for name in names}
    design=json.loads(raw['design.json'])
    geometry=json.loads(raw['dual-balanced-alternatives.json'])
    dual={'pairs':geometry['scenarios'],'choices':context['balanced_choices']}
    result=calculate(design,dual,json.loads(raw['power-design.json']),reference_camera_w=10,context=context)
    result['schema']='house-fiber-atlas.dual-balanced-power-results.v1'
    result['uniform_camera_limits'],result['unbudgeted_headroom_bounds']=analyze_limits(result,design)
    result['input_sha256']={name:hashlib.sha256(data).hexdigest() for name,data in raw.items()}
    result['assignment_scope']=context['assignment_scope']
    (ROOT/'data/dual-balanced-power-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for suffix,key in [('feeders','baselines'),('groups','groupings'),('scenarios','scenarios'),
                       ('energy','energy_combined'),('voltage-windows','voltage_windows'),
                       ('camera-limits','uniform_camera_limits'),('headroom-bounds','unbudgeted_headroom_bounds')]:
        write_csv(ROOT/f'exports/dual-balanced-power-{suffix}.csv',result[key])
    print(json.dumps({'balanced_plans':len(dual['pairs']),'scenario_rows':len(result['scenarios']),
                      'battery_minimum_v':result['parameters']['battery_minimum_v'],
                      'full_budget_status':'incomplete'},indent=2))


if __name__=='__main__':
    from dual_power_inputs import run
    run('balanced', main)
