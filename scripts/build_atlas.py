import json


def build(inputs):
    from html import escape
    from pathlib import Path
    R=inputs.root
    context=inputs.context
    a=json.loads((R/'source/architecture.json').read_text());d=json.loads((R/'data/design.json').read_text());r=json.loads((R/'data/results.json').read_text())
    inventory=json.loads((R/'data/inventory.json').read_text())
    power=json.loads((R/'data/power-design.json').read_text())
    power_results=json.loads((R/'data/power-results.json').read_text())
    assert power_results['parameters']==power, 'Power design/results are out of sync; recalculate first.'
    garage=json.loads((R/'source/garage-context.json').read_text())
    endpoint_ids={e['id'] for e in d['endpoints']}
    assert power['switch']['required_copper_lines']==len(endpoint_ids), 'Power port metadata and endpoint count differ; rebuild synchronized data first.'
    for candidate in r['summary']:
     rows=[row for row in r['cables'] if row['candidate']==candidate['id']]
     assert {row['endpoint'] for row in rows}==endpoint_ids, 'Design/results are out of sync; recalculate before building atlas.'
     assert sum(row['cut_m'] for row in rows)==candidate['copper_cut_m']
    best=min(r['summary'],key=lambda row:row['copper_cut_m'])
    v1=next(row for row in r['summary'] if row['id']==context['build_atlas_306'])
    ui={'line_count':len(d['endpoints']),'garage_count':sum(e.get('floor')=='garage' for e in d['endpoints']),
        'target_spare_ports':24-len(d['endpoints']),'actual_copper_ports':power['switch']['rj45_ports'],'actual_port_deficit':max(0,len(d['endpoints'])-power['switch']['rj45_ports']),'minimum_id':best['id'],'minimum_cut_m':best['copper_cut_m'],
        'v1_premium_m':v1['copper_cut_m']-best['copper_cut_m'],
        'camera_count':sum(e['kind']=='camera' for e in d['endpoints']),
        'additional_camera_count':sum(e['id'].startswith('C') for e in d['endpoints']),
        'upper_count':sum(e.get('floor')!='garage' for e in d['endpoints'])}
    # Match export_schedules.py: APs first, then upper-floor IDs, then garage IDs.
    ordered_ends=(sorted((e for e in d['endpoints'] if e['kind']=='ap'),key=lambda e:e['id'])
                  +sorted((e for e in d['endpoints'] if e['kind']!='ap' and e.get('floor')!='garage'),key=lambda e:e['id'])
                  +sorted((e for e in d['endpoints'] if e.get('floor')=='garage'),key=lambda e:e['id']))
    assert len(ordered_ends)<=24
    port_schedule=[{'port':str(i),'endpoint':e['id'],'name':e['name']} for i,e in enumerate(ordered_ends,1)]
    port_schedule += [{'port':str(i),'endpoint':'SPARE','name':'Spare RJ45 in target option'} for i in range(len(ordered_ends)+1,25)]
    port_schedule += [{'port':'SFP+1','endpoint':'SHED','name':'Target 10G BiDi uplink to shed'},
                      {'port':'SFP+2','endpoint':'SPARE','name':'Spare SFP+; not a copper RJ45'}]
    camera_notes={
     context['build_atlas_288']:context['build_atlas_294'],
     context['build_atlas_289']:context['build_atlas_295'],
     context['build_atlas_290']:context['build_atlas_296'],
     context['build_atlas_291']:context['build_atlas_297'],
     context['build_atlas_292']:context['build_atlas_298'],
     context['build_atlas_293']:context['build_atlas_extra_013']}
    additional_cameras=[{**e,'display_note':camera_notes.get(e['id'],'Position is provisional.')} for e in d['endpoints'] if e['id'].startswith('C')]
    material_text={
     'FIBER-01':(context['build_atlas_extra_014'],context['build_atlas_300'],
                 context['build_atlas_301']),
     'COPPER-01':(context['build_atlas_extra_015'],context['build_atlas_302'],
                  context['build_atlas_303']),
     'OPTICS-01':(context['build_atlas_extra_016'],context['build_atlas_304'],
                  context['build_atlas_305'])}
    materials=[{'id':item['id'],'title':material_text[item['id']][0],
                'confirmed':material_text[item['id']][1],'decision':material_text[item['id']][2],
                'url':item['url'],'order_date':item['order_date']} for item in inventory['items'] if item['id'] in material_text]
    payload={'architecture':a,'design':d,'results':{k:v for k,v in r.items() if k!='grid'},'ui':ui,
             'garage_context':{key:garage[key] for key in ('garage_polygon_xz_m','elevations')},
             'roof_route':d['garage']['roof_route'],
             'inventory':inventory,'materials':materials,'power':power,'port_schedule':port_schedule,'additional_cameras':additional_cameras,
             'power_results':{key:power_results[key] for key in ('baselines','scenarios','energy_examples','voltage_windows')}}
    js=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    gallery=[]
    for p in sorted((R/'figures').glob('*.svg')):
     svg=p.read_text();svg=svg[svg.index('<svg'):]
     gallery.append('<details><summary>'+{'01':'Three options at the same scale','02':'Recommended routing and schedule','03':context['build_atlas_309'],'04':'Fiber: yard and vertical section','05':'Initial radio plan','06':context['build_atlas_311'],'07':'3D-routes including drops','08':context['build_atlas_312'],'09':context['build_atlas_extra_019'],'10':context['build_atlas_314'],'11':context['build_atlas_315'],'12':'DC: voltage drop, power and margin','13':context['build_atlas_extra_020']}.get(p.name[:2],p.stem)+'</summary>'+svg+'</details>')
    template=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>__LAC_build_atlas_001__</title>
<style>
:root{--bg:#f5f5f0;--ink:#203940;--muted:#61777c;--accent:#007c83;--line:#d6dfdd}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1340px;margin:auto;padding:42px 32px}h1{font-size:42px;line-height:1.08;max-width:850px;margin:12px 0 20px;letter-spacing:-1.5px}h2{font-size:24px;margin:24px 0 12px}h3{font-size:18px;margin:0 0 10px}.eyebrow{font:12px monospace;letter-spacing:2px;color:var(--muted)}.lead{font-size:20px;max-width:900px}.tag{display:inline-block;color:var(--accent);font-size:13px;font-weight:700}.top{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:end;border-bottom:1px solid var(--line);padding-bottom:24px}.decision{border-left:3px solid var(--accent);padding:14px 20px;background:#e8efec}.decision p{margin:0}.options{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:22px 0}.options button{font:inherit;text-align:left;border:1px solid var(--line);background:transparent;color:var(--ink);padding:17px;cursor:pointer;line-height:1.5}.options button[aria-pressed=true]{border:2px solid var(--accent);background:#e7efec;padding:16px}.options strong{display:block}.options small{color:var(--muted)}.layout{display:grid;grid-template-columns:minmax(320px,.8fr) minmax(470px,1.2fr);gap:32px}.plan{background:white;padding:15px;border:1px solid var(--line)}svg{max-width:100%;height:auto;display:block}#plan{width:100%;max-height:950px}label{display:block;color:var(--muted);font-size:13px;margin:12px 0 5px}select{font:inherit;max-width:100%;padding:8px;border:1px solid var(--line);background:white;color:var(--ink)}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:15px 0 25px}.stat{border-bottom:2px solid var(--line);padding:12px 0}.stat strong{font-size:29px;line-height:1.2;display:block;color:var(--accent)}.stat span{font-size:12px;color:var(--muted)}table{border-collapse:collapse;width:100%;font-size:13px}th{text-align:left;color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.5px}td,th{padding:9px 6px;border-bottom:1px solid var(--line)}td:nth-last-child(-n+3),th:nth-last-child(-n+3){text-align:right}.port-table td,.port-table th{text-align:left}tr.active{background:#dfece9}tbody tr{cursor:pointer}p.note{color:var(--muted);font-size:12px}.section{border-top:1px solid var(--line);padding:20px 0;margin-top:24px}.columns{display:grid;grid-template-columns:1fr 1fr;gap:35px}details{border-top:1px solid var(--line);padding:18px 0}summary{font-size:20px;cursor:pointer}details svg{margin:20px auto;max-height:1400px}.sources a,a{color:var(--accent)}footer{color:var(--muted);border-top:1px solid var(--line);margin-top:30px;padding-top:15px;font-size:12px}@media(max-width:850px){main{padding:20px}h1{font-size:32px}.top,.layout,.columns{grid-template-columns:1fr}.options{grid-template-columns:1fr}.plan{max-width:500px;margin:auto}.stats{gap:8px}.stat strong{font-size:25px}.table-wrap{overflow:auto}}@media print{details{display:block}details:not([open])>*{display:block}button,select,input{display:none}.layout{grid-template-columns:1fr 1.2fr}body{background:white}h1{font-size:28px}.section{break-inside:avoid}}
</style><main>
<div class="eyebrow">__LAC_build_atlas_002__</div><div class="top"><div><h1>The home network starts<br>__LAC_build_atlas_004__</h1><p class="lead">__LINES__ required lines: __UPPER_LINES__ upstairs and __GARAGE_LINES__ __LAC_build_atlas_007__ __CAMERA_COUNT__ cameras in total, including __NEW_CAMERAS__ additional PoE cameras. AT&T__LAC_build_atlas_010__</p></div><div class="decision"><span class="tag">__LAC_build_atlas_011__</span><p>__LAC_build_atlas_012__ __PREMIUM__ m more copper to cut than __MINIMUM__. For the current set of lines, the minimum among three options is __MINIMUM__, __MINIMUM_CUT__ m.</p></div></div>
<section class="section columns"><div><span class="tag">POWER / DIRECT DC WITHOUT INVERTER</span><h2>__LAC_build_atlas_017__</h2><p>__LAC_build_atlas_018__</p><p>The high-voltage input requires <b>__LAC_build_atlas_020__</b>__LAC_build_atlas_021__ __BATTERY_MIN__ V. The separate BMS protection threshold is not yet verified. Cable drop reduces the lower margin; the charge ceiling does not verify absence of transients.</p><p>__LAC_build_atlas_023__</p><p>__LAC_build_atlas_024__</p><p>__LAC_build_atlas_025__</p></div><div><span class="tag">TWO LIMITS OF THE EXISTING SWITCH</span><h2>__LAC_build_atlas_027__</h2><p>__LAC_build_atlas_028__ <b>__LAC_build_atlas_029__</b>. For __LINES__ copper lines, __PORT_DEFICIT__ __LAC_build_atlas_032__</p><p>__LAC_build_atlas_033__</p><p>__LAC_build_atlas_034__ <b>__LAC_build_atlas_035__</b>__LAC_build_atlas_036__ <b>__LAC_build_atlas_037__</b>__LAC_build_atlas_038__</p><p class="note"><a href="https://mikrotik.com/product/netpower_16p">__LAC_build_atlas_039__</a> · <a href="https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2B16P">Manual</a>__LAC_build_atlas_041__</p></div></section>
<section class="section"><h2>__LAC_build_atlas_042__ <span id="dcCandidate">__LAC_build_atlas_043__</span></h2><p>__LAC_build_atlas_044__</p><div class="columns"><div><label for="dcSource">__LAC_build_atlas_045__</label><select id="dcSource"></select><label for="dcLoad">Total power at switch input, W</label><select id="dcLoad"></select><label for="dcTemp">Copper conductor temperature, °C</label><select id="dcTemp"></select></div><div><div class="stats"><div class="stat"><strong id="dcVoltage"></strong><span>at switch input</span></div><div class="stat"><strong id="dcDrop"></strong><span>voltage drop</span></div><div class="stat"><strong id="dcLoss"></strong><span>cable and connector loss</span></div></div><p id="dcStatus"></p><p class="note" id="dcDetail"></p><p class="note" id="dcEnergy"></p></div></div><p class="note">__LAC_build_atlas_051__ <a href="https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028">Southwire table</a> __LAC_build_atlas_053__</p><p><a href="exports/power-route-vertices.csv">__LAC_build_atlas_054__</a> · <a href="exports/routes-3d.dxf">__LAC_build_atlas_055__</a></p></section>
<div id="options" class="options"></div><div class="layout"><div><div class="plan"><svg id="plan" viewBox="-65 -55 500 1210" role="img" aria-label="House plan with selected cable routes"></svg></div><p class="note">__LAC_build_atlas_056__</p><div class="plan"><h3>__LAC_build_atlas_057__</h3><svg id="roofPlan" role="img" aria-label="Projection of exterior garage cables from exit to roof entry"></svg></div><p class="note">__LAC_build_atlas_058__</p><div class="plan"><h3>__LAC_build_atlas_059__</h3><svg id="garagePlan" viewBox="35 620 380 440" role="img" aria-label="Garage routes below the upper floor"></svg></div><p class="note">__LAC_build_atlas_060__</p></div><div><h2 id="selectedTitle"></h2><p id="selectedText"></p><label for="endpoint">__LAC_build_atlas_061__</label><select id="endpoint"></select><div class="stats"><div class="stat"><strong id="copper"></strong><span>copper to cut</span></div><div class="stat"><strong id="fiber"></strong><span>LAN-fiber with allowances · estimate</span></div><div class="stat"><strong id="longest"></strong><span>longest cut</span></div></div><label for="allowance">Detour allowance: <b id="percent">__LAC_build_atlas_066__</b> __LAC_build_atlas_067__</label><input id="allowance" type="range" min="0" max="35" step="1" value="15" style="width:100%;accent-color:var(--accent)"><p class="note">__LAC_build_atlas_068__&T __LAC_build_atlas_069__</p><div class="table-wrap"><table><thead><tr><th>ID / endpoint</th><th>Geom., m</th><th>Design, m</th><th>Cut, m</th></tr></thead><tbody id="schedule"></tbody></table></div><p class="note" id="detail"></p><p class="note">__LAC_build_atlas_074__</p></div></div>
<section class="section columns"><div><span class="tag">TWO STRANDS / YARD NOT SURVEYED</span><h2>__FIBER_DESIGN__ __LAC_build_atlas_076__</h2><p>__FIBER_GEOMETRY__ __LAC_build_atlas_077__</p><p><b>Strand A: passive AT&T PON extension</b> __LAC_build_atlas_080__ <b>__LAC_build_atlas_081__</b> __LAC_build_atlas_082__</p><p>There is no spare strand. AT&T __LAC_build_atlas_084__</p></div><div><span class="tag">COMPARTMENT / NOT A SEALED CAVITY</span><h2>__LAC_build_atlas_086__</h2><p>__LAC_build_atlas_087__</p><p>__LAC_build_atlas_088__</p></div></section>
<section class="section columns"><div><span class="tag">__LAC_build_atlas_089__</span><h2>__LAC_build_atlas_090__</h2><p>AT&T __LAC_build_atlas_092__</p><p>__LAC_build_atlas_093__</p></div><div><span class="tag">RUVIEW / TESTABLE HYPOTHESIS</span><h2>__LAC_build_atlas_095__</h2><p>__LAC_build_atlas_096__</p><p>__LAC_build_atlas_097__</p></div></section>
<section class="section columns"><div><h2>__LAC_build_atlas_098__</h2><p>__LAC_build_atlas_099__</p><p>__LAC_build_atlas_100__</p></div><div><h2>Radio plan for a new deployment</h2><p>__LAC_build_atlas_102__</p><p>The reserve AP stays silent until failure. Account for Samsung Wi-Fi together with Mist. Zigbee follows the coordinator channel; avoid placing corridor devices directly against one another.</p></div></section>
<section class="section columns"><div><h2>__LAC_build_atlas_104__</h2><p>__LAC_build_atlas_105__</p><p>__LAC_build_atlas_106__</p><p>__LAC_build_atlas_107__</p></div><div><h2>__LAC_build_atlas_108__ __LINES__ lines</h2><p><b>Short by __PORT_DEFICIT__ copper ports.</b> __LAC_build_atlas_112__</p><h3>__LAC_build_atlas_113__</h3><p>This schedule does not describe the installed netPower. Numbering below is generated from all __LINES__ endpoints: __SPARE__ __LAC_build_atlas_116__</p><div class="table-wrap"><table class="port-table"><thead><tr><th>Target port</th><th>ID</th><th>Endpoint</th></tr></thead><tbody>__PORT_ROWS__</tbody></table></div><p>This table applies after selecting suitable equipment.</p><p>__LAC_build_atlas_121__ __MINIMUM__ __LAC_build_atlas_122__</p></div></section>
<section class="section"><h2>__NEW_CAMERAS__ additional PoE cameras · __CAMERA_COUNT__ cameras total</h2><p>__LAC_build_atlas_125__</p><div class="table-wrap"><table class="port-table"><thead><tr><th>ID</th><th>Additional endpoint</th><th>Placement assumption</th></tr></thead><tbody>__CAMERA_ROWS__</tbody></table></div></section>
<section class="section"><h2>__LAC_build_atlas_129__</h2><p class="note">__LAC_build_atlas_130__</p><div class="columns">__MATERIALS__</div><p>__LAC_build_atlas_131__ __ADAPTER_LINKS__</p></section>
<section class="section"><h2>Drawings and charts</h2><p class="note">__LAC_build_atlas_133__</p>__GALLERY__</section>
<section class="section sources"><h2>Evidence and materials</h2><p>__LAC_build_atlas_135__ __FIGURE_COUNT__ __LAC_build_atlas_136__</p><p><a href="https://github.com/4alvit/house-fiber-atlas">__LAC_build_atlas_137__</a> · <a href="https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html">__LAC_build_atlas_138__</a> · <a href="https://www.juniper.net/documentation/us/en/hardware/ap63/topics/topic-map/ap63-mounting.html">__LAC_build_atlas_139__</a> · <a href="https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html">Mist RRM</a></p><p><a href="https://www.att.com/support/article/u-verse-high-speed-internet/KM1395833/">AT&T__LAC_build_atlas_142__</a> · <a href="https://dl.ui.com/qsg/ER-4/ER-4_EN.html">__LAC_build_atlas_143__</a> · <a href="https://fccid.io/2ADZRBGW321/User-Manual/User-Manual-6215013.pdf">__LAC_build_atlas_144__</a> · <a href="https://www.espressif.com/products/socs/esp32-s3">__LAC_build_atlas_145__</a></p><p>__LAC_build_atlas_146__</p></section><footer>__LAC_build_atlas_147__</footer></main>
<script>const DATA=__DATA__;
let candidate=__LAC_build_atlas_148__,endpoint='all';const A=DATA.architecture,D=DATA.design,R=DATA.results;const byId=id=>document.getElementById(id);const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const U=DATA.ui,P=DATA.power,PR=DATA.power_results;
for(const [id,values,defaultValue] of [['dcSource',P.scenarios.source_voltages_v,54],['dcLoad',P.scenarios.switch_loads_w,120],['dcTemp',P.scenarios.temperatures_c,60]]){byId(id).innerHTML=values.map(n=>`<option value="${n}">${n}${id==='dcSource'&&n>P.battery.charge_upper_v?__LAC_build_atlas_149__:''}</option>`).join('');byId(id).value=String(defaultValue);byId(id).onchange=()=>renderPower()}
function renderPower(){const voltage=Number(byId('dcSource').value),load=Number(byId('dcLoad').value),temp=Number(byId('dcTemp').value),dc=PR.scenarios.find(x=>x.candidate===candidate&&x.source_voltage_v===voltage&&x.switch_load_w===load&&x.temperature_c===temp),base=PR.baselines.find(x=>x.candidate===candidate),window=PR.voltage_windows.find(x=>x.candidate===candidate&&x.switch_load_w===load&&x.temperature_c===temp);
byId('dcCandidate').textContent=candidate+' · '+base.one_way_design_m+' m one way';byId('dcVoltage').textContent=dc.switch_voltage_v.toFixed(2)+' V';byId('dcDrop').textContent=dc.voltage_drop_v.toFixed(2)+' V';byId('dcLoss').textContent=dc.loss_w.toFixed(2)+' W';
byId('dcStatus').textContent=(dc.input_voltage_valid?__LAC_build_atlas_150__:__LAC_build_atlas_151__)+(dc.above_reported_charge_ceiling?__LAC_build_atlas_152__:'');
byId('dcDetail').textContent=`Current ${dc.current_a.toFixed(2)} A; two conductors total ${base.conductor_total_m} m; minimum static source voltage ${window.minimum_source_v.toFixed(2)} V for 48 V at the input. This is not a recommendation to change battery charge and not a guaranteed threshold for fully loaded PoE.`;
byId('dcEnergy').textContent=`Consumption in the selected model: ${dc.battery_power_w.toFixed(2)} W from the battery, or ${(dc.battery_power_w*24/1000).toFixed(2)}__LAC_build_atlas_extra_001__`;
}
const isGarage=e=>e.floor==='garage';
const notes={V1:__LAC_build_atlas_extra_002__,V2:__LAC_build_atlas_extra_003__,V3:__LAC_build_atlas_extra_004__};
byId('options').innerHTML=R.summary.map(s=>`<button data-id="${s.id}" aria-pressed="${s.id===candidate}"><strong>${s.id} · ${esc(s.name)}</strong><small>${s.copper_cut_m} m copper · ${s.fiber.design_m.toFixed(1)} m LAN fiber · original 15%</small></button>`).join('');
byId('options').querySelectorAll('button').forEach(b=>b.onclick=()=>{candidate=b.dataset.id;render()});
byId('endpoint').innerHTML=`<option value="all">All ${U.line_count} lines</option>`+D.endpoints.map(e=>`<option value="${e.id}">${e.id} · ${esc(e.name)}</option>`).join('');byId('endpoint').onchange=ev=>{endpoint=ev.target.value;render()};byId('allowance').oninput=render;
function render(){const s=R.summary.find(s=>s.id===candidate),rows=R.cables.filter(x=>x.candidate===candidate),pct=Number(byId('allowance').value)/100;
byId('selectedTitle').textContent=s.name;byId('selectedText').textContent=notes[candidate];byId('percent').textContent=Math.round(pct*100)+'%';byId('endpoint').value=endpoint;
byId('options').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.id===candidate));
byId('copper').textContent=rows.reduce((v,x)=>v+Math.ceil(x.geometric_m*(1+pct)+x.slack_m),0)+' m';byId('fiber').textContent=(s.fiber.geometric_m*(1+pct)+6).toFixed(1)+' m';byId('longest').textContent=Math.max(...rows.map(x=>Math.ceil(x.geometric_m*(1+pct)+x.slack_m)))+' m';
byId('schedule').innerHTML=rows.map(x=>`<tr tabindex="0" data-id="${x.endpoint}" class="${endpoint===x.endpoint?'active':''}"><td><b>${x.endpoint}</b> ${esc(x.name)}</td><td>${x.geometric_m.toFixed(1)}</td><td>${(x.geometric_m*(1+pct)+x.slack_m).toFixed(1)}</td><td><b>${Math.ceil(x.geometric_m*(1+pct)+x.slack_m)}</b></td></tr>`).join('');
byId('schedule').querySelectorAll('tr').forEach(tr=>{tr.onclick=()=>{endpoint=tr.dataset.id===endpoint?'all':tr.dataset.id;render()};tr.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();tr.click()}}});
let v='';for(let z=0;z<=20;z+=2){v+=`<line x1="0" y1="${z*50}" x2="400" y2="${z*50}" stroke="#edf1ef"/><text x="-13" y="${z*50+5}" text-anchor="end" fill="#61777c" font-size="12">${z}</text>`}for(let x=0;x<=8;x+=2){v+=`<text x="${x*50}" y="1100" fill="#61777c" font-size="12">${x}</text>`}v+='<text x="180" y="1140" font-size="14" fill="#61777c">X, m →</text><text transform="translate(-43 500) rotate(-90)" font-size="14" fill="#61777c">Z, m → front facade</text>';
v+=A.rooms.map(room=>`<polygon points="${room.polygon.map(p=>p.map(n=>n*50).join(',')).join(' ')}" fill="#f2f5f3" stroke="#9aabaa" stroke-width="1"/><text x="${room.label[0]*50}" y="${room.label[1]*50}" fill="#6d8285" font-size="10" text-anchor="middle">${room.id}</text>`).join('');
for(const x of rows){const pts=x.path_xz;v+=`<polyline points="${pts.map(p=>p.map(n=>n*50).join(',')).join(' ')}" fill="none" stroke="${endpoint===x.endpoint?'#b56527':'#007c83'}" stroke-width="${endpoint===x.endpoint?3:1.3}" stroke-dasharray="${x.floor==='garage'?'5 3':'none'}" opacity="${endpoint==='all'||endpoint===x.endpoint?1:.15}"/>`}
for(const e of D.endpoints.filter(e=>!isGarage(e))){v+=e.kind==='ap'?`<rect x="${e.x*50-4}" y="${e.z*50-4}" width="8" height="8" fill="#007c83"/>`:`<circle cx="${e.x*50}" cy="${e.z*50}" r="3.4" fill="#203940"/>`;let offset=e.id===__LAC_build_atlas_extra_005__?-16:e.id===__LAC_build_atlas_extra_006__?16:-7;v+=`<text x="${e.x*50+(e.x>4?-6:6)}" y="${e.z*50+offset}" text-anchor="${e.x>4?'end':'start'}" font-size="10" fill="#203940">${e.id}</text>`}
for(const id of [...new Set(rows.filter(x=>x.floor==='garage').map(x=>x.roof_entry_id))]){const route=rows.find(x=>x.roof_entry_id===id),p=route.path_xz.at(-1);v+=`<polygon points="${p[0]*50-5},${p[1]*50-5} ${p[0]*50+5},${p[1]*50-5} ${p[0]*50},${p[1]*50+5}" fill="#203940"/><text x="${p[0]*50-9}" y="${p[1]*50-9}" text-anchor="end" font-size="10" fill="#203940">↓ ${esc(id)}</text>`}
v+=`<polygon points="${s.x*50},${s.z*50-8} ${s.x*50+8},${s.z*50} ${s.x*50},${s.z*50+8} ${s.x*50-8},${s.z*50}" fill="#203940"/><text x="${s.x*50-8}" y="${s.z*50-13}" fill="#203940" font-weight="bold" font-size="13">${s.id}</text>`;byId('plan').innerHTML=v;
const outdoorRows=rows.filter(x=>x.floor==='garage'),outdoorPoints=outdoorRows.flatMap(x=>x.outdoor_route_xyz),minX=Math.min(...outdoorPoints.map(p=>p[0])),maxX=Math.max(...outdoorPoints.map(p=>p[0])),minZ=Math.min(...outdoorPoints.map(p=>p[2])),maxZ=Math.max(...outdoorPoints.map(p=>p[2]));
byId('roofPlan').setAttribute('viewBox',`${minX*50-48} ${minZ*50-42} ${(maxX-minX)*50+120} ${(maxZ-minZ)*50+100}`);
let roof='';for(const x of outdoorRows){roof+=`<polyline points="${x.outdoor_route_xyz.map(p=>`${p[0]*50},${p[2]*50}`).join(' ')}" fill="none" stroke="#007c83" stroke-width="${endpoint===x.endpoint?3:1.5}" opacity="${endpoint==='all'||endpoint===x.endpoint?1:.15}"/>`}
const rr=DATA.roof_route;for(const [label,p] of [[__LAC_build_atlas_extra_007__,rr.roof_entry_xyz],['Exit',rr.garage_exit_xyz],['Roof edge',rr.eave_xyz]]){roof+=`<circle cx="${p[0]*50}" cy="${p[2]*50}" r="3.5" fill="#203940"/><text x="${p[0]*50+7}" y="${p[2]*50+(label==='Exit'?16:-9)}" font-size="10" fill="#203940">${label}</text>`}
roof+=`<text x="${minX*50}" y="${(maxZ)*50+42}" font-size="11" fill="#61777c">X, m → (${minX.toFixed(1)}–${maxX.toFixed(1)})</text><text transform="translate(${minX*50-32} ${(minZ+maxZ)*25}) rotate(-90)" font-size="11" fill="#61777c">Z, m → (${minZ.toFixed(1)}–${maxZ.toFixed(1)})</text>`;byId('roofPlan').innerHTML=roof;
let g=`<polygon points="${DATA.garage_context.garage_polygon_xz_m.map(p=>p.map(n=>n*50).join(',')).join(' ')}" fill="#f2f5f3" stroke="#9aabaa"/>`;
for(const x of rows.filter(x=>x.floor==='garage')){const pts=x.route_xyz.filter(p=>p[1]<0).map(p=>[p[0],p[2]]);g+=`<polyline points="${pts.map(p=>p.map(n=>n*50).join(',')).join(' ')}" fill="none" stroke="#007c83" stroke-width="${endpoint===x.endpoint?3:1.5}" opacity="${endpoint==='all'||endpoint===x.endpoint?1:.15}"/>`}
for(const e of D.endpoints.filter(isGarage)){g+=`<circle cx="${e.x*50}" cy="${e.z*50}" r="4" fill="#203940"/><text x="${e.x*50+9}" y="${e.z*50+(e.id===__LAC_build_atlas_153__?-12:e.id===__LAC_build_atlas_154__?1:e.id===__LAC_build_atlas_155__?14:-9)}" font-size="11" fill="#203940">${e.id}</text>`}
for(let z=14;z<=20;z+=2){g+=`<text x="65" y="${z*50}" fill="#61777c" font-size="10">${z}</text>`}for(let x=2;x<=6;x+=2){g+=`<text x="${x*50}" y="1030" fill="#61777c" font-size="10">${x}</text>`}g+='<text x="190" y="1052" font-size="12" fill="#61777c">X, m →</text><text transform="translate(50 870) rotate(-90)" font-size="12" fill="#61777c">Z, m → toward gate</text>';byId('garagePlan').innerHTML=g;
const row=rows.find(x=>x.endpoint===endpoint);byId('detail').textContent=row?(row.floor==='garage'?`${row.endpoint}: rise ${row.up_m.toFixed(2)} m + attic ${row.attic_m.toFixed(2)} m + roof entry ${row.roof_entry_m.toFixed(2)} m + roof ${row.roof_m.toFixed(2)} m + facade ${row.exterior_m.toFixed(2)} m + lower horizontal route ${row.garage_m.toFixed(2)} m + ceiling drop ${row.down_m.toFixed(2)}__LAC_build_atlas_extra_008__`:`${row.endpoint}: attic ${row.attic_m.toFixed(2)} m + rise ${row.up_m.toFixed(2)} m + drop ${row.down_m.toFixed(2)} m + exterior tail ${row.external_tail_m.toFixed(2)} m. Physical attic obstacles have not been surveyed.`):'Select a row to see its length components.';renderPower();}
render();</script></html>'''
    material_html=''.join('<div><h3>'+escape(m['title'])+'</h3><p>'+escape(m['confirmed'])+'</p><p>'+escape(m['decision'])+'</p><p><a href="'+escape(m['url'],quote=True)+'">Amazon · order '+escape(m['order_date'])+'</a></p></div>' for m in materials)
    adapter_links=' · '.join('<a href="'+escape(item['url'],quote=True)+'">'+escape(item['name'])+'</a>' for item in inventory['items'] if item['category']=='adapter')
    port_html=''.join('<tr><td>'+escape(row['port'])+'</td><td>'+escape(row['endpoint'])+'</td><td>'+escape(row['name'])+'</td></tr>' for row in port_schedule)
    camera_html=''.join('<tr><td>'+escape(e['id'])+'</td><td>'+escape(e['name'])+'</td><td>'+escape(e['display_note'])+'</td></tr>' for e in additional_cameras)
    replacements={'__BATTERY_MIN__':str(power['battery']['minimum_v']),'__GALLERY__':'\n'.join(gallery),'__DATA__':js,'__LINES__':str(ui['line_count']),
     '__CAMERA_COUNT__':str(ui['camera_count']),'__NEW_CAMERAS__':str(ui['additional_camera_count']),'__UPPER_LINES__':str(ui['upper_count']),'__PORT_ROWS__':port_html,'__CAMERA_ROWS__':camera_html,
     '__GARAGE_LINES__':str(ui['garage_count']),'__SPARE__':str(ui['target_spare_ports']),'__PORT_DEFICIT__':str(ui['actual_port_deficit']),
     '__PREMIUM__':str(ui['v1_premium_m']),'__MINIMUM__':best['id'],'__MINIMUM_CUT__':str(best['copper_cut_m']),
     '__FIBER_DESIGN__':f"{v1['fiber']['design_m']:.1f}",
     '__FIBER_GEOMETRY__':f"{v1['fiber']['geometric_m']:.1f}",
     '__FIGURE_COUNT__':str(len(gallery)),'__MATERIALS__':material_html,'__ADAPTER_LINKS__':adapter_links}
    template=inputs.interpolate(template,replacements)
    dual_ready=all((R/'data'/name).exists() for name in ('dual-design.json','dual-results.json','dual-power-results.json'))
    if dual_ready:
     template=template.replace('<main>', context['build_atlas_extra_017'],1)
    (R/('single-switch-comparison.html' if dual_ready else 'atlas.html')).write_text(template)
    canvas_template=r'''import { useState, useHostTheme, H1, H2, Text, Row, Button, Table, Select, BarChart, Stat, Link } from "cursor/canvas";
const DATA = __DATA__;
export default function HouseFiberAtlas() {
 const t=useHostTheme();const [choice,setChoice]=useState(__LAC_build_atlas_157__);const [point,setPoint]=useState("all");
 const [sourceV,setSourceV]=useState("54");const [loadW,setLoadW]=useState("120");const [tempC,setTempC]=useState("60");
 const a=DATA.architecture,d=DATA.design,r=DATA.results,u=DATA.ui,g=DATA.garage_context,p=DATA.power;
 const s=r.summary.find(x=>x.id===choice)!;const rows=r.cables.filter(x=>x.candidate===choice);
 const garageRows=rows.filter(x=>x.floor==="garage");const picked=rows.find(x=>x.endpoint===point);
 const roofEntries=[...new Set(garageRows.map(x=>x.roof_entry_id))];
 const rr=DATA.roof_route,outdoorPoints=garageRows.flatMap(x=>x.outdoor_route_xyz),minX=Math.min(...outdoorPoints.map(p=>p[0])),maxX=Math.max(...outdoorPoints.map(p=>p[0])),minZ=Math.min(...outdoorPoints.map(p=>p[2])),maxZ=Math.max(...outdoorPoints.map(p=>p[2]));
 const pr=DATA.power_results,dc=pr.scenarios.find(x=>x.candidate===choice&&x.source_voltage_v===Number(sourceV)&&x.switch_load_w===Number(loadW)&&x.temperature_c===Number(tempC))!;
 const baseline=pr.baselines.find(x=>x.candidate===choice)!,window=pr.voltage_windows.find(x=>x.candidate===choice&&x.switch_load_w===Number(loadW)&&x.temperature_c===Number(tempC))!;
 return <div style={{padding:24,color:t.text.primary,background:t.bg.editor}}>
 <H1>House Fiber Atlas · house, garage and shed</H1>
 <Text>__LAC_build_atlas_158__ {u.minimum_id} — {u.v1_premium_m} m to cut. For the current set of lines, {u.minimum_id} __LAC_build_atlas_160__ {u.minimum_cut_m} m.</Text>
 <Row gap={24}><Stat value={`${u.line_count}`} label="Independent lines"/><Stat value={`${u.garage_count}`} label=__LAC_build_atlas_163__/><Stat value={`${u.actual_port_deficit}`} label=__LAC_build_atlas_164__/></Row>
 <Text>{u.additional_camera_count} __LAC_build_atlas_165__ {u.camera_count} cameras. Routing includes {u.upper_count} upper-floor lines and {u.garage_count} __LAC_build_atlas_168__</Text>
 <H2>__LAC_build_atlas_169__</H2>
 <Text>__LAC_build_atlas_170__ {p.input_limits_v.min}–{p.input_limits_v.max} __LAC_build_atlas_171__ {p.battery.charge_upper_v} __LAC_build_atlas_172__ __BATTERY_MIN__ V. The separate BMS protection threshold is not yet verified. The charge ceiling does not verify transients.</Text>
 <Text>__LAC_build_atlas_174__</Text>
 <Text>__LAC_build_atlas_175__</Text>
 <Table headers={[__LAC_build_atlas_176__,"Actual limit"]} rows={[["Copper ports",`${p.switch.rj45_ports} × ${p.switch.rj45_speed_gbps}GbE; required ${u.line_count}, shortage ${u.actual_port_deficit}`],["Optical slots",`${p.switch.sfp_plus_ports} × 10G SFP+; suitable modules not yet confirmed`],["PoE, total",`${p.switch.poe_high_voltage_total_current_a} A`],[__LAC_build_atlas_180__,`${p.switch.poe_high_voltage_group_current_a} A`],["PoE, one port",`${p.switch.poe_high_voltage_port_current_a} A`]]}/>
 <Text>__LAC_build_atlas_182__</Text>
 <Text>__LAC_build_atlas_183__ {p.energy.battery_capacity_kwh} __LAC_build_atlas_184__ {p.energy.pv_daily_kwh} __LAC_build_atlas_185__</Text>
 <Row gap={16}><Link href={p.switch.source_url}>__LAC_build_atlas_186__</Link><Link href={p.switch.manual_url}>MikroTik manual</Link></Row>
 <Text size="small" tone="secondary">__LAC_build_atlas_188__</Text>
 <H2>DC for {choice}: {baseline.one_way_design_m} m one way</H2>
 <Row gap={16}><div><Text size="small">__LAC_build_atlas_191__</Text><Select value={sourceV} onChange={setSourceV} options={p.scenarios.source_voltages_v.map(x=>({value:String(x),label:String(x)+(x>p.battery.charge_upper_v?" · counterexample":"")}))}/></div><div><Text size="small">Switch input power, W</Text><Select value={loadW} onChange={setLoadW} options={p.scenarios.switch_loads_w.map(x=>({value:String(x),label:String(x)}))}/></div><div><Text size="small">Conductor, °C</Text><Select value={tempC} onChange={setTempC} options={p.scenarios.temperatures_c.map(x=>({value:String(x),label:String(x)}))}/></div></Row>
 <Row gap={24}><Stat value={`${dc.switch_voltage_v.toFixed(2)} V`} label="Switch input"/><Stat value={`${dc.voltage_drop_v.toFixed(2)} V`} label="Circuit drop"/><Stat value={`${dc.loss_w.toFixed(2)} W`} label="Cable and connector loss"/></Row>
 <Text>{dc.input_voltage_valid?"Static calculation places the input within 48–57 V; this does not verify PoE feasibility.":__LAC_build_atlas_198__}{dc.above_reported_charge_ceiling?__LAC_build_atlas_199__:""}</Text>
 <Text size="small" tone="secondary">Current {dc.current_a.toFixed(2)} A; combined length of both conductors {baseline.conductor_total_m} __LAC_build_atlas_202__ {window.minimum_source_v.toFixed(2)} __LAC_build_atlas_203__ {dc.battery_power_w.toFixed(2)} __LAC_build_atlas_204__ {(dc.battery_power_w*24/1000).toFixed(2)} __LAC_build_atlas_205__</Text>
 <Text size="small" tone="secondary">__LAC_build_atlas_206__</Text><Row gap={16}><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/power-route-vertices.csv">__LAC_build_atlas_207__</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/routes-3d.dxf">__LAC_build_atlas_208__</Link></Row>
 <Row gap={8}>{r.summary.map(x=><Button key={x.id} variant={choice===x.id?"primary":"secondary"} onClick={()=>setChoice(x.id)}>{x.id} · {x.copper_cut_m} m</Button>)}</Row>
 <H2>{s.name}</H2><Row gap={24}><Stat value={`${s.copper_cut_m} m`} label="Copper cut length"/><Stat value={`${s.fiber.design_m.toFixed(1)} m`} label=__LAC_build_atlas_211__/><Stat value={`${s.longest_cut_m} m`} label="Longest line"/></Row>
 <Text tone="secondary" size="small">__LAC_build_atlas_213__</Text>
 <Select value={point} onChange={setPoint} options={[{value:"all",label:`All ${u.line_count} lines`},...d.endpoints.map(e=>({value:e.id,label:e.id+" · "+e.name}))]}/>
 <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(300px,1fr))",gap:24,marginTop:20,alignItems:"start"}}>
 <div><H2>Attic above the upper floor</H2>
 <svg viewBox="-45 -30 475 1140" role="img" aria-label=__LAC_build_atlas_215__ style={{width:"100%",maxHeight:850}}>
 {Array.from({length:11},(_,i)=><g key={i}><line x1={0} y1={i*100} x2={390} y2={i*100} stroke={t.stroke.tertiary}/><text x={-10} y={i*100+4} fontSize={11} textAnchor="end" fill={t.text.secondary}>{i*2}</text></g>)}
 {a.rooms.map(room=><g key={room.id}><polygon points={room.polygon.map(p=>p.map(x=>x*50).join(",")).join(" ")} fill={t.fill.quaternary} stroke={t.stroke.primary}/><text x={room.label[0]*50} y={room.label[1]*50} textAnchor="middle" fill={t.text.secondary} fontSize={10}>{room.id}</text></g>)}
 {rows.map(row=><polyline key={row.endpoint} points={row.path_xz.map(p=>p.map(x=>x*50).join(",")).join(" ")} fill="none" stroke={t.accent.primary} strokeWidth={point===row.endpoint?3:1.3} strokeDasharray={row.floor==="garage"?"5 3":undefined} opacity={point==="all"||point===row.endpoint?1:.15}/>)}
 {d.endpoints.filter(e=>e.floor!=="garage").map(e=><g key={e.id}>{e.kind==="ap"?<rect x={e.x*50-4} y={e.z*50-4} width={8} height={8} fill={t.text.primary}/>:<circle cx={e.x*50} cy={e.z*50} r={3} fill={t.text.primary}/>}<text x={e.x*50+(e.x>4?-7:7)} y={e.z*50+(e.id===__LAC_build_atlas_extra_009__?-18:e.id===__LAC_build_atlas_extra_010__?16:-5)} textAnchor={e.x>4?"end":"start"} fontSize={10} fill={t.text.primary}>{e.id}</text></g>)}
 {roofEntries.map(id=>{const route=garageRows.find(x=>x.roof_entry_id===id)!;const p=route.path_xz[route.path_xz.length-1];return <g key={id}><polygon points={`${p[0]*50-5},${p[1]*50-5} ${p[0]*50+5},${p[1]*50-5} ${p[0]*50},${p[1]*50+5}`} fill={t.text.primary}/><text x={p[0]*50-8} y={p[1]*50-8} textAnchor="end" fontSize={10} fill={t.text.primary}>↓ {id}</text></g>})}
 <rect x={s.x*50-5} y={s.z*50-5} width={10} height={10} fill={t.accent.primary}/><text x={s.x*50-8} y={s.z*50-14} fontSize={13} fill={t.text.primary}>{s.id}</text><text x={155} y={1100} fontSize={12} fill={t.text.secondary}>X, m → right</text><text transform=__LAC_build_atlas_217__ fontSize={12} fill={t.text.secondary}>__LAC_build_atlas_218__</text>
 {[0,2,4,6,8].map(x=><text key={x} x={x*50} y={1070} fontSize={11} fill={t.text.secondary}>{x}</text>)}
 </svg>
 <Text size="small" tone="secondary">__LAC_build_atlas_219__</Text>
 <H2>__LAC_build_atlas_220__</H2>
 <svg viewBox={`${minX*50-48} ${minZ*50-42} ${(maxX-minX)*50+120} ${(maxZ-minZ)*50+100}`} role="img" aria-label=__LAC_build_atlas_221__ style={{width:"100%",maxHeight:600}}>
 {garageRows.map(row=><polyline key={row.endpoint} points={row.outdoor_route_xyz.map(p=>`${p[0]*50},${p[2]*50}`).join(" ")} fill="none" stroke={t.accent.primary} strokeWidth={point===row.endpoint?3:1.5} opacity={point==="all"||point===row.endpoint?1:.15}/>)}
 {[{label:__LAC_build_atlas_extra_011__,p:rr.roof_entry_xyz},{label:"Exit",p:rr.garage_exit_xyz},{label:"Roof edge",p:rr.eave_xyz}].map(({label,p})=><g key={label}><circle cx={p[0]*50} cy={p[2]*50} r={3.5} fill={t.text.primary}/><text x={p[0]*50+7} y={p[2]*50+(label==="Exit"?16:-9)} fontSize={10} fill={t.text.primary}>{label}</text></g>)}
 <text x={minX*50} y={maxZ*50+42} fontSize={11} fill={t.text.secondary}>X, m → ({minX.toFixed(1)}–{maxX.toFixed(1)})</text><text transform={`translate(${minX*50-32} ${(minZ+maxZ)*25}) rotate(-90)`} fontSize={11} fill={t.text.secondary}>Z, m → ({minZ.toFixed(1)}–{maxZ.toFixed(1)})</text>
 </svg>
 <Text size="small" tone="secondary">__LAC_build_atlas_224__</Text>
 <H2>__LAC_build_atlas_225__</H2>
 <svg viewBox="35 620 380 440" role="img" aria-label=__LAC_build_atlas_226__ style={{width:"100%",maxHeight:600}}>
 <polygon points={g.garage_polygon_xz_m.map(p=>p.map(x=>x*50).join(",")).join(" ")} fill={t.fill.quaternary} stroke={t.stroke.primary}/>
 {garageRows.map(row=><polyline key={row.endpoint} points={row.route_xyz.filter(p=>p[1]<0).map(p=>`${p[0]*50},${p[2]*50}`).join(" ")} fill="none" stroke={t.accent.primary} strokeWidth={point===row.endpoint?3:1.5} opacity={point==="all"||point===row.endpoint?1:.15}/>)}
 {d.endpoints.filter(e=>e.floor==="garage").map(e=><g key={e.id}><circle cx={e.x*50} cy={e.z*50} r={4} fill={t.text.primary}/><text x={e.x*50+9} y={e.z*50+(e.id===__LAC_build_atlas_227__?-12:e.id===__LAC_build_atlas_228__?1:e.id===__LAC_build_atlas_229__?14:-9)} fontSize={11} fill={t.text.primary}>{e.id}</text></g>)}
 {[14,16,18,20].map(z=><text key={z} x={65} y={z*50} fill={t.text.secondary} fontSize={10}>{z}</text>)}
 {[2,4,6].map(x=><text key={x} x={x*50} y={1030} fill={t.text.secondary} fontSize={10}>{x}</text>)}
 <text x={190} y={1052} fontSize={12} fill={t.text.secondary}>X, m →</text><text transform=__LAC_build_atlas_231__ fontSize={12} fill={t.text.secondary}>__LAC_build_atlas_232__</text>
 </svg>
 <Text size="small" tone="secondary">__LAC_build_atlas_233__</Text></div>
 <div><H2>Selected option schedule</H2><Table headers={["Endpoint","Geom., m","Cut length, m"]} rows={rows.map(x=>[x.endpoint+" · "+x.name,x.geometric_m.toFixed(1),x.cut_m])} columnAlign={["left","right","right"]}/>
 {picked&&<Text size="small" tone="secondary">{picked.endpoint}: attic {picked.attic_m.toFixed(2)} m; rise {picked.up_m.toFixed(2)} m; {picked.floor==="garage"?`roof entry ${picked.roof_entry_m.toFixed(2)} m; roof ${picked.roof_m.toFixed(2)} m; facade ${picked.exterior_m.toFixed(2)} m; lower horizontal ${picked.garage_m.toFixed(2)} m; `:""}device drop {picked.down_m.toFixed(2)} m; exterior tail {picked.external_tail_m.toFixed(2)} m. Full geometry {picked.geometric_m.toFixed(2)} m.</Text>}
 <Text size="small" tone="secondary">Upper floor: {s.upper_cut_m} __LAC_build_atlas_244__ {s.garage_cut_m} __LAC_build_atlas_245__</Text>
 <H2>__LAC_build_atlas_246__</H2><BarChart categories={r.summary.map(x=>x.id)} series={[{name:"Copper to cut, m",data:r.summary.map(x=>x.copper_cut_m),tone:"info"}]} horizontal valueSuffix=" m" height={200}/><Text size="small" tone="secondary">__LAC_build_atlas_248__ {u.line_count} __LAC_build_atlas_249__ {u.minimum_id} __LAC_build_atlas_250__</Text>
 <H2>__LAC_build_atlas_251__</H2><Text>For {u.line_count} required lines, the shortage is {u.actual_port_deficit} __LAC_build_atlas_254__</Text><H2>__LAC_build_atlas_255__</H2><Text size="small" tone="secondary">__LAC_build_atlas_256__</Text><Text>__LAC_build_atlas_257__ {u.target_spare_ports} spare ports. Numbering is generated from the complete endpoint list; SFP+ is counted separately.</Text><Table headers={["Target port","ID","Endpoint"]} rows={DATA.port_schedule.map(x=>[x.port,x.endpoint,x.name])}/>
 <Text>__LAC_build_atlas_260__ {u.line_count} copper lines simultaneously to the existing {u.actual_copper_ports}__LAC_build_atlas_262__</Text><Text>__LAC_build_atlas_263__</Text></div></div>
 <H2>{u.additional_camera_count} additional PoE cameras</H2><Table headers={["ID","Provisional endpoint","Placement assumption"]} rows={DATA.additional_cameras.map(e=>[e.id,e.name,e.display_note])}/><Text size="small" tone="secondary">Total {u.camera_count} cameras in the design. New cameras are specified as PoE; model, maximum power and power compatibility are not yet verified. Coordinates are provisional, not drilling marks.</Text>
 <H2>__LAC_build_atlas_269__</H2>
 <Table headers={["Item","Confirmed","Decision"]} rows={DATA.materials.map(x=>[x.title,x.confirmed,x.decision])}/>
 <Row gap={16}>{DATA.materials.map(x=><Link key={x.id} href={x.url}>{x.title} __LAC_build_atlas_270__ {x.order_date}</Link>)}</Row>
 <Text size="small" tone="secondary">__LAC_build_atlas_271__</Text>
 <H2>__LAC_build_atlas_272__</H2>
 <Table headers={["Strand","Purpose",__LAC_build_atlas_273__]} rows={[["A","Passive AT&T PON extension",__LAC_build_atlas_275__],["B",__LAC_build_atlas_276__,"Verified complementary SFP+ pair required"]]}/>
 <Text>__LAC_build_atlas_278__</Text>
 <H2>__LAC_build_atlas_extra_012__</H2><Text>__LAC_build_atlas_280__</Text><Text>__LAC_build_atlas_281__</Text>
 <H2>Limitations that affect installation</H2><Text>__LAC_build_atlas_283__</Text><Text>__LAC_build_atlas_284__</Text>
 <Text tone="secondary" size="small">__LAC_build_atlas_285__ __FIGURE_COUNT__ __LAC_build_atlas_286__</Text><Link href="https://github.com/4alvit/house-fiber-atlas">__LAC_build_atlas_287__</Link>
 </div>;
}
'''
    canvas=inputs.interpolate(canvas_template,{'__DATA__':js,'__FIGURE_COUNT__':str(len(gallery)),'__BATTERY_MIN__':str(power['battery']['minimum_v'])})
    if dual_ready:
     canvas=canvas.replace('House Fiber Atlas · house, garage and shed','Comparison: one house switch').replace('<H1>Comparison: one house switch</H1>',context['build_atlas_extra_018'])
    (R/('single-switch-comparison.canvas.tsx' if dual_ready else 'house-fiber-atlas.canvas.tsx')).write_text(canvas)
    if dual_ready:
     from build_dual_atlas import build as build_dual
     build_dual(inputs)
     if (R/'data/final-decision.json').exists():
      from build_deep_review import build as build_deep
      build_deep(inputs)
    print('Built the explicit full report bundle.')


if __name__ == '__main__':
    from legacy_atlas_inputs import run
    run(build)
