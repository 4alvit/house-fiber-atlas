"""Build the primary offline atlas and Canvas from the reconciled review."""


def build(inputs):
    import csv
    import hashlib
    import json
    from html import escape
    from pathlib import Path

    R=inputs.root
    context=inputs.context
    def read(p):return json.loads((R/p).read_text())
    d=read('data/final-decision.json');g=read('data/deep-route-analysis.json');p=read('data/deep-power-analysis.json');n=read('data/deep-network-review.json')
    for name,digest in d['source_sha256'].items():
        assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,f'Stale decision: {name}'
    f=read('data/feeder-options.json')
    q=d['selected'];e={x['id']:x for x in read('data/design.json')['endpoints']}
    keys=['option_id','switch_id','source_voltage_v','camera_pse_scenario_w','pse_drop_scenario_v','conductor_temperature_c',
          'pse_voltage_v','input_voltage_v','input_current_a','feeder_loss_w','pse_path_heat_w','battery_power_w',
          'conditional_pass','groups','minimum_source_for_current_subset_v']
    power=[{k:x[k] for k in keys} for x in f['scenarios']]
    radio=read('source/mist-radio-snapshot.json')
    placement=read('data/mist-placement-analysis.json')
    for name,digest in placement['source_sha256'].items():
        assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,f'Stale AP placement analysis: {name}'
    placement_keys=('schema','review_date','source_sha256','methods','selected','selected_room_schedule','alternatives',
        'search','power_sensitivity','position_sensitivity','five_ghz','limits','sources','checks')
    payload={'radio_snapshot':radio,'radio_placement':{k:placement[k] for k in placement_keys},'decision':d,'rooms':read('source/architecture.json')['rooms'], 'endpoints':list(e.values()),
        'power':power,'feeder_options':f['options'],'feeder_reference':f['reference'],'conductors':p['conductor_comparison'],'failures':n['failure_domains'],
        'root_options':n['root_options'],'heights':g['height_sensitivity'],
        'schedule':[dict(endpoint=x['endpoint'],name=e[x['endpoint']]['name'],switch=x['switch_id'],cut=x['cut_m'],geometry=x['geometric_m'],path=x['path_xz']) for x in q['cables']],
        'ports':list(csv.DictReader((R/'exports/final-port-schedule.csv').open())),
        'sources':[dict(title=x['id'],url=x['url']) for x in p['sources']+f['sources']]}
    data=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    figs=[]
    for name in ['17-final-layout-and-topology','18-geometry-and-sensitivity','19-power-margins','20-failure-domains','21-awg10-feeders']:
        svg=(R/f'review-figures/{name}.svg').read_text();figs.append(svg[svg.index('<svg'):])
    html=r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__LAC_build_deep_review_001__</title><style>
:root{--ink:#203d43;--muted:#61777a;--paper:#fff;--bg:#f5f5f0;--line:#cbd6d3;--accent:#087e86;--warn:#a4552d;--soft:#e9efed}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}main{max-width:1260px;margin:auto;padding:32px}h1{font-size:38px;line-height:1.15;max-width:900px}h2{font-size:25px;line-height:1.25}h3{font-size:18px}a{color:var(--accent)}p{max-width:1050px;overflow-wrap:anywhere}.eyebrow{font-size:12px;letter-spacing:2px;color:var(--muted)}.lead{font-size:20px}.note{font-size:13px;color:var(--muted)}section{border-top:1px solid var(--line);padding-top:20px;margin-top:30px}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}.stat{border-bottom:2px solid var(--line);padding:12px 0}.stat b{font-size:27px;display:block;color:var(--accent)}.callout{border-left:3px solid var(--warn);padding:10px 18px;background:var(--soft)}.split{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;align-items:start}.split>*{min-width:0}label{display:block;font-size:13px;color:var(--muted)}select{font:inherit;padding:8px;border:1px solid var(--line);background:var(--paper);color:var(--ink);max-width:100%}.controls{display:flex;flex-wrap:wrap;gap:16px;margin:18px 0}.controls>div{min-width:0;max-width:100%}.table-wrap{overflow-x:auto;max-width:100%}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid var(--line);text-align:left;padding:9px 7px;vertical-align:top}th{font-size:12px;color:var(--muted)}svg{display:block;width:100%;height:auto}figure{margin:20px 0}summary{cursor:pointer;font-size:18px}details{padding:16px 0;border-top:1px solid var(--line)}.pass{color:var(--accent)}.fail{color:var(--warn)}nav{display:flex;flex-wrap:wrap;gap:18px}#map{max-height:880px;background:var(--paper)}.active{background:var(--soft)}footer{margin-top:36px;font-size:12px;color:var(--muted)}@media(max-width:780px){main{padding:18px}h1{font-size:30px}.split{grid-template-columns:minmax(0,1fr)}.stats{grid-template-columns:repeat(2,minmax(0,1fr))}}@media print{.controls,nav{display:none}body{background:white}h1{font-size:28px}}
</style><main><div class="eyebrow">__LAC_build_deep_review_002__</div>
<h1>__LAC_build_deep_review_003__<br>__LAC_build_deep_review_004__</h1>
<p><a href="thermal-study.html">__LAC_build_deep_review_005__</a></p>
<p class="lead">__LAC_build_deep_review_006__ <b>__LAC_build_deep_review_007__</b>__LAC_build_deep_review_008__</p>
<nav><a href="#routes">__LAC_build_deep_review_009__</a><a href="#power">Power</a><a href="#failure">Failures</a><a href="#radio">Mist radios</a><a href="#construction">Installation</a><a href="route-explorer.html">All earlier options</a><a href="https://github.com/4alvit/house-fiber-atlas">__LAC_build_deep_review_015__</a></nav>
<div class="stats"><div class="stat"><b>__LAC_build_deep_review_016__</b>Ethernet cut length</div><div class="stat"><b>__LAC_build_deep_review_018__</b>two separate fiber cables</div><div class="stat"><b>__LAC_build_deep_review_020__</b>independent DC feeders</div><div class="stat"><b>__LAC_build_deep_review_022__</b>__LAC_build_deep_review_023__</div></div>
<p class="note">__LAC_build_deep_review_024__&T __LAC_build_deep_review_025__</p>
<div class="callout"><b>__LAC_build_deep_review_026__</b> __LAC_build_deep_review_027__ <b>__LAC_build_deep_review_028__</b>__LAC_build_deep_review_029__ <b>__LAC_build_deep_review_030__</b>__LAC_build_deep_review_031__</div>
<section><h2>What the three agents checked</h2><p>__LAC_build_deep_review_033__</p>
<div class="table-wrap"><table><thead><tr><th>Rank</th><th>Layout</th><th>Ethernet</th><th>Ports</th><th>Reason</th></tr></thead><tbody><tr><td>__LAC_build_deep_review_039__</td><td>__LAC_build_deep_review_040__</td><td>__LAC_build_deep_review_041__</td><td>__LAC_build_deep_review_042__</td><td>__LAC_build_deep_review_043__</td></tr><tr><td>__LAC_build_deep_review_044__</td><td>__LAC_build_deep_review_045__</td><td>__LAC_build_deep_review_046__</td><td>__LAC_build_deep_review_047__</td><td>__LAC_build_deep_review_048__</td></tr><tr><td>__LAC_build_deep_review_049__</td><td>__LAC_build_deep_review_050__</td><td>__LAC_build_deep_review_051__</td><td>__LAC_build_deep_review_052__</td><td>__LAC_build_deep_review_053__</td></tr></tbody></table></div>
<p>__LAC_build_deep_review_054__</p>
<details><summary>__LAC_build_deep_review_055__</summary>__FIG0__</details><details><summary>__LAC_build_deep_review_056__</summary>__FIG1__</details></section>
<section id="routes"><h2>__LAC_build_deep_review_057__</h2><div class="split"><div><label for="endpoint">Highlight a run</label><select id="endpoint"></select><svg id="map" viewBox="-35 -20 455 1110" role="img" aria-label=__LAC_build_deep_review_extra_002__></svg><p class="note">__LAC_build_deep_review_059__</p></div><div><p id="pointDetail"></p><div class="table-wrap"><table><thead><tr><th>Endpoint</th><th>Purpose</th><th>Switch</th><th>Cut, m</th></tr></thead><tbody id="cables"></tbody></table></div><p><a href="exports/final-cable-schedule.csv">Cable schedule CSV</a> · <a href="exports/final-port-schedule.csv">Ports CSV</a> · <a href="exports/final-routes-3d.dxf">__LAC_build_deep_review_066__</a> · <a href="exports/final-route-vertices.csv">XYZ coordinates</a></p></div></div>
<p>__LAC_build_deep_review_068__&T __LAC_build_deep_review_069__</p></section>
<section id="power"><h2>__LAC_build_deep_review_070__</h2><p>__LAC_build_deep_review_071__ <b>The full budget is incomplete:</b> actual power for the new cameras and ten other runs remains unknown.</p>
<div class="controls"><div><label for="feeder">Conductor</label><select id="feeder"></select></div><div><label for="voltage">__LAC_build_deep_review_075__</label><select id="voltage"></select></div><div><label for="temperature">Conductor temperature, °C</label><select id="temperature"></select></div><div><label for="camera">Each camera, W PSE</label><select id="camera"></select></div><div><label for="drop">Internal PSE drop, V</label><select id="drop"></select></div></div>
<div class="table-wrap"><table><thead><tr><th>Switch</th><th>Input, V</th><th>PSE, V</th><th>Feeder current, A</th><th>Feeder / PSE losses, W</th><th>Model result</th></tr></thead><tbody id="powerRows"></tbody></table></div><p id="energy"></p><p id="feederNote" class="note"></p><p class="note">__LAC_build_deep_review_085__</p>
<h3>__LAC_build_deep_review_086__</h3><p>__LAC_build_deep_review_087__</p><div class="table-wrap"><table><thead><tr><th>Copper</th><th>__LAC_build_deep_review_089__</th><th>__LAC_build_deep_review_090__</th><th>Limitation</th></tr></thead><tbody id="wires"></tbody></table></div>
<p>__LAC_build_deep_review_092__</p><p>__LAC_build_deep_review_093__</p><details><summary>__LAC_build_deep_review_094__</summary>__FIG4__</details><details><summary>__LAC_build_deep_review_095__</summary>__FIG2__</details>
<p><a href="research/awg10-feeders.md">__LAC_build_deep_review_096__</a> · <a href="exports/feeder-scenarios.csv">__LAC_build_deep_review_097__</a> · <a href="exports/final-dc-schedule.csv">Two selected feeders CSV</a></p><p><a href="research/deep-power-analysis.md">Equations and independent power review</a> · <a href="exports/deep-power-scenarios.csv">__LAC_build_deep_review_100__</a> · <a href="exports/deep-power-conductors.csv">__LAC_build_deep_review_101__</a></p></section>
<section id="failure"><h2>What remains reachable after a failure</h2><div class="controls"><div><label for="root">__LAC_build_deep_review_103__</label><select id="root"><option value="V3">__LAC_build_deep_review_104__</option><option value="V2">__LAC_build_deep_review_105__</option></select></div></div><div class="table-wrap"><table><thead><tr><th>Failure</th><th>__LAC_build_deep_review_107__</th><th>__LAC_build_deep_review_108__</th><th>Cameras</th></tr></thead><tbody id="failureRows"></tbody></table></div><p class="note">Checks the physical network path while other components remain healthy. HA, DHCP, VLAN and recording behavior requires testing. The two DC branches share batteries/BMS; two strands in one fiber cable share a damage risk.</p><details><summary>__LAC_build_deep_review_111__</summary>__FIG3__</details></section>
<section id="construction"><h2>What determines the actual installation</h2><div class="split"><div><h3>Recesses, wiring and heat</h3><p>__LAC_build_deep_review_114__</p><p>__LAC_build_deep_review_115__</p><p>__LAC_build_deep_review_116__</p></div><div><h3>Fiber, speed and RuView</h3><p>__LAC_build_deep_review_118__</p><p>UPC and APC must not mate directly. The complete AT&T __LAC_build_deep_review_120__</p><p>__LAC_build_deep_review_121__</p></div></div>
<div id="radio"><h3>Mist settings from the five saved pages</h3><p>__LAC_build_deep_review_123__</p><p><b>__LAC_build_deep_review_124__</b> __LAC_build_deep_review_125__</p><div class="table-wrap"><table><thead><tr><th>AP / archive</th><th>__LAC_build_deep_review_127__</th><th>__LAC_build_deep_review_128__</th><th>__LAC_build_deep_review_129__</th><th>__LAC_build_deep_review_130__</th><th>DFS label</th><th>__LAC_build_deep_review_132__</th></tr></thead><tbody>__RADIO_TABLE__</tbody></table></div><p class="note">__LAC_build_deep_review_133__ <a href="https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html">Juniper power notation</a>.</p><p>__LAC_build_deep_review_135__</p><p>__LAC_build_deep_review_136__ <a href="https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html">Juniper DFS behavior</a>.</p><details><summary>__LAC_build_deep_review_138__</summary>__RADIO_FIGURE__</details><h3>__LAC_build_deep_review_139__</h3><p>__LAC_build_deep_review_140__</p><div class="table-wrap"><table><thead><tr><th>__LAC_build_deep_review_141__</th><th>__LAC_build_deep_review_142__</th><th>__LAC_build_deep_review_143__</th><th>__LAC_build_deep_review_144__</th><th>DFS</th></tr></thead><tbody id="mistPlacementRows">__PLACEMENT_TABLE__</tbody></table></div><p>All <b>__LAC_build_deep_review_147__</b> __LAC_build_deep_review_148__ <b>__LAC_build_deep_review_149__</b>__LAC_build_deep_review_150__ <b>__LAC_build_deep_review_151__</b>__LAC_build_deep_review_152__</p><p class="note">__LAC_build_deep_review_153__ <b>__PLACEMENT_MARGIN__%</b>__LAC_build_deep_review_154__</p><p>__LAC_build_deep_review_155__</p><details><summary>__LAC_build_deep_review_156__</summary>__PLACEMENT_FIGURE__</details><p><a href="research/mist-placement-analysis.md">Placement analysis and alternatives</a> · <a href="exports/mist-placement-candidates.csv">__LAC_build_deep_review_158__</a> · <a href="data/mist-placement-analysis.json">Placement data</a></p><p><a href="research/mist-radio-review.md">Full Mist evidence review</a> · <a href="exports/mist-radio-schedule.csv">Ten-radio CSV</a> · <a href="source/mist-radio-snapshot.json">__LAC_build_deep_review_162__</a></p></div><h3>Four checks before the final specification</h3><ol><li>__LAC_build_deep_review_164__</li><li>__LAC_build_deep_review_165__</li><li>__LAC_build_deep_review_166__</li><li>Exact SFP+ modules, connectors and cable jackets; losses on both fiber links and preservation of PON service.</li></ol>
<p><a href="research/deep-route-analysis.md">Geometry report</a> · <a href="research/deep-network-review.md">Network and installation</a> · <a href="research/deep-camera-power-review.md">Cameras</a> · <a href="data/final-decision.json">Final decision JSON</a> · <a href="route-explorer.html">Complete earlier option atlas</a></p>
<details><summary>__LAC_build_deep_review_173__</summary><ul id="sources"></ul></details></section>
<footer>Local standalone document: embedded data and figures, no network requests. Calculations are reproducible; the live network was not changed. Construction and load assumptions appear beside the conclusions.</footer></main>
<script>const DATA=__DATA__;const Q=id=>document.getElementById(id);const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;');const fmt=(x,n=3)=>Number(x).toFixed(n);const failureNames={house_interconnect_break:'Indoor fiber break',V2_switch_or_DC_branch_failure:__LAC_build_deep_review_176__,V3_switch_or_DC_branch_failure:__LAC_build_deep_review_177__,shed_LAN_fiber_or_shed_switch_failure:__LAC_build_deep_review_178__,PON_strand_only_failure:'PON strand only',shared_shed_cable_cut:'Shared fiber cable cut',common_battery_or_BMS_failure:__LAC_build_deep_review_181__,shared_garage_roof_route_failure:__LAC_build_deep_review_182__};
Q('feeder').innerHTML=DATA.feeder_options.map(x=>`<option value="${x.id}">${esc(x.label)}</option>`).join('');Q('feeder').value='awg10';Q('feeder').onchange=renderPower;
for(const [id,key,value] of [['voltage','source_voltage_v',51.8],['temperature','conductor_temperature_c',60],['camera','camera_pse_scenario_w',10],['drop','pse_drop_scenario_v',.5]]){Q(id).innerHTML=[...new Set(DATA.power.map(x=>x[key]))].sort((a,b)=>a-b).map(x=>`<option>${x}</option>`).join('');Q(id).value=value;Q(id).onchange=renderPower;}
function renderPower(){const rows=DATA.power.filter(x=>x.option_id===Q('feeder').value&&x.source_voltage_v==Q('voltage').value&&x.conductor_temperature_c==Q('temperature').value&&x.camera_pse_scenario_w==Q('camera').value&&x.pse_drop_scenario_v==Q('drop').value);Q('powerRows').innerHTML=rows.map(x=>`<tr><td>${x.switch_id}</td><td>${fmt(x.input_voltage_v)}</td><td><b>${fmt(x.pse_voltage_v)}</b></td><td>${fmt(x.input_current_a)}</td><td>${fmt(x.feeder_loss_w,2)} / ${fmt(x.pse_path_heat_w,2)}</td><td class="${x.conditional_pass?'pass':'fail'}">${x.conditional_pass?'Conditional pass; incomplete budget':'Fails'}</td></tr>`).join('');const w=rows.reduce((s,x)=>s+x.battery_power_w,0);Q('energy').textContent=`Two house branches in this scenario: ${fmt(w,1)} W at battery; ${fmt(w*24/1000,3)} kWh/day at constant load.`;Q('feederNote').textContent=Q('feeder').value==='parallel_awg10'?'Ideal parallel: identical branches; the shared 0.02 ohm contact resistance is NOT halved. Calculation only, not accepted for installation.':'One working pair per switch; contacts 0.02 ohm. An additional disconnected cable does not affect the calculation.';}
Q('wires').innerHTML=DATA.feeder_options.map(o=>{const rows=DATA.feeder_reference.filter(x=>x.option_id===o.id&&x.pse_drop_scenario_v===.5);return `<tr><td>${esc(o.label)}</td>${[__LAC_build_deep_review_183__,__LAC_build_deep_review_184__].map(id=>`<td>${fmt(rows.find(x=>x.switch_id===id).pse_voltage_v)}</td>`).join('')}<td>${o.id==='parallel_awg10'?__LAC_build_deep_review_185__:'Full budget unknown'}</td></tr>`;}).join('');
function renderFailures(){Q('failureRows').innerHTML=DATA.failures.filter(x=>x.root===Q('root').value).map(x=>`<tr><td>${esc(failureNames[x.failure]||x.failure)}</td><td>${x.shed_reachable_count} / 24</td><td>${x.shed_reachable_garage_count} / 4</td><td>${x.shed_reachable_camera_count} / 9</td></tr>`).join('');}Q('root').onchange=renderFailures;
Q('endpoint').innerHTML=__LAC_build_deep_review_extra_001__+DATA.schedule.map(x=>`<option value="${x.endpoint}">${x.endpoint} · ${esc(x.name)}</option>`).join('');
function renderMap(){const picked=Q('endpoint').value;const pts=arr=>arr.map(q=>`${q[0]*50},${q[1]*50}`).join(' ');let svg=DATA.rooms.map(r=>`<polygon points="${pts(r.polygon)}" fill="var(--soft)" stroke="var(--line)"/><text x="${r.label[0]*50}" y="${r.label[1]*50}" font-size="10" fill="var(--muted)" text-anchor="middle">${r.id}</text>`).join('');svg+=DATA.schedule.map(x=>`<polyline points="${pts(x.path)}" fill="none" stroke="${x.switch===__LAC_build_deep_review_187__?'var(--accent)':'var(--ink)'}" stroke-width="${picked===x.endpoint?3:1}" opacity="${picked==='all'||picked===x.endpoint?.85:.12}"/>`).join('');const q=DATA.decision.selected;svg+=`<polyline points="${pts(q.shed_uplink.path_xz)}" fill="none" stroke="var(--warn)" stroke-width="2.5" stroke-dasharray="2 4"/><polyline points="${pts(q.inter_switch_fiber.path_xz)}" fill="none" stroke="var(--warn)" stroke-width="2.5" stroke-dasharray="8 4"/>`;svg+=q.switches.map(s=>`<rect x="${s.x*50-4}" y="${s.z*50-4}" width="8" height="8" fill="var(--ink)"/><text x="${s.x*50+8}" y="${s.z*50}" font-size="12" fill="var(--ink)">${s.id}</text>`).join('');Q('map').innerHTML=svg;Q('cables').innerHTML=DATA.schedule.map(x=>`<tr class="${picked===x.endpoint?'active':''}"><td>${x.endpoint}</td><td>${esc(x.name)}</td><td>${x.switch}</td><td>${x.cut}</td></tr>`).join('');const c=DATA.schedule.find(x=>x.endpoint===picked);Q('pointDetail').textContent=c?`${c.endpoint} → ${c.switch}: geometry ${fmt(c.geometry,2)} m; cut ${c.cut} m including allowances.`:__LAC_build_deep_review_188__;}Q('endpoint').onchange=renderMap;
Q('sources').innerHTML=DATA.sources.map(x=>`<li><a href="${esc(x.url)}">${esc(x.title)}</a></li>`).join('');renderPower();renderFailures();renderMap();
</script></html>'''
    replacements={f'__FIG{i}__':svg for i,svg in enumerate(figs)}
    radio_rows=[]
    for ap in radio['access_points']:
        r24=ap['radio24'];r5=ap['radio5']
        cells=[ap['ap_name']+' / '+ap['archive'],r24['primary_channel'],f"{r24['statistics_power_dbm_per_chain']:g}",r5['primary_channel'],
            ' / '.join(map(str,r5['bonded_20mhz_channels'])),'Yes' if r5['dfs_label_present'] else 'No',
            f"{r5['configured_power_dbm_per_chain']:g} / {r5['statistics_power_dbm_per_chain']:g}"]
        radio_rows.append('<tr>'+''.join('<td>'+escape(str(c))+'</td>' for c in cells)+'</tr>')
    placement_rows=[]
    for row in placement['selected_room_schedule']:
        cells=[row['room_name']+' / '+row['endpoint'],row['ap'],
            f"{row['channel_24']} / {row['power_24_snapshot_dbm_per_chain']:g}",
            str(row['primary_5'])+' / '+'+'.join(map(str,row['bonded_5_channels'])),
            'Yes' if row['dfs_5'] else 'No']
        placement_rows.append('<tr>'+''.join('<td>'+escape(str(c))+'</td>' for c in cells)+'</tr>')
    placement_svg=(R/'radio-figures/23-mist-placement-analysis.svg').read_text()
    replacements.update({'__PLACEMENT_TABLE__':''.join(placement_rows),'__PLACEMENT_FIGURE__':placement_svg[placement_svg.index('<svg'):]})
    replacements['__PLACEMENT_MARGIN__']=f"{placement['search']['weighted_next_tier_excess_pct']:.2f}"
    radio_svg=(R/'radio-figures/22-mist-radio-snapshot.svg').read_text()
    replacements.update({'__DATA__':data,'__RADIO_TABLE__':''.join(radio_rows),'__RADIO_FIGURE__':radio_svg[radio_svg.index('<svg'):]})
    html=inputs.interpolate(html,replacements)
    (R/'atlas.html').write_text('\n'.join(line.rstrip() for line in html.splitlines())+'\n')

    canvas=r'''import {useState,useHostTheme,H1,H2,H3,Text,Row,Stat,Select,Table,Link,LineChart,BarChart} from "cursor/canvas";
const DATA=__DATA__;
export default function HouseFiberReview(){
 const t=useHostTheme();const [feeder,setFeeder]=useState("awg10"),[voltage,setVoltage]=useState("51.8"),[temperature,setTemperature]=useState("60"),[camera,setCamera]=useState("10"),[drop,setDrop]=useState("0.5"),[root,setRoot]=useState(__LAC_build_deep_review_189__),[endpoint,setEndpoint]=useState("all");
 const q=DATA.decision.selected;
 const rows=DATA.power.filter(x=>x.option_id===feeder&&x.source_voltage_v===Number(voltage)&&x.conductor_temperature_c===Number(temperature)&&x.camera_pse_scenario_w===Number(camera)&&x.pse_drop_scenario_v===Number(drop));
 const w=rows.reduce((s,x)=>s+x.battery_power_w,0);
 const opts=(key:"source_voltage_v"|"conductor_temperature_c"|"camera_pse_scenario_w"|"pse_drop_scenario_v")=>[...new Set(DATA.power.map(x=>x[key]))].sort((a,b)=>a-b).map(x=>({value:String(x),label:String(x)}));
 const names:Record<string,string>={house_interconnect_break:"Indoor fiber",V2_switch_or_DC_branch_failure:__LAC_build_deep_review_191__,V3_switch_or_DC_branch_failure:__LAC_build_deep_review_192__,shed_LAN_fiber_or_shed_switch_failure:__LAC_build_deep_review_193__,PON_strand_only_failure:"PON only",shared_shed_cable_cut:"Shared fiber cable",common_battery_or_BMS_failure:__LAC_build_deep_review_195__,shared_garage_roof_route_failure:__LAC_build_deep_review_196__};
 const pts=(a:number[][])=>a.map(p=>`${p[0]*50},${p[1]*50}`).join(" ");
 const sweep=[__LAC_build_deep_review_197__,__LAC_build_deep_review_198__].map(id=>({name:id,tone:id===__LAC_build_deep_review_199__?"info" as const:"neutral" as const,data:[0,.25,.5,1].map(dr=>DATA.power.find(x=>x.option_id==="awg10"&&x.switch_id===id&&x.source_voltage_v===51.8&&x.conductor_temperature_c===60&&x.camera_pse_scenario_w===10&&x.pse_drop_scenario_v===dr)!.pse_voltage_v)}));
 return <div style={{padding:24,color:t.text.primary,background:t.bg.editor}}>
 <H1>__LAC_build_deep_review_200__</H1>
 <Text>__LAC_build_deep_review_201__</Text>
 <Row gap={24}><Stat value=__LAC_build_deep_review_extra_004__ label="Ethernet, cut length"/><Stat value=__LAC_build_deep_review_extra_005__ label="Two fiber cables"/><Stat value=__LAC_build_deep_review_extra_006__ label="DC one-way"/><Stat value=__LAC_build_deep_review_extra_007__ label=__LAC_build_deep_review_204__/></Row>
 <Text>__LAC_build_deep_review_205__</Text>
 <div style={{borderLeft:`3px solid ${t.text.secondary}`,padding:16,background:t.fill.tertiary}}><Text>__LAC_build_deep_review_206__</Text></div>
 <H2>Three options after detailed analysis</H2><Table headers={["Priority","Locations","Ethernet","Purpose"]} rows={[[__LAC_build_deep_review_208__,__LAC_build_deep_review_209__,__LAC_build_deep_review_extra_008__,__LAC_build_deep_review_extra_009__],[__LAC_build_deep_review_210__,__LAC_build_deep_review_extra_010__,__LAC_build_deep_review_extra_011__,__LAC_build_deep_review_extra_012__],[__LAC_build_deep_review_211__,__LAC_build_deep_review_extra_013__,__LAC_build_deep_review_extra_014__,__LAC_build_deep_review_extra_015__]]}/>
 <Text>__LAC_build_deep_review_212__</Text>
 <H3>Height of both switches and Ethernet cut length</H3><Text size="small" tone="secondary">__LAC_build_deep_review_214__</Text>
 <LineChart categories={DATA.heights.map(x=>String(x.height_m))} series={[{name:__LAC_build_deep_review_215__,data:DATA.heights.map(x=>x.main_cut_m),tone:"info"}]} yMin={260} yMax={300} valueSuffix=" m" height={230}/>
 <Text>__LAC_build_deep_review_216__</Text>
 <H2>__LAC_build_deep_review_217__</H2><Select value={endpoint} onChange={setEndpoint} options={[{value:"all",label:__LAC_build_deep_review_218__},...DATA.schedule.map(x=>({value:x.endpoint,label:`${x.endpoint} · ${x.name}`}))]}/>
 <svg viewBox="-35 -20 455 1110" role="img" aria-label="Route plan, X/Z in meters; vertical segments collapsed" style={{width:"100%",maxHeight:760}}>
 {DATA.rooms.map(r=><g key={r.id}><polygon points={pts(r.polygon)} fill={t.fill.tertiary} stroke={t.stroke.primary}/><text x={r.label[0]*50} y={r.label[1]*50} fill={t.text.tertiary} fontSize={11} textAnchor="middle">{r.id}</text></g>)}
 {DATA.schedule.map(c=><polyline key={c.endpoint} points={pts(c.path)} fill="none" stroke={c.switch===__LAC_build_deep_review_219__?t.accent.primary:t.text.secondary} opacity={endpoint==="all"||endpoint===c.endpoint?.8:.1} strokeWidth={endpoint===c.endpoint?3:1}/>)}
 <polyline points={pts(q.shed_uplink.path_xz)} fill="none" stroke={t.text.primary} strokeWidth={2.5} strokeDasharray="2 4"/><polyline points={pts(q.inter_switch_fiber.path_xz)} fill="none" stroke={t.text.primary} strokeWidth={2.5} strokeDasharray="8 4"/>
 {q.switches.map(s=><g key={s.id}><rect x={s.x*50-4} y={s.z*50-4} width={8} height={8} fill={t.text.primary}/><text x={s.x*50+9} y={s.z*50} fontSize={12} fill={t.text.primary}>{s.id}</text></g>)}</svg>
 <Text size="small" tone="secondary">__LAC_build_deep_review_220__</Text>
 <Table headers={["Endpoint","Purpose","Switch","Geometry, m","Cut, m"]} rows={DATA.schedule.filter(x=>endpoint==="all"||endpoint===x.endpoint).map(x=>[x.endpoint,x.name,x.switch,x.geometry.toFixed(2),x.cut])}/>
 <H2>Direct DC with internal PSE losses</H2><Text size="small">Conductor; doubled option is an ideal model only</Text><Select value={feeder} onChange={setFeeder} options={DATA.feeder_options.map(x=>({value:x.id,label:x.label}))}/><Row gap={16}><div><Text size="small">__LAC_build_deep_review_224__</Text><Select value={voltage} onChange={setVoltage} options={opts("source_voltage_v")}/></div><div><Text size="small">Conductor, °C</Text><Select value={temperature} onChange={setTemperature} options={opts("conductor_temperature_c")}/></div><div><Text size="small">Camera, W PSE</Text><Select value={camera} onChange={setCamera} options={opts("camera_pse_scenario_w")}/></div><div><Text size="small">PSE drop, V</Text><Select value={drop} onChange={setDrop} options={opts("pse_drop_scenario_v")}/></div></Row>
 <Table headers={["Switch","Input, V","PSE output, V","Feeder current, A","Feeder / PSE losses, W","Model"]} rows={rows.map(x=>[x.switch_id,x.input_voltage_v.toFixed(3),x.pse_voltage_v.toFixed(3),x.input_current_a.toFixed(3),`${x.feeder_loss_w.toFixed(2)} / ${x.pse_path_heat_w.toFixed(2)}`,x.conditional_pass?"conditional pass":"fails"])}/>
 <Text>{feeder==="parallel_awg10"?"Ideal parallel; identical branches, shared contact resistance is not halved. Not accepted for installation.":"One working pair per switch; a disconnected spare does not change resistance."}</Text><Text>__LAC_build_deep_review_232__ {w.toFixed(1)} W; {(w*24/1000).toFixed(3)} __LAC_build_deep_review_234__</Text>
 <H3>Internal PSE drop changes the margin</H3><Text size="small" tone="secondary">__LAC_build_deep_review_236__</Text>
 <LineChart categories={["0","0.25","0.5","1"]} series={sweep} yMin={49.8} yMax={51.3} valueSuffix=" V" referenceLines={[{value:50,label:__LAC_build_deep_review_237__,tone:"warning"}]} height={250}/>
 <Text>__LAC_build_deep_review_238__</Text>
 <H3>__LAC_build_deep_review_239__</H3><Text>__LAC_build_deep_review_240__</Text><Text>__LAC_build_deep_review_241__</Text><Text>__LAC_build_deep_review_242__</Text>
 <H2>Uplink direction and failures</H2><Select value={root} onChange={setRoot} options={[{value:__LAC_build_deep_review_244__,label:__LAC_build_deep_review_245__},{value:__LAC_build_deep_review_246__,label:__LAC_build_deep_review_247__}]}/>
 <Table headers={["Failure",__LAC_build_deep_review_248__,"Garage","Cameras"]} rows={DATA.failures.filter(x=>x.root===root).map(x=>[names[x.failure]||x.failure,`${x.shed_reachable_count}/24`,`${x.shed_reachable_garage_count}/4`,`${x.shed_reachable_camera_count}/9`])}/>
 <Text size="small" tone="secondary">__LAC_build_deep_review_249__</Text>
 <H2>__LAC_build_deep_review_250__</H2><Text>__LAC_build_deep_review_251__</Text>
 <Text>__LAC_build_deep_review_252__</Text>
 <Table headers={["AP / archive",__LAC_build_deep_review_254__,__LAC_build_deep_review_255__,__LAC_build_deep_review_256__,"DFS label",__LAC_build_deep_review_257__]} rows={DATA.radio_snapshot.access_points.map(a=>[a.ap_name+" / "+a.archive,a.radio24.primary_channel,a.radio24.statistics_power_dbm_per_chain,`${a.radio5.primary_channel} / ${a.radio5.bonded_20mhz_channels.join("+")}`,a.radio5.dfs_label_present?"Yes":"No",`${a.radio5.configured_power_dbm_per_chain} / ${a.radio5.statistics_power_dbm_per_chain}`])}/>
 <Text size="small">__LAC_build_deep_review_258__</Text>
 <Text>__LAC_build_deep_review_extra_016__</Text>
 <Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/research/mist-radio-review.md">__LAC_build_deep_review_260__</Link>
 <H3>__LAC_build_deep_review_261__</H3>
 <Text>__LAC_build_deep_review_262__</Text>
 <Table headers={[__LAC_build_deep_review_263__,__LAC_build_deep_review_264__,__LAC_build_deep_review_265__,__LAC_build_deep_review_266__,"DFS"]} rows={DATA.radio_placement.selected_room_schedule.map(x=>[`${x.room_name} / ${x.endpoint}`,x.ap,`${x.channel_24} / ${x.power_24_snapshot_dbm_per_chain}`,`${x.primary_5} / ${x.bonded_5_channels.join("+")}`,x.dfs_5?"Yes":"No"])}/>
 <Text>All {DATA.radio_placement.search.assignments} __LAC_build_deep_review_268__</Text>
 <Text size="small" tone="secondary">__LAC_build_deep_review_269__ {DATA.radio_placement.search.weighted_next_tier_excess_pct.toFixed(2)}__LAC_build_deep_review_270__</Text>
 <Text>__LAC_build_deep_review_271__</Text>
 <Row gap={16}><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/radio-figures/23-mist-placement-analysis.png">__LAC_build_deep_review_272__</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/research/mist-placement-analysis.md">Placement analysis</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/mist-placement-candidates.csv">__LAC_build_deep_review_274__</Link></Row>
 <H2>Installation and remaining measurements</H2><Text>__LAC_build_deep_review_276__</Text>
 <Text>__LAC_build_deep_review_277__</Text>
 <Text>__LAC_build_deep_review_278__</Text>
 <Row gap={16}><Link href="https://github.com/4alvit/house-fiber-atlas">__LAC_build_deep_review_279__</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/atlas.html">Complete standalone atlas</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/final-port-schedule.csv">Ports CSV</Link><Link href="https://github.com/4alvit/house-fiber-atlas/blob/main/exports/final-routes-3d.dxf">Final DXF</Link></Row>
 </div>;
}'''
    canvas=inputs.interpolate(canvas,{'__DATA__':data})
    (R/'house-fiber-atlas.canvas.tsx').write_text(canvas)
    print(context['build_deep_review_extra_003'])


if __name__ == '__main__':
    from legacy_atlas_inputs import run
    from build_atlas import build as full_bundle
    run(full_bundle)
