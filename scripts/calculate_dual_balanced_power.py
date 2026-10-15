"""Power checks for the separate, one-endpoint-move alternatives."""
raise SystemExit("Historical private plan choices are unavailable in this sanitized source; use the preserved private archive for reproduction.")
import hashlib
import json
from calculate_dual_power import ROOT, calculate, analyze_limits, write_csv


def main():
    names=['design.json','dual-balanced-alternatives.json','power-design.json']
    raw={name:(ROOT/'data'/name).read_bytes() for name in names}
    design=json.loads(raw['design.json'])
    geometry=json.loads(raw['dual-balanced-alternatives.json'])
    dual={'pairs':geometry['scenarios'],'choices':'REQUIRES_PRIVATE_BALANCED_PLAN_CHOICES'}
    result=calculate(design,dual,json.loads(raw['power-design.json']),reference_camera_w=10)
    result['schema']='house-fiber-atlas.dual-balanced-power-results.v1'
    result['uniform_camera_limits'],result['unbudgeted_headroom_bounds']=analyze_limits(result,design)
    result['input_sha256']={name:hashlib.sha256(data).hexdigest() for name,data in raw.items()}
    result['assignment_scope']='Separate one-endpoint-move alternatives; original assignments unchanged. Fixed groups optimized for the hypothetical10W camera PSE case.'
    (ROOT/'data/dual-balanced-power-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for suffix,key in [('feeders','baselines'),('groups','groupings'),('scenarios','scenarios'),
                       ('energy','energy_combined'),('voltage-windows','voltage_windows'),
                       ('camera-limits','uniform_camera_limits'),('headroom-bounds','unbudgeted_headroom_bounds')]:
        write_csv(ROOT/f'exports/dual-balanced-power-{suffix}.csv',result[key])
    print(json.dumps({'balanced_plans':len(dual['pairs']),'scenario_rows':len(result['scenarios']),
                      'battery_minimum_v':result['parameters']['battery_minimum_v'],
                      'full_budget_status':'incomplete'},indent=2))


if __name__=='__main__':
    main()
