"""Build the primary two-house-switch atlas; the single-switch study stays separate."""


def build(inputs):
    import hashlib
    import json
    from html import escape
    from pathlib import Path

    R = inputs.root
    context=inputs.context
    def read(name):
        return json.loads((R/name).read_text())
    architecture = read('source/architecture.json')
    design = read('data/design.json')
    dual_design = read('data/dual-design.json')
    dual = read('data/dual-results.json')
    power_design = read('data/power-design.json')
    power = read('data/dual-power-results.json')
    assert dual_design['source_design_sha256'] == hashlib.sha256((R/'data/design.json').read_bytes()).hexdigest(), 'Dual design is stale.'
    assert dual['parameters'] == dual_design, 'Dual results and design differ.'
    for name,digest in power['input_sha256'].items():
        assert hashlib.sha256((R/'data'/name).read_bytes()).hexdigest() == digest, f'Dual power is stale: {name}'
    raw_pair_count=len(dual['pairs'])
    balanced_ids=[]
    if (R/'data/dual-balanced-power-results.json').exists():
        balanced=read('data/dual-balanced-alternatives.json')
        balanced_power=read('data/dual-balanced-power-results.json')
        for name,digest in balanced_power['input_sha256'].items():
            assert hashlib.sha256((R/'data'/name).read_bytes()).hexdigest() == digest, f'Balanced power is stale: {name}'
        balanced_ids=[p['id'] for p in balanced['scenarios']]
        dual['pairs']+=balanced['scenarios']
        dual['ranked_pair_ids']+=balanced_ids
        for key in ('baselines','groupings','scenarios','energy_combined','uniform_camera_limits','unbudgeted_headroom_bounds'):
            power[key]+=balanced_power[key]
    ids = {e['id'] for e in design['endpoints']}
    for pair in dual['pairs']:
        assert {c['endpoint'] for c in pair['cables']} == ids
        assert sum(s['rj45_used'] for s in pair['switches']) == len(ids)
        assert all(s['rj45_used'] <= 16 for s in pair['switches'])
        assert len([g for g in power['groupings'] if g['plan_id'] == pair['id']]) == 2
    choices = [
        {'key':'best_free','label':context['build_dual_atlas_extra_016'],'id':dual['choices']['best_free']},
        {'key':'keep_v1','label':context['build_dual_atlas_extra_017'],'id':dual['choices']['keep_v1']},
        {'key':'practical_compromise','label':context['build_dual_atlas_extra_018'],'id':dual['choices']['practical_compromise']},
    ]
    default_pair=choices[0]['id']
    # Keep only rendered fields; repeated per-scenario port lists stay in source JSON.
    scenario_keys=('plan_id','switch_id','temperature_c','source_voltage_v','camera_pse_scenario_w','switch_load_w','current_a','switch_voltage_v','voltage_drop_v','loss_w','battery_power_w','input_voltage_valid','poe_groups_valid','poe_per_port_valid','poe_total_valid','known_scope_valid','full_budget_status')
    group_keys=('group_id','known_pse_w','known_current_a','known_current_margin_a','known_current_valid')
    power_ui={key:power[key] for key in ('parameters','baselines','groupings','energy_combined','uniform_camera_limits','unbudgeted_headroom_bounds')}
    power_ui['scenarios']=[{**{key:row[key] for key in scenario_keys},'groups':[{key:g[key] for key in group_keys} for g in row['groups']]} for row in power['scenarios']]
    payload = {'architecture':architecture,'design':design,
               'dual':{k:dual[k] for k in ('pairs','ranked_pair_ids','choices','choice_reasons','candidates','single_switch_v6_comparison')},
               'power':power_ui,'power_design':power_design,'choices':choices,'default_pair':default_pair,'battery_minimum_v':power_design['battery']['minimum_v'],'raw_pair_count':raw_pair_count,'balanced_ids':balanced_ids,
               'inventory_links':[{'name':item['name'],'url':item['url']} for item in read('data/inventory.json')['items'] if item['id'] in ('FIBER-01','COPPER-01','OPTICS-01')],
               'garage_polygon':read('source/garage-context.json')['garage_polygon_xz_m'],
               'camera_count':sum(e['kind']=='camera' for e in design['endpoints'])}
    js = json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    figure_titles = {
     '01':context['build_dual_atlas_201'], '02':context['build_dual_atlas_202'],
     '03':context['build_dual_atlas_203'], '04':'Fiber path: yard and vertical section',
     '05':'Initial radio plan', '06':context['build_dual_atlas_extra_013'],
     '07':context['build_dual_atlas_205'], '08':context['build_dual_atlas_206'],
     '09':context['build_dual_atlas_extra_014'],
     '10':context['build_dual_atlas_208'],
     '11':context['build_dual_atlas_209'],
     '12':context['build_dual_atlas_210'],
     '13':context['build_dual_atlas_extra_015'],
     '14':context['build_dual_atlas_211'],
     '15':context['build_dual_atlas_212'],
     '16':'Two independent DC feeders and PoE limits',
    }
    gallery=[]
    for path in sorted((R/'figures').glob('*.svg'),key=lambda p:(int(p.name[:2])<14,p.name)):
        svg=path.read_text();svg=svg[svg.index('<svg'):]
        gallery.append(f'<details><summary>{escape(figure_titles.get(path.name[:2],path.stem))}</summary>{svg}</details>')
    html=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__LAC_build_dual_atlas_001__</title>
<style>
:root{--bg:#f6f5f0;--paper:#fff;--ink:#203940;--muted:#60767a;--line:#cfdad6;--accent:#007c83;--second:#a15f28;--soft:#e7efeb}*{box-sizing:border-box}body{margin:0;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink)}main{max-width:1420px;margin:auto;padding:36px}h1{font-size:44px;line-height:1.1;letter-spacing:-1.4px;max-width:900px;margin:14px 0 22px}h2{font-size:25px;line-height:1.2;margin:0 0 16px}h3{font-size:18px;margin:0 0 10px}p{margin:10px 0 16px}a{color:var(--accent)}.eyebrow{font:12px monospace;letter-spacing:2px;color:var(--muted)}.lead{font-size:20px;max-width:1000px}.note{font-size:13px;color:var(--muted)}.section{border-top:1px solid var(--line);padding-top:24px;margin-top:28px}.split{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px}.decision{border-left:3px solid var(--accent);padding:14px 20px;background:var(--soft)}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;margin:18px 0 28px}.stat{border-bottom:2px solid var(--line);padding:10px 0}.stat strong{display:block;font-size:29px;color:var(--accent)}.stat span{font-size:13px;color:var(--muted)}.choices{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:20px 0}button,select{font:inherit;color:inherit;background:var(--paper);border:1px solid var(--line);padding:10px;cursor:pointer}button{text-align:left}button[aria-pressed=true]{outline:2px solid var(--accent);outline-offset:-2px;background:var(--soft)}button strong,button small{display:block}button small{color:var(--muted)}label{display:block;font-size:13px;color:var(--muted);margin-bottom:5px}select{max-width:100%}.controls{display:flex;gap:20px;flex-wrap:wrap;align-items:end}.plan{background:var(--paper);border:1px solid var(--line);padding:14px}.layout{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:32px;align-items:start}svg{display:block;width:100%;height:auto}#plan{max-height:1020px}#garagePlan,#roofPlan{max-height:420px}table{border-collapse:collapse;width:100%;font-size:13px}th{text-align:left;color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.4px}th,td{padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}.numeric{text-align:right}.table-wrap{overflow:auto;max-width:100%;min-width:0}.layout>* , .split>* , .choices>* , .controls>*{min-width:0}#portTables>.sw,#dcLimits{max-width:100%;overflow-x:auto}p{overflow-wrap:anywhere}.active{background:var(--soft)}#schedule tr{cursor:pointer}.sw{padding:16px 0;border-top:3px solid var(--accent)}.sw.second{border-color:var(--second)}.legend{display:flex;gap:20px;flex-wrap:wrap;font-size:13px;margin:12px 0}.key{display:inline-block;width:24px;border-top:3px solid var(--accent);vertical-align:middle;margin-right:6px}.key.second{border-color:var(--second)}.key.fiber{border-color:var(--ink);border-top-style:dashed}details{border-top:1px solid var(--line);padding:18px 0}summary{cursor:pointer;font-size:18px}details svg{margin:20px 0;max-height:1300px}.warning{color:#91451f}.pass{color:var(--accent)}footer{font-size:12px;color:var(--muted);margin-top:30px;padding-top:16px;border-top:1px solid var(--line)}@media(max-width:900px){main{padding:20px}.split,.layout{grid-template-columns:minmax(0,1fr)}.choices{grid-template-columns:minmax(0,1fr)}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}h1{font-size:34px}.plan{max-width:620px;width:100%;margin:auto}}@media print{button,select{display:none}.layout{grid-template-columns:1fr 1.2fr}body{background:white}h1{font-size:28px}}
</style><main><div class="eyebrow">__LAC_build_dual_atlas_002__</div>
<h1>__LAC_build_dual_atlas_003__<br>__LAC_build_dual_atlas_004__</h1><p class="lead">__LAC_build_dual_atlas_005__</p>
<div class="split"><div class="decision"><h3>__LAC_build_dual_atlas_006__</h3><p>__LAC_build_dual_atlas_007__</p></div><div><h3>Enough ports; PoE is checked separately</h3><p><b>__LAC_build_dual_atlas_009__</b> __LAC_build_dual_atlas_010__ __BATTERY_MIN__ __LAC_build_dual_atlas_011__</p><p>__LAC_build_dual_atlas_012__</p></div></div>
<section class="section"><h2>Locations and lengths</h2><p>__LAC_build_dual_atlas_014__</p><div id="choices" class="choices"></div><label for="pair">__LAC_build_dual_atlas_015__</label><select id="pair"></select><p id="choiceNote" class="note"></p>
<div class="stats"><div class="stat"><strong id="copper"></strong><span>Ethernet to cut</span></div><div class="stat"><strong id="fiber"></strong><span>__LAC_build_dual_atlas_017__</span></div><div class="stat"><strong id="dcLength"></strong><span>two DC feeders, one-way</span></div><div class="stat"><strong id="reserve"></strong><span>__LAC_build_dual_atlas_019__</span></div></div><div id="switches" class="split"></div>
<div class="table-wrap"><table><thead><tr><th>Option</th><th>Pair</th><th class="numeric">Ethernet, m</th><th class="numeric">__LAC_build_dual_atlas_023__</th><th class="numeric">__LAC_build_dual_atlas_024__</th><th class="numeric">DC, m one-way</th><th>__LAC_build_dual_atlas_026__</th></tr></thead><tbody id="comparison"></tbody></table></div><p class="note">__LAC_build_dual_atlas_027__&T PON is excluded from this length.</p></section>
<section class="section layout"><div><h2>Attic above the upper floor</h2><div id="legend" class="legend"></div><div class="plan"><svg id="plan" viewBox="-45 -30 475 1140" role="img" aria-label="Allocation of attic Ethernet routes between two house switches"></svg></div><p class="note">__LAC_build_dual_atlas_030__</p><h3>__LAC_build_dual_atlas_031__</h3><div class="plan"><svg id="roofPlan" role="img" aria-label="Outdoor garage cable route"></svg></div><p class="note">__LAC_build_dual_atlas_032__</p><h3>__LAC_build_dual_atlas_033__</h3><div class="plan"><svg id="garagePlan" viewBox="35 620 380 440" role="img" aria-label=__LAC_build_dual_atlas_extra_006__></svg></div><p class="note">__LAC_build_dual_atlas_034__</p></div>
<div><h2>__LAC_build_dual_atlas_035__</h2><label for="endpoint">Highlight a cable</label><select id="endpoint"></select><p id="detail" class="note"></p><div class="table-wrap"><table><thead><tr><th>Endpoint</th><th>Switch</th><th class="numeric">Geom., m</th><th class="numeric">Cut, m</th></tr></thead><tbody id="schedule"></tbody></table></div><p class="note">__LAC_build_dual_atlas_041__</p><h3>__LAC_build_dual_atlas_042__</h3><p id="topology"></p><p class="note">__LAC_build_dual_atlas_043__</p></div></section>
<section class="section"><h2>Two independent DC feeders</h2><p>__LAC_build_dual_atlas_045__ <b>__LAC_build_dual_atlas_046__</b>__LAC_build_dual_atlas_047__ __BATTERY_MIN____LAC_build_dual_atlas_048__</p><div class="controls"><div><label for="dcSource">__LAC_build_dual_atlas_049__</label><select id="dcSource"></select></div><div><label for="dcTemp">Conductor temperature, °C</label><select id="dcTemp"></select></div><div><label for="dcCamera">Assumed PSE power per camera, W</label><select id="dcCamera"></select></div></div><div id="dcCards" class="split"></div><p id="dcEnergy"></p><div id="dcLimits"></div><p class="note">__LAC_build_dual_atlas_052__</p><p class="note">__LAC_build_dual_atlas_053__</p><div class="split"><p>__LAC_build_dual_atlas_054__</p><p>__LAC_build_dual_atlas_055__</p></div></section>
<section class="section"><h2>Port schedule: fixed PoE groups</h2><p>__LAC_build_dual_atlas_057__</p><div id="portTables" class="split"></div></section>
<section class="section split"><div><h2>Six new PoE cameras</h2><p>__LAC_build_dual_atlas_059__</p><p class="note">__LAC_build_dual_atlas_060__</p></div><div><h2>Cable and optical modules</h2><p>__LAC_build_dual_atlas_062__&T __LAC_build_dual_atlas_063__</p><p>__LAC_build_dual_atlas_064__</p><p id="inventoryLinks" class="note"></p></div></section>
<section class="section"><h2>__LAC_build_dual_atlas_065__</h2><p>__LAC_build_dual_atlas_066__</p><p><a href="single-switch-comparison.html">__LAC_build_dual_atlas_067__</a> · <a href="exports/dual-switch-port-schedule.csv">__LAC_build_dual_atlas_068__</a> · <a href="exports/dual-switch-capacity.csv">CSV capacity by pair</a> · <a href="exports/dual-cable-schedule.csv">CSV cable assignments</a> · <a href="exports/dual-power-scenarios.csv">CSV original DC scenarios</a> · <a href="exports/dual-balanced-alternatives.csv">CSV load transfers</a> · <a href="exports/dual-balanced-power-scenarios.csv">CSV DC after load transfers</a></p>__GALLERY__</section>
<footer>__LAC_build_dual_atlas_074__ <a href="https://github.com/4alvit/house-fiber-atlas">__LAC_build_dual_atlas_075__</a> · <a href="https://mikrotik.com/product/netpower_16p">__LAC_build_dual_atlas_076__</a></footer></main>
<script>
const DATA=__DATA__;
const Q=id=>document.getElementById(id),D=DATA.design,R=DATA.dual,P=DATA.power,A=DATA.architecture;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=n=>Number(n).toFixed(1),points=path=>path.map(p=>p.map(v=>v*50).join(',')).join(' '),points3=path=>points(path.map(p=>[p[0],p[2]]));
let selected=DATA.default_pair,endpoint='all';
const sortedValues=key=>[...new Set(P.scenarios.map(x=>x[key]))].sort((a,b)=>a-b);
for(const [id,key,def] of [['dcSource','source_voltage_v',DATA.battery_minimum_v],['dcTemp','temperature_c',60],['dcCamera','camera_pse_scenario_w',10]]){Q(id).innerHTML=sortedValues(key).map(x=>`<option value="${x}">${x}${key==='source_voltage_v'&&(x<DATA.battery_minimum_v||x>56.1)?__LAC_build_dual_atlas_077__:''}</option>`).join('');Q(id).value=String(def);Q(id).onchange=renderPower}
Q('pair').innerHTML=R.ranked_pair_ids.map(id=>{let p=R.pairs.find(x=>x.id===id);return `<option value="${id}">${p.candidate_ids.join(' + ')}${p.moved_endpoint?' · transfer '+p.moved_endpoint:' · geometry'} · ${p.copper_cut_m} m Ethernet</option>`}).join('');Q('pair').onchange=e=>{selected=e.target.value;render()};
Q('endpoint').innerHTML=__LAC_build_dual_atlas_extra_001__+D.endpoints.map(e=>`<option value="${e.id}">${e.id} · ${esc(e.name)}</option>`).join('');Q('endpoint').onchange=e=>{endpoint=e.target.value;render()};
function pair(){return R.pairs.find(x=>x.id===selected)}
function color(id){return pair().candidate_ids.indexOf(id)===0?'#007c83':'#a15f28'}
function render(){let p=pair();Q('pair').value=selected;Q('endpoint').value=endpoint;
Q('choices').innerHTML=DATA.choices.map(c=>{let x=R.pairs.find(y=>y.id===c.id);return `<button data-id="${c.id}" aria-pressed="${c.id===selected}"><strong>${c.label}</strong>${x.candidate_ids.join(' + ')}<small>${x.copper_cut_m} m Ethernet · ${x.switches.map(s=>s.rj45_used).join(' + ')} RJ45</small></button>`}).join('');Q('choices').querySelectorAll('button').forEach(b=>b.onclick=()=>{selected=b.dataset.id;render()});
Q('choiceNote').textContent=p.moved_endpoint?`From original pair ${p.base_pair_id.replace('_',' + ')}, ${p.moved_endpoint} is moved: ${p.from_switch} → ${p.to_switch}. Cut length change ${p.delta_cut_m} m; geometry +${p.delta_geometric_m.toFixed(2)} m. This is a separate load-allocation check, not a proven global electrical optimum.`:`Original geometric pair ${selected.replace('_',' + ')}. Copper cut-length rank: ${p.copper_cut_rank} out of ${DATA.raw_pair_count}. The complete power budget needs separate verification.`;
Q('copper').textContent=p.copper_cut_m+' m';Q('fiber').textContent=p.shed_uplink.cut_m+' / '+p.inter_switch_fiber.cut_m+' m';Q('dcLength').textContent=p.total_dc_one_way_m+' m';Q('reserve').textContent=p.spare_rj45_total;
Q('switches').innerHTML=p.switches.map((s,i)=>`<div class="sw ${i?'second':''}"><h3>${s.id} · ${esc(s.name)}</h3><p>${s.rj45_used}/16 RJ45 occupied · ${s.spare_rj45} spare · ${s.ap_ids.length} AP · ${s.camera_ids.length} cameras</p><p class="note">${s.copper_cut_m} m Ethernet; coordinates X ${fmt(s.x)}, Y ${fmt(s.y)}, Z ${fmt(s.z)} m. Provisional location; room-side access and ventilation required.</p></div>`).join('');
Q('comparison').innerHTML=DATA.choices.map(c=>{let x=R.pairs.find(y=>y.id===c.id);return `<tr class="${x.id===selected?'active':''}"><td>${c.label}</td><td>${x.candidate_ids.join(' + ')}${x.moved_endpoint?' · '+x.moved_endpoint:''}</td><td class="numeric">${x.copper_cut_m}</td><td class="numeric">${x.shed_uplink.cut_m}</td><td class="numeric">${x.inter_switch_fiber.cut_m}</td><td class="numeric">${x.total_dc_one_way_m}</td><td>${x.switches.map(s=>s.rj45_used+'/16').join(' + ')}</td></tr>`}).join('');
Q('legend').innerHTML=p.switches.map((s,i)=>`<span><i class="key ${i?'second':''}"></i>${s.id}</span>`).join('')+'<span><i class="key fiber"></i>10G fiber between switches</span>';
let svg='';for(let z=0;z<=20;z+=2)svg+=`<line x1="0" y1="${z*50}" x2="395" y2="${z*50}" stroke="#e6ece9"/><text x="-10" y="${z*50+4}" text-anchor="end" fill="#60767a" font-size="11">${z}</text>`;
svg+=A.rooms.map(r=>`<polygon points="${points(r.polygon)}" fill="#f4f6f2" stroke="#a8b8b2"/><text x="${r.label[0]*50}" y="${r.label[1]*50}" text-anchor="middle" fill="#60767a" font-size="10">${r.id}</text>`).join('');
svg+=p.cables.map(c=>`<polyline points="${points(c.path_xz)}" fill="none" stroke="${color(c.switch_id)}" stroke-width="${endpoint===c.endpoint?3:1.4}" stroke-dasharray="${c.floor==='garage'?'5 3':'none'}" opacity="${endpoint==='all'||endpoint===c.endpoint?1:.15}"/>`).join('');
svg+=`<polyline points="${points(p.inter_switch_fiber.path_xz)}" fill="none" stroke="#203940" stroke-width="2.5" stroke-dasharray="7 4"/>`;
svg+=D.endpoints.filter(e=>e.floor!=='garage').map(e=>`<circle cx="${e.x*50}" cy="${e.z*50}" r="${e.kind==='ap'?4:3}" fill="${color(p.endpoint_assignment[e.id])}"/><text x="${e.x*50+(e.x>4?-7:7)}" y="${e.z*50+(e.id===__LAC_build_dual_atlas_extra_002__?-17:e.id===__LAC_build_dual_atlas_extra_003__?17:-7)}" text-anchor="${e.x>4?'end':'start'}" fill="#203940" font-size="10">${e.id}</text>`).join('');
svg+=p.switches.map(s=>`<rect x="${s.x*50-6}" y="${s.z*50-6}" width="12" height="12" fill="${color(s.id)}"/><text x="${s.x*50-8}" y="${s.z*50-14}" fill="${color(s.id)}" font-size="14" font-weight="bold">${s.id}</text>`).join('');
const rr=D.garage.roof_route;svg+=`<text x="${rr.roof_entry_xz[0]*50+8}" y="${rr.roof_entry_xz[1]*50+7}__LAC_build_dual_atlas_extra_004__${rr.roof_entry_xz[0]*50}" cy="${rr.roof_entry_xz[1]*50}" r="4" fill="#203940"/>`;
svg+='<text x="160" y="1100" fill="#60767a" font-size="12">X, m →</text><text transform="translate(-34 540) rotate(-90)" fill="#60767a" font-size="12">Z, m → front facade</text>';for(let x=0;x<=8;x+=2)svg+=`<text x="${x*50}" y="1070" font-size="11" fill="#60767a">${x}</text>`;Q('plan').innerHTML=svg;
const garage=p.cables.filter(c=>c.floor==='garage'),out=garage.flatMap(c=>c.outdoor_route_xyz),x0=Math.min(...out.map(v=>v[0])),x1=Math.max(...out.map(v=>v[0])),z0=Math.min(...out.map(v=>v[2])),z1=Math.max(...out.map(v=>v[2]));Q('roofPlan').setAttribute('viewBox',`${x0*50-45} ${z0*50-35} ${(x1-x0)*50+110} ${(z1-z0)*50+90}`);
let roof=garage.map(c=>`<polyline points="${points3(c.outdoor_route_xyz)}" fill="none" stroke="${color(c.switch_id)}" stroke-width="${endpoint===c.endpoint?3:1.5}" opacity="${endpoint==='all'||endpoint===c.endpoint?1:.15}"/>`).join('');for(const [label,v] of [[__LAC_build_dual_atlas_extra_005__,rr.roof_entry_xyz],['Exit',rr.garage_exit_xyz],['Roof edge',rr.eave_xyz]])roof+=`<circle cx="${v[0]*50}" cy="${v[2]*50}" r="3.5" fill="#203940"/><text x="${v[0]*50+7}" y="${v[2]*50+(label==='Exit'?16:-9)}" font-size="10">${label}</text>`;roof+=`<text x="${x0*50}" y="${z1*50+42}" font-size="11">X, m → ${fmt(x0)}–${fmt(x1)}; Z ${fmt(z0)}–${fmt(z1)} m</text>`;Q('roofPlan').innerHTML=roof;
let lower=`<polygon points="${points(DATA.garage_polygon)}" fill="#f4f6f2" stroke="#a8b8b2"/>`+garage.map(c=>`<polyline points="${points3(c.route_xyz.filter(v=>v[1]<0))}" fill="none" stroke="${color(c.switch_id)}" stroke-width="${endpoint===c.endpoint?3:1.5}" opacity="${endpoint==='all'||endpoint===c.endpoint?1:.15}"/>`).join('');lower+=D.endpoints.filter(e=>e.floor==='garage').map(e=>`<circle cx="${e.x*50}" cy="${e.z*50}" r="4" fill="#203940"/><text x="${e.x*50+9}" y="${e.z*50+(e.id===__LAC_build_dual_atlas_080__?-12:e.id===__LAC_build_dual_atlas_081__?1:e.id===__LAC_build_dual_atlas_082__?14:-9)}" font-size="11">${e.id}</text>`).join('');for(let z=14;z<=20;z+=2)lower+=`<text x="65" y="${z*50}" font-size="10">${z}</text>`;for(let x=2;x<=6;x+=2)lower+=`<text x="${x*50}" y="1025" font-size="10">${x}</text>`;lower+='<text x="150" y="1048" font-size="12">X, m →; Z, m down toward garage doors</text>';Q('garagePlan').innerHTML=lower;
Q('schedule').innerHTML=p.cables.map(c=>`<tr tabindex="0" data-id="${c.endpoint}" class="${endpoint===c.endpoint?'active':''}"><td><b>${c.endpoint}</b> · ${esc(c.name)}</td><td>${c.switch_id}</td><td class="numeric">${fmt(c.geometric_m)}</td><td class="numeric">${c.cut_m}</td></tr>`).join('');Q('schedule').querySelectorAll('tr').forEach(t=>{t.onclick=()=>{endpoint=endpoint===t.dataset.id?'all':t.dataset.id;render()};t.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();t.click()}}});
let cable=p.cables.find(c=>c.endpoint===endpoint);Q('detail').textContent=cable?`${cable.endpoint} → ${cable.switch_id}: attic ${fmt(cable.attic_m)} m; rise ${fmt(cable.up_m)} m; drop ${fmt(cable.down_m)} m; `+(cable.floor==='garage'?`roof entry ${fmt(cable.roof_entry_m)} m; roof ${fmt(cable.roof_m)} m; exterior wall ${fmt(cable.exterior_m)} m; lower horizontal ${fmt(cable.garage_m)} m.`:`external tail ${fmt(cable.external_tail_m)} m.`):__LAC_build_dual_atlas_083__;
Q('topology').textContent=`Shed → ${p.shed_uplink.entry_switch_id}: ${p.shed_uplink.cut_m} m LAN fiber to cut. ${p.inter_switch_fiber.source_id} ↔ ${p.inter_switch_fiber.target_id}: ${p.inter_switch_fiber.cut_m} m of separate indoor fiber. The entry switch uses both SFP+ ports; the second switch retains one spare SFP+.`;
renderPorts();renderPower();}
function renderPorts(){let p=pair();Q('portTables').innerHTML=p.switches.map((s,i)=>{const grouping=P.groupings.find(g=>g.plan_id===selected&&g.switch_id===s.id),groups=grouping.groups;let rows=[];for(const group of groups){for(let port=group.group_id===1?1:9;port<=(group.group_id===1?8:16);port++){const slot=group.ports.find(x=>x.port===port);let id=slot?.endpoint_id;let e=D.endpoints.find(x=>x.id===id);rows.push(`<tr><td>${port}</td><td>${group.group_id}</td><td>${id?esc(id)+' · '+esc(e?.name||id):'Spare RJ45'}</td></tr>`)}}const entry=s.id===p.shed_uplink.entry_switch_id;rows.push(`<tr><td>SFP+1</td><td>—</td><td>Indoor 10G fiber → ${p.switches.find(x=>x.id!==s.id).id}</td></tr>`);rows.push(`<tr><td>SFP+2</td><td>—</td><td>${entry?__LAC_build_dual_atlas_084__:'Spare SFP+'}</td></tr>`);return `<div class="sw ${i?'second':''}"><h3>${s.id}: ${s.rj45_used} runs + ${s.spare_rj45} spare</h3><p class="note">Fixed assignment at ${grouping.design_camera_pse_w} W PSE per camera.</p><table><thead><tr><th>Port</th><th>Group</th><th>Purpose</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`}).join('')}
function renderPower(){let p=pair(),vs=Number(Q('dcSource').value),temp=Number(Q('dcTemp').value),camera=Number(Q('dcCamera').value);let rows=P.scenarios.filter(x=>x.plan_id===selected&&x.source_voltage_v===vs&&x.temperature_c===temp&&x.camera_pse_scenario_w===camera);Q('dcCards').innerHTML=rows.map((x,i)=>{let b=P.baselines.find(y=>y.plan_id===selected&&y.switch_id===x.switch_id),grouping=P.groupings.find(y=>y.plan_id===selected&&y.switch_id===x.switch_id);return `<div class="sw ${i?'second':''}"><h3>${x.switch_id} · ${b.one_way_design_m} m AWG12 one-way</h3><p><b>${x.switch_voltage_v.toFixed(2)} V</b> at switch · ${x.current_a.toFixed(2)} A<br>Drop ${x.voltage_drop_v.toFixed(2)} V · losses ${x.loss_w.toFixed(2)} W<br>Modeled load ${x.switch_load_w.toFixed(1)} W</p><p class="${x.known_scope_valid?'pass':'warning'}">${x.known_scope_valid?'Modeled loads pass the limits.':'Modeled loads do not pass all limits.'} Input 48–57 V: ${x.input_voltage_valid?'yes':'no'}; PoE groups: ${x.poe_groups_valid?'yes':'no'}; individual ports: ${x.poe_per_port_valid?'yes':'no'}; total current: ${x.poe_total_valid?'yes':'no'}.</p><p class="note">${x.groups.map(g=>`Group ${g.group_id}: ${g.known_pse_w.toFixed(1)} W PSE, ${g.known_current_a.toFixed(2)} / 1.40 A`).join('<br>')}</p><p class="note">Unbudgeted loads: ${grouping.unbudgeted_endpoint_ids.join(', ')||'check all device datasheets'}. Full budget: unconfirmed.</p></div>`}).join('');let e=P.energy_combined.find(x=>x.plan_id===selected&&x.source_voltage_v===vs&&x.temperature_c===temp&&x.camera_pse_scenario_w===camera);Q('dcEnergy').textContent=`Two house feeders combined: ${e.battery_power_w.toFixed(1)} W at battery, ${e.daily_kwh.toFixed(2)} kWh per day in the selected mode; ${e.feeder_loss_w.toFixed(2)} W feeder losses. `+((vs<DATA.battery_minimum_v||vs>56.1)?__LAC_build_dual_atlas_088__:'');const limits=P.uniform_camera_limits.filter(x=>x.plan_id===selected&&x.source_voltage_v===vs&&x.temperature_c===temp),bounds=P.unbudgeted_headroom_bounds.filter(x=>x.plan_id===selected&&x.source_voltage_v===vs&&x.temperature_c===temp&&x.camera_pse_scenario_w===camera);Q('dcLimits').innerHTML=limits.length?`<h3>Theoretical limits of the selected model</h3><p class="note">Equal power per camera, fixed ports, other unknown loads excluded: ${limits.map(x=>x.switch_id+' up to '+x.fixed_map_uniform_camera_limit_pse_w.toFixed(2)+' W PSE/camera').join('; ')}. This is a mathematical boundary without operating margin, internal PSE drop or actual camera verification.</p>`:'';if(bounds.length)Q('dcLimits').innerHTML+=`<table><thead><tr><th>Switch / group</th><th>Upper bound on additional load, W PSE</th></tr></thead><tbody>${bounds.map(x=>`<tr><td>${x.switch_id} / ${x.group_id}</td><td>${(x.additional_pse_upper_bound_w===null?__LAC_build_dual_atlas_090__:x.additional_pse_upper_bound_w.toFixed(2))}</td></tr>`).join('')}</tbody></table><p class="note">These bounds are not additive: each adds load to only one group while holding all others fixed. This is not approved headroom; ports and actual power of new loads are unverified.</p>`}
Q('inventoryLinks').innerHTML=DATA.inventory_links.map(x=>`<a href="${esc(x.url)}">${esc(x.name)}</a>`).join(' · ');
render();
</script></html>'''
    html=inputs.interpolate(html,{'__DATA__':js,'__GALLERY__':'\n'.join(gallery),'__BATTERY_MIN__':str(power_design['battery']['minimum_v'])})
    deep_ready=(R/'data/final-decision.json').exists()
    if deep_ready:
        html=html.replace('<main>', context['build_dual_atlas_extra_020'], 1).replace('CURRENT DESIGN', 'BASELINE COMPARISON')
    (R/('route-explorer.html' if deep_ready else 'atlas.html')).write_text(html)
    # Canvas is generated below from the same embedded payload.
    canvas_template=r'''import { useState, useHostTheme, H1, H2, Text, Row, Button, Table, Select, Stat, Link, BarChart } from "cursor/canvas";
const DATA=__DATA__;
export default function DualHouseFiberAtlas(){
 const t=useHostTheme();const [choice,setChoice]=useState(DATA.default_pair),[point,setPoint]=useState("all");
 const [source,setSource]=useState(String(DATA.battery_minimum_v)),[temperature,setTemperature]=useState("60"),[camera,setCamera]=useState("10");
 const d=DATA.design,r=DATA.dual,pr=DATA.power,p=r.pairs.find(x=>x.id===choice)!;
 const colors=[t.accent.primary,t.text.secondary];const color=(id:string)=>colors[p.candidate_ids.indexOf(id)];
 const pts=(path:number[][])=>path.map(q=>q.map(v=>v*50).join(",")).join(" ");const pts3=(path:number[][])=>pts(path.map(q=>[q[0],q[2]]));
 const dc=pr.scenarios.filter(x=>x.plan_id===choice&&x.source_voltage_v===Number(source)&&x.temperature_c===Number(temperature)&&x.camera_pse_scenario_w===Number(camera));
 const energy=pr.energy_combined.find(x=>x.plan_id===choice&&x.source_voltage_v===Number(source)&&x.temperature_c===Number(temperature)&&x.camera_pse_scenario_w===Number(camera))!;
 const limits=pr.uniform_camera_limits.filter(x=>x.plan_id===choice&&x.source_voltage_v===Number(source)&&x.temperature_c===Number(temperature));
 const bounds=pr.unbudgeted_headroom_bounds.filter(x=>x.plan_id===choice&&x.source_voltage_v===Number(source)&&x.temperature_c===Number(temperature)&&x.camera_pse_scenario_w===Number(camera));
 const picked=p.cables.find(x=>x.endpoint===point),garage=p.cables.filter(x=>x.floor==="garage"),rr=d.garage.roof_route;
 const outdoor=garage.flatMap(x=>x.outdoor_route_xyz),minX=Math.min(...outdoor.map(q=>q[0])),maxX=Math.max(...outdoor.map(q=>q[0])),minZ=Math.min(...outdoor.map(q=>q[2])),maxZ=Math.max(...outdoor.map(q=>q[2]));
 return <div style={{padding:24,background:t.bg.editor,color:t.text.primary}}>
 <H1>Two house netPower 16P switches + a third in the shed</H1>
 <Text>__LAC_build_dual_atlas_091__</Text>
 <Row gap={24}><Stat value=__LAC_build_dual_atlas_extra_007__ label=__LAC_build_dual_atlas_092__/><Stat value=__LAC_build_dual_atlas_extra_008__ label="Required runs"/><Stat value=__LAC_build_dual_atlas_extra_009__ label=__LAC_build_dual_atlas_094__/></Row>
 <Text>__LAC_build_dual_atlas_095__</Text>
 <Text>__LAC_build_dual_atlas_096__ {DATA.battery_minimum_v} __LAC_build_dual_atlas_097__</Text>
 <H2>__LAC_build_dual_atlas_098__</H2>
 <Row gap={8}>{DATA.choices.map(c=><Button key={c.key} variant={choice===c.id?"primary":"secondary"} onClick={()=>setChoice(c.id)}>{c.label} · {r.pairs.find(x=>x.id===c.id)!.candidate_ids.join(" + ")}</Button>)}</Row>
 <Select value={choice} onChange={setChoice} options={r.ranked_pair_ids.map(id=>{const x=r.pairs.find(y=>y.id===id)!;return {value:id,label:`${x.candidate_ids.join(" + ")}${"moved_endpoint" in x?" · transfer "+x.moved_endpoint:" · geometry"} · ${x.copper_cut_m} m Ethernet`}})}/>
 <Text size="small" tone="secondary">__LAC_build_dual_atlas_101__</Text>
 <Row gap={24}><Stat value={`${p.copper_cut_m} m`} label="Ethernet to cut"/><Stat value={`${p.shed_uplink.cut_m} m`} label=__LAC_build_dual_atlas_103__/><Stat value={`${p.inter_switch_fiber.cut_m} m`} label=__LAC_build_dual_atlas_104__/><Stat value={`${p.total_dc_one_way_m} m`} label="Two DC feeders, one-way"/></Row>
 <Table headers={["Option","Pair","Ethernet, m",__LAC_build_dual_atlas_107__,"Indoor fiber, m","DC one-way, m","RJ45"]} rows={DATA.choices.map(c=>{const x=r.pairs.find(y=>y.id===c.id)!;return [c.label,x.candidate_ids.join(" + "),x.copper_cut_m,x.shed_uplink.cut_m,x.inter_switch_fiber.cut_m,x.total_dc_one_way_m,x.switches.map(s=>`${s.rj45_used}/16`).join(" + ")]})}/>
 <Text size="small" tone="secondary">__LAC_build_dual_atlas_110__ {p.total_dc_conductor_m} __LAC_build_dual_atlas_111__</Text>
 <Table headers={[__LAC_build_dual_atlas_112__,__LAC_build_dual_atlas_113__,"AP / cameras","Ethernet, m"]} rows={p.switches.map(s=>[`${s.id} · ${s.name}`,`${s.rj45_used} / ${s.spare_rj45}`,`${s.ap_ids.length} / ${s.camera_ids.length}`,s.copper_cut_m])}/>
 <Text>__LAC_build_dual_atlas_116__ {p.shed_uplink.entry_switch_id}; then {p.inter_switch_fiber.source_id} ↔ {p.inter_switch_fiber.target_id}__LAC_build_dual_atlas_118__</Text>
 <Select value={point} onChange={setPoint} options={[{value:"all",label:__LAC_build_dual_atlas_119__},...d.endpoints.map(e=>({value:e.id,label:`${e.id} · ${e.name}`}))]}/>
 <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(320px,1fr))",gap:24,alignItems:"start",marginTop:20}}><div>
 <H2>Attic assignments</H2><Text size="small" tone="secondary">Accent: {p.switches[0].id}; gray: {p.switches[1].id}__LAC_build_dual_atlas_123__</Text>
 <svg viewBox="-45 -30 475 1140" role="img" aria-label=__LAC_build_dual_atlas_124__ style={{width:"100%",maxHeight:900}}>
 {Array.from({length:11},(_,i)=><g key={i}><line x1={0} y1={i*100} x2={395} y2={i*100} stroke={t.stroke.tertiary}/><text x={-10} y={i*100+4} fontSize={11} textAnchor="end" fill={t.text.secondary}>{i*2}</text></g>)}
 {DATA.architecture.rooms.map(room=><g key={room.id}><polygon points={pts(room.polygon)} fill={t.fill.quaternary} stroke={t.stroke.primary}/><text x={room.label[0]*50} y={room.label[1]*50} textAnchor="middle" fontSize={10} fill={t.text.secondary}>{room.id}</text></g>)}
 {p.cables.map(c=><polyline key={c.endpoint} points={pts(c.path_xz)} fill="none" stroke={color(c.switch_id)} strokeWidth={point===c.endpoint?3:1.4} strokeDasharray={c.floor==="garage"?"5 3":undefined} opacity={point==="all"||point===c.endpoint?1:.15}/>)}
 <polyline points={pts(p.inter_switch_fiber.path_xz)} fill="none" stroke={t.text.primary} strokeWidth={2.5} strokeDasharray="7 4"/>
 {d.endpoints.filter(e=>e.floor!=="garage").map(e=><g key={e.id}><circle cx={e.x*50} cy={e.z*50} r={e.kind==="ap"?4:3} fill={color(p.endpoint_assignment[e.id as keyof typeof p.endpoint_assignment])}/><text x={e.x*50+(e.x>4?-7:7)} y={e.z*50+(e.id===__LAC_build_dual_atlas_extra_010__?-17:e.id===__LAC_build_dual_atlas_extra_011__?17:-7)} textAnchor={e.x>4?"end":"start"} fontSize={10} fill={t.text.primary}>{e.id}</text></g>)}
 {p.switches.map(s=><g key={s.id}><rect x={s.x*50-6} y={s.z*50-6} width={12} height={12} fill={color(s.id)}/><text x={s.x*50-8} y={s.z*50-14} fontSize={14} fill={color(s.id)}>{s.id}</text></g>)}
 <circle cx={rr.roof_entry_xz[0]*50} cy={rr.roof_entry_xz[1]*50} r={4} fill={t.text.primary}/><text x={rr.roof_entry_xz[0]*50+8} y={rr.roof_entry_xz[1]*50+7} fontSize={11} fill={t.text.primary}>__LAC_build_dual_atlas_125__</text>
 {[0,2,4,6,8].map(x=><text key={x} x={x*50} y={1070} fontSize={11} fill={t.text.secondary}>{x}</text>)}<text x={155} y={1100} fontSize={12} fill={t.text.secondary}>X, m →</text><text transform=__LAC_build_dual_atlas_127__ fontSize={12} fill={t.text.secondary}>__LAC_build_dual_atlas_128__</text></svg>
 <H2>__LAC_build_dual_atlas_129__</H2><svg viewBox={`${minX*50-45} ${minZ*50-35} ${(maxX-minX)*50+110} ${(maxZ-minZ)*50+90}`} role="img" aria-label=__LAC_build_dual_atlas_130__ style={{width:"100%",maxHeight:420}}>
 {garage.map(c=><polyline key={c.endpoint} points={pts3(c.outdoor_route_xyz)} fill="none" stroke={color(c.switch_id)} strokeWidth={point===c.endpoint?3:1.5} opacity={point==="all"||point===c.endpoint?1:.15}/>)}
 {[{label:__LAC_build_dual_atlas_extra_012__,v:rr.roof_entry_xyz},{label:"Exit",v:rr.garage_exit_xyz},{label:"Roof edge",v:rr.eave_xyz}].map(({label,v})=><g key={label}><circle cx={v[0]*50} cy={v[2]*50} r={3.5} fill={t.text.primary}/><text x={v[0]*50+7} y={v[2]*50+(label==="Exit"?16:-9)} fontSize={10} fill={t.text.primary}>{label}</text></g>)}<text x={minX*50} y={maxZ*50+42} fontSize={11} fill={t.text.secondary}>X {minX.toFixed(1)}–{maxX.toFixed(1)} m →; Z {minZ.toFixed(1)}–{maxZ.toFixed(1)} m ↓</text></svg>
 <Text size="small" tone="secondary">__LAC_build_dual_atlas_134__</Text>
 <H2>__LAC_build_dual_atlas_135__</H2><svg viewBox="35 620 380 440" role="img" aria-label=__LAC_build_dual_atlas_136__ style={{width:"100%",maxHeight:420}}>
 <polygon points={pts(DATA.garage_polygon)} fill={t.fill.quaternary} stroke={t.stroke.primary}/>
 {garage.map(c=><polyline key={c.endpoint} points={pts3(c.route_xyz.filter(v=>v[1]<0))} fill="none" stroke={color(c.switch_id)} strokeWidth={point===c.endpoint?3:1.5} opacity={point==="all"||point===c.endpoint?1:.15}/>)}
 {d.endpoints.filter(e=>e.floor==="garage").map(e=><g key={e.id}><circle cx={e.x*50} cy={e.z*50} r={4} fill={t.text.primary}/><text x={e.x*50+9} y={e.z*50+(e.id===__LAC_build_dual_atlas_137__?-12:e.id===__LAC_build_dual_atlas_138__?1:e.id===__LAC_build_dual_atlas_139__?14:-9)} fontSize={11} fill={t.text.primary}>{e.id}</text></g>)}{[14,16,18,20].map(z=><text key={z} x={65} y={z*50} fontSize={10} fill={t.text.secondary}>{z}</text>)}{[2,4,6].map(x=><text key={x} x={x*50} y={1025} fontSize={10} fill={t.text.secondary}>{x}</text>)}<text x={150} y={1048} fontSize={12} fill={t.text.secondary}>__LAC_build_dual_atlas_140__</text></svg>
 <Text size="small" tone="secondary">__LAC_build_dual_atlas_141__</Text>
 </div><div><H2>Cables for the selected pair</H2><Table headers={["Endpoint","Switch","Geom., m","Cut, m"]} rows={p.cables.map(c=>[`${c.endpoint} · ${c.name}`,c.switch_id,c.geometric_m.toFixed(1),c.cut_m])}/>
 {picked&&<Text size="small" tone="secondary">{picked.endpoint} → {picked.switch_id}: attic {picked.attic_m.toFixed(1)} m; rise {picked.up_m.toFixed(1)} m; drop {picked.down_m.toFixed(1)} m; {picked.floor==="garage"?`roof entry ${picked.roof_entry_m.toFixed(1)} m, roof ${picked.roof_m.toFixed(1)} m, exterior wall ${picked.exterior_m.toFixed(1)} m, lower horizontal ${picked.garage_m.toFixed(1)} m`:`external tail ${picked.external_tail_m.toFixed(1)} m`}.</Text>}
 <H2>Total Ethernet cut length</H2><BarChart categories={DATA.choices.map(c=>r.pairs.find(x=>x.id===c.id)!.candidate_ids.join(" + "))} series={[{name:"Ethernet, m",data:DATA.choices.map(c=>r.pairs.find(x=>x.id===c.id)!.copper_cut_m),tone:"info"}]} horizontal height={190} valueSuffix=" m"/><Text size="small" tone="secondary">__LAC_build_dual_atlas_149__</Text>
 </div></div>
 <H2>Two separate DC feeders</H2><Text>__LAC_build_dual_atlas_151__ __BATTERY_MIN____LAC_build_dual_atlas_152__</Text>
 <Row gap={16}><div><Text size="small">__LAC_build_dual_atlas_153__</Text><Select value={source} onChange={setSource} options={pr.parameters.source_voltages_v.map(v=>({value:String(v),label:String(v)+(v<DATA.battery_minimum_v||v>pr.parameters.battery_charge_upper_v?__LAC_build_dual_atlas_154__:"")}))}/></div><div><Text size="small">Conductor, °C</Text><Select value={temperature} onChange={setTemperature} options={pr.parameters.temperatures_c.map(v=>({value:String(v),label:String(v)}))}/></div><div><Text size="small">Each camera, assumed W PSE</Text><Select value={camera} onChange={setCamera} options={pr.parameters.camera_pse_scenarios_w.map(v=>({value:String(v),label:String(v)}))}/></div></Row>
 <Table headers={["Switch","Feeder, m","Load, W","Input, V","Current, A","Drop, V","Losses, W","Model passes"]} rows={dc.map(x=>[x.switch_id,pr.baselines.find(b=>b.plan_id===choice&&b.switch_id===x.switch_id)!.one_way_design_m,x.switch_load_w.toFixed(1),x.switch_voltage_v.toFixed(2),x.current_a.toFixed(2),x.voltage_drop_v.toFixed(2),x.loss_w.toFixed(2),x.known_scope_valid?"estimated loads only":"no"])}/>
 <Table headers={["Switch / group","Assumed PSE, W","Current / limit, A","Group limit"]} rows={dc.flatMap(x=>x.groups.map(g=>[`${x.switch_id} / ${g.group_id}`,g.known_pse_w.toFixed(1),`${g.known_current_a.toFixed(2)} / 1.40`,g.known_current_valid?"passes for model":"fails"]))}/>
 {(Number(source)<DATA.battery_minimum_v||Number(source)>pr.parameters.battery_charge_upper_v)&&<Text>__LAC_build_dual_atlas_164__</Text>}
 <Text>__LAC_build_dual_atlas_165__ {energy.battery_power_w.toFixed(1)} __LAC_build_dual_atlas_166__ {energy.daily_kwh.toFixed(2)} kWh per day in selected mode, losses {energy.feeder_loss_w.toFixed(2)} __LAC_build_dual_atlas_168__</Text>
 <Text size="small" tone="secondary">__LAC_build_dual_atlas_169__</Text>
 <Table headers={["Switch","Unbudgeted loads","Voltage / groups / port / total current"]} rows={dc.map(x=>[x.switch_id,pr.groupings.find(g=>g.plan_id===choice&&g.switch_id===x.switch_id)!.unbudgeted_endpoint_ids.join(", ")||"check datasheets",[x.input_voltage_valid,x.poe_groups_valid,x.poe_per_port_valid,x.poe_total_valid].map(v=>v?"yes":"no").join(" / ")])}/>
 {limits.length>0&&<div><H2>Theoretical limit for equal cameras</H2><Table headers={["Switch","Limit at fixed ports, W PSE/camera"]} rows={limits.map(x=>[x.switch_id,x.fixed_map_uniform_camera_limit_pse_w.toFixed(2)])}/><Text size="small" tone="secondary">Mathematical boundary without operating margin. Other unknown loads and internal PSE drop are excluded.</Text></div>}
 {bounds.length>0&&<div><Table headers={["Switch / group","Additional load: upper bound, W PSE"]} rows={bounds.map(x=>[`${x.switch_id} / ${x.group_id}`,(x.additional_pse_upper_bound_w===null?__LAC_build_dual_atlas_178__:x.additional_pse_upper_bound_w.toFixed(2))])}/><Text size="small" tone="secondary">__LAC_build_dual_atlas_179__</Text></div>}
 <Text>__LAC_build_dual_atlas_180__</Text>
 <Text size="small" tone="secondary">__LAC_build_dual_atlas_181__</Text>
 <H2>Ports and fixed PoE allocation</H2><Text>__LAC_build_dual_atlas_183__</Text>
 {p.switches.map(s=>{const g=pr.groupings.find(x=>x.plan_id===choice&&x.switch_id===s.id)!;const ports=g.groups.flatMap(gr=>Array.from({length:8},(_,i)=>{const port=(gr.group_id===1?1:9)+i,slot=gr.ports.find(q=>q.port===port),e=slot?d.endpoints.find(q=>q.id===slot.endpoint_id):undefined;return [String(port),String(gr.group_id),slot?`${slot.endpoint_id} · ${e?.name||slot.endpoint_id}`:"Spare RJ45"]}));ports.push(["SFP+1","—",`Indoor fiber → ${p.switches.find(x=>x.id!==s.id)!.id}`],["SFP+2","—",s.id===p.shed_uplink.entry_switch_id?__LAC_build_dual_atlas_184__:"Spare SFP+"]);return <div key={s.id}><H2>{s.id}: {s.rj45_used} occupied / {s.spare_rj45} spare</H2><Text size="small" tone="secondary">Fixed assignment at {g.design_camera_pse_w} W PSE per camera.</Text><Table headers={["Port","Group","Purpose"]} rows={ports}/></div>})}
 <H2>Cameras, materials and limitations</H2><Text>__LAC_build_dual_atlas_190__</Text>
 <Text>__LAC_build_dual_atlas_191__</Text>
 <Text>__LAC_build_dual_atlas_192__</Text>
 <H2>__LAC_build_dual_atlas_193__</H2><Text>__LAC_build_dual_atlas_194__ __FIGURE_COUNT__ __LAC_build_dual_atlas_195__</Text>
 <Row gap={16}><Link href="https://github.com/4alvit/house-fiber-atlas">__LAC_build_dual_atlas_196__</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/atlas.html">Standalone interactive atlas</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/single-switch-comparison.html">__LAC_build_dual_atlas_198__</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/dual-switch-port-schedule.csv">CSV ports</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/dual-power-scenarios.csv">CSV DC scenarios</Link></Row>
 </div>;
}
'''
    canvas=inputs.interpolate(canvas_template,{'__DATA__':js,'__FIGURE_COUNT__':str(len(gallery)),'__BATTERY_MIN__':str(power_design['battery']['minimum_v'])})
    if deep_ready:
        canvas=canvas.replace('<H1>Two house netPower 16P switches + a third in the shed</H1>', context['build_dual_atlas_extra_019'])
    name='route-explorer.canvas.tsx' if deep_ready else 'house-fiber-atlas.canvas.tsx'
    (R/name).write_text(canvas)
    print(f'Built dual atlas and Canvas: {len(dual["pairs"])} pairs, {len(power["scenarios"])} feeder scenarios, {len(gallery)} figures.')


if __name__ == '__main__':
    from legacy_atlas_inputs import run
    from build_atlas import build as full_bundle
    run(full_bundle)
