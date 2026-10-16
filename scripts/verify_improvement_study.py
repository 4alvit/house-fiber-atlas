"""Cross-check improvement artifacts and independent physical/serialization invariants."""
from pathlib import Path
import csv,hashlib,itertools,json,math,re
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'data/preheat-improvements.json').read_text())
close=lambda a,b:math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-8)
assert len(d['steady'])==21 and len(d['transient'])==84
assert { (x['design_id'],x['schedule_id'],x['attic_peak_c']) for x in d['transient']}==set(itertools.product([x['id'] for x in d['designs']],[x['id'] for x in d['schedules']],[35,45,55]))
for x in d['transient']:
 assert close(x['inlet_volume_l'],150)
 assert close(x['positive_heat_kwh']+x['negative_heat_kwh'],x['delivered_signed_heat_kwh'])
 assert close(x['environment_heat_kwh']-x['storage_change_kwh'],x['delivered_signed_heat_kwh'])
 assert close(x['avoided_heater_electric_kwh_cop3']*3,x['delivered_signed_heat_kwh'])
 assert close(20+x['delivered_signed_heat_kwh']*3.6e6/(992*.150*4179),x['draw_volume_weighted_outlet_c'])
 assert abs(x['energy_residual_j'])<1e-4
 assert all(a['cumulative_l']<b['cumulative_l'] for a,b in zip(x['draw_trace'],x['draw_trace'][1:]))
 assert all(18-1e-8<=p['outlet_c']<=x['attic_peak_c']+1e-8 for p in x['draw_trace'])
for schedule,peak in itertools.product([s['id'] for s in d['schedules']],[35,45,55]):
 a,b=[next(x for x in d['transient'] if (x['design_id'],x['schedule_id'],x['attic_peak_c'])==(design,schedule,peak)) for design in ['base','split']]
 assert close(a['delivered_signed_heat_kwh'],b['delivered_signed_heat_kwh'])
 assert close(a['peak_draw_outlet_c'],b['peak_draw_outlet_c'])
for x in d['steady']:
 assert close(x['steady_heat_w'],992*4179*x['flow_lpm']/60000*(x['steady_outlet_c']-20))
 assert close(x['pressure_20c_viscosity_kpa'],x['pressure_20c_viscosity_psi']*6.894757293168)
 assert 0<x['external_resistance_fraction']<1
assert d['numerics']['heat_change_fraction']<.01
for path,expected in [('exports/preheat-design-comparison.csv',d['steady']),('exports/preheat-transient-comparison.csv',[{k:v for k,v in x.items() if k not in ['time_trace','draw_trace']} for x in d['transient']])]:
 rows=list(csv.DictReader((R/path).open()))
 assert len(rows)==len(expected)
 for a,b in zip(rows,expected):
  assert set(a)==set(b)
  for k,v in b.items():assert a[k]==v if isinstance(v,str) else close(float(a[k]),v)
for path,sha in d['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha,path
html=(R/'improvement-study.html').read_text()
embedded=json.loads(re.search(r'<script>const D=(.*?);const \$=',html,re.S).group(1).replace('<\\/','</'))
assert len(embedded['cases'])==84
for a,b in zip(embedded['cases'],d['transient']):
 for k,v in a.items():
  if k!='draw':assert v==b[k],k
 assert a['draw']==[[round(p['cumulative_l'],2),round(p['outlet_c'],3)] for p in b['draw_trace']]
paths=['research/preheat-improvement-decision.md','research/direct-preheat-component-improvements.md','research/attic-collector-improvements.md','research/integrated-improvement-review.md','research/parallel-preheat-expansion.md']
for path in paths:
 text=(R/path).read_text();assert not re.search('[А-Яа-яЁё]',text)
 for href in re.findall(r'\]\(([^)]+)\)',text):
  if not href.startswith(('http:','https:','#')):assert ((R/path).parent/href.split('#')[0]).exists(),(path,href)
for href in re.findall(r'(?:href|src)="([^"]+)"',html):
 if not href.startswith(('http:','https:','#')) and href!='exports/improvement-study-verification.json':assert (R/href).exists(),href
assert '__DATA__' not in html and '__ITEMS__' not in html
assert not re.search('[А-Яа-яЁё]',html)
managed=Path('/Users/vmedvedev/.cursor/projects/Users-vmedvedev-victron/canvases/improvement-study.canvas.tsx')
assert managed.read_bytes()==(R/'improvement-study.canvas.tsx').read_bytes()
for bad in ['orderId=','HOMEASSISTANT_TOKEN','unsubscribe?token=']:
 assert bad not in html
inputs=['scripts/analyze_parallel_preheat.py','scripts/render_parallel_preheat.py','data/parallel-preheat-expansion.json','exports/parallel-preheat-expansion.csv','thermal-figures/33-parallel-preheat-expansion.svg','thermal-figures/34-parallel-preheat-process.svg','source/preheat-design-selection.json','scripts/analyze_preheat_improvements.py','scripts/build_improvement_study.py','scripts/render_preheat_improvements.py','scripts/render_collector_improvements.py','scripts/verify_improvement_study.py','data/preheat-improvements.json','exports/preheat-design-comparison.csv','exports/preheat-transient-comparison.csv','improvement-study.html','improvement-study.canvas.tsx','thermal-figures/31-collector-improvements.svg','thermal-figures/32-preheat-improvement-comparison.svg']+paths
expansion=json.loads((R/'data/parallel-preheat-expansion.json').read_text())
assert len(expansion['steady'])==15 and len(expansion['transient'])==45
for path,sha in expansion['source_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==sha,path
for case in expansion['transient']:
 assert abs(case['energy_residual_j'])<1e-4
 assert close(case['environment_heat_kwh']-case['storage_change_kwh'],case['delivered_signed_heat_kwh'])
 assert 0<=case['approx_litres_at_or_above_30c']<=150
assert 'Figure 34' in html and '__EXPANSION_ROWS__' not in html
receipt={'status':'passed','date':'2026-10-15','scope':'Scenario coverage, energy conservation, physical equivalence of equal branches, numerical refinement, CSV/HTML consistency and local links; not field or manufacturer validation','steady_cases':21,'transient_cases':84,'expansion_steady_cases':15,'expansion_transient_cases':45,'refinement_heat_change_fraction':d['numerics']['heat_change_fraction'],'source_sha256':{p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in inputs}}
(R/'exports/improvement-study-verification.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Passed: 21+15 steady / 84+45 transient cases, balance, branch equivalence, refinement, exports and links.')
