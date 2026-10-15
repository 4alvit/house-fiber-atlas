"""Draw the two-house-switch design and export its independent XYZ traces."""
raise SystemExit('Historical private dual-figure inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

R=Path(__file__).resolve().parents[1]
a=json.loads((R/'source/architecture.json').read_text())
r=json.loads((R/'data/dual-results.json').read_text())
p=json.loads((R/'data/dual-power-results.json').read_text())
g=json.loads((R/'source/garage-context.json').read_text())
ends={e['id']:e for e in r['endpoints']}
pairs={q['id']:q for q in r['pairs']}
chosen=pairs['REQUIRES_PRIVATE_SELECTION_PAIR_A']
INK='#193844'; MUT='#637980'; TEAL='#087f87'; BLUE='#5d65b3'; ORANGE='#c26e2c'; BG='#eff4f4'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
caption='Proposed coordinates and lengths, not a field survey. Inspect all cavities, access and cooling.'
def save(fig,name):
    for ext in ['svg','png']: fig.savefig(R/'figures'/f'{name}.{ext}',dpi=170,bbox_inches='tight')
    dest=R/'figures'/f'{name}.svg';dest.write_text('\n'.join(x.rstrip() for x in dest.read_text().splitlines())+'\n')
    plt.close(fig)
def base(ax,labels=True):
    for room in a['rooms']:
        ax.add_patch(Polygon(room['polygon'],facecolor=BG,edgecolor='#97aaae',lw=.8))
        if labels:
            x,z=room['label'];ax.text(x,z,room['id'],ha='center',va='center',fontsize=9,color=MUT)
    for o in a['openings']:
        x0,z0,x1,z1=o['rect_m']
        ax.plot([(x0+x1)/2]*2,[z0,z1],lw=2,c='#84b8c7') if z1-z0>x1-x0 else ax.plot([x0,x1],[(z0+z1)/2]*2,lw=2,c='#84b8c7')
    ax.set_aspect('equal');ax.set_xlim(-.6,'REQUIRES_PRIVATE_PLAN_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_PLAN_EXTENT',-.7)
    ax.set_xlabel('X, m');ax.set_ylabel('Z, m → toward front facade');ax.grid(alpha=.12)
def plan(ax,q,label_ends=True):
    base(ax)
    colors={s['id']:c for s,c in zip(q['switches'],[TEAL,BLUE])}
    for row in q['cables']:
        path=row['path_xz'];ax.plot(*zip(*path),c=colors[row['switch_id']],lw=1,alpha=.6)
    for e in r['endpoints']:
        if e.get('floor')=='garage':continue
        color=colors[q['endpoint_assignment'][e['id']]]
        ax.scatter(e['x'],e['z'],c=color,s=26,marker='s' if e['kind']=='ap' else 'o',zorder=4)
        if label_ends:
            offset={'REQUIRES_PRIVATE_SELECTION_ENDPOINT_A':(-.3,-.38),'REQUIRES_PRIVATE_SELECTION_ENDPOINT_B':(.18,.03),'REQUIRES_PRIVATE_SELECTION_ENDPOINT_C':(-.46,.43),'REQUIRES_PRIVATE_SELECTION_ENDPOINT_D':(-.4,-.28),'REQUIRES_PRIVATE_SELECTION_ENDPOINT_E':(.13,.33),'REQUIRES_PRIVATE_SELECTION_ENDPOINT_F':(-.6,0)}.get(e['id'],(.14,-.18))
            ax.text(e['x']+offset[0],e['z']+offset[1],e['id'],fontsize=7.5,color=color,weight='bold')
    f=q['inter_switch_fiber']['path_xz'];ax.plot(*zip(*f),c=ORANGE,lw=2.5,ls='--',zorder=6)
    f=q['shed_uplink']['path_xz'];ax.plot(*zip(*f),c=INK,lw=2,ls=':',zorder=6)
    ax.text('REQUIRES_PRIVATE_UPLINK_LABEL_X',.2,'to shed',fontsize=8,color=INK)
    for s in q['switches']:
        ax.scatter(s['x'],s['z'],marker='D',s=85,c=colors[s['id']],edgecolors='white',zorder=7)
        ax.text(s['x']+.24,s['z']-.3,s['id'],color=colors[s['id']],weight='bold',fontsize=12,zorder=8)
    x,z=g['roof_route']['roof_entry_xz'];ax.scatter(x,z,marker='v',c=ORANGE,s=55,zorder=8)
    ax.text(x+.24,z+.55,'Private penetration inventory omitted',fontsize=8,color=ORANGE)

# 14: the complete recommended assignment and cut sheet.
fig=plt.figure(figsize=(16,13),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.5])
ax=fig.add_subplot(gs[0]);plan(ax,chosen);ax.set_title('Two room-mounted switches; attic routes',fontsize=12,weight='bold')
ax=fig.add_subplot(gs[1]);ax.axis('off')
ax.text(0,1,'24-line model; private cut length and spare-port result omitted',fontsize=18,weight='bold',va='top',color=INK)
ax.text(0,.953,'REQUIRES_PRIVATE_SWITCH_PLACEMENT_AND_ALLOCATION',fontsize=12,va='top',linespacing=1.6,color=INK)
ax.text(0,.877,'ENDPOINT / PURPOSE',color=MUT,fontsize=9);ax.text(.79,.877,'SWITCH',color=MUT,fontsize=9);ax.text(.99,.877,'CUT LENGTH',ha='right',color=MUT,fontsize=9)
for i,row in enumerate(chosen['cables']):
    y=.845-i*.0257; color=TEAL if row['switch_id']=='REQUIRES_PRIVATE_SELECTION_B' else BLUE
    ax.text(0,y,row['endpoint'],weight='bold',color=color,fontsize=10)
    name=ends[row['endpoint']]['name'].replace('Mist AP63 — ','AP63 · ')
    ax.text(.09,y,name,fontsize=9.5,color=INK)
    ax.text(.80,y,row['switch_id'],weight='bold',color=color)
    ax.text(.99,y,f"{row['cut_m']} m",ha='right',color=INK)
ax.text(0,.195,'TWO SEPARATE OPTICAL CABLES',fontsize=11,weight='bold',color=INK)
ax.text(0,.159,'Private optical and DC routing omitted; the optical links use separate cables.',fontsize=12,va='top',linespacing=1.6,color=INK)
ax.text(0,.058,'Cut lengths include 15% and service loops.\nCable color identifies its switch. Orange dashes: indoor fiber.\nLAN and PON are separate services; private strand assignment omitted.',fontsize=10,va='top',linespacing=1.5,color=MUT)
fig.suptitle('Private primary selection omitted',fontsize=23,weight='bold',color=INK)
fig.supxlabel(caption,fontsize=9);save(fig,'14-dual-layout')

# 15: practical alternatives, with each material kept in its own units.
fig=plt.figure(figsize=(17,13),layout='constrained');gs=fig.add_gridspec(2,3,height_ratios=[2.4,1])
ids=['REQUIRES_PRIVATE_SELECTION_PAIR_A','REQUIRES_PRIVATE_SELECTION_PAIR_B','REQUIRES_PRIVATE_SELECTION_PAIR_C'];titles=['1 · minimum cable length','Private alternative placement omitted','Private alternative placement omitted']
for i,(pid,title) in enumerate(zip(ids,titles)):
    q=pairs[pid];ax=fig.add_subplot(gs[0,i]);plan(ax,q,False)
    ax.set_title(title+'\n'+pid.replace('_',' + ')+f" · {q['copper_cut_m']} m Ethernet",fontsize=12,weight='bold',color=INK)
    ax=fig.add_subplot(gs[1,i]);ax.axis('off')
    s=q['switches'];fiber=q['shed_uplink'];inner=q['inter_switch_fiber']; dc=q['dc_feeders']
    lines=[f"Ports: {s[0]['id']} — {s[0]['rj45_used']}/16; {s[1]['id']} — {s[1]['rj45_used']}/16",f"Shed fiber → {fiber['entry_switch_id']}: {fiber['cut_m']} m",f"Separate inter-switch fiber: {inner['cut_m']} m",'Separate DC: '+' + '.join(str(x['one_way_design_m']) for x in dc)+' m',f"Ethernet geometry: {q['copper_geometric_m']:.1f} m",f"Cut-length rank among 28 pairs: {q['copper_cut_rank']}"]
    ax.text(0,1,'\n'.join(lines),va='top',fontsize=12,linespacing=1.65,color=INK)
    notes=['Private allocation and geometric comparison omitted', 'Private allocation and geometric comparison omitted', 'Private allocation and geometric comparison omitted']
    ax.text(0,.37,notes[i],va='top',fontsize=11,linespacing=1.5,color=ORANGE)
    if i>0:
        ax.text(0,.12,'At 30 W/AP and 15.4 W/camera:\nthis allocation fails PoE limits even at 57 V.',va='top',fontsize=10,color=ORANGE)
fig.suptitle('Model: 8 locations and 28 pairs · lengths, concealment, port allocation',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Assignment: minimum full Ethernet geometry with ≤16 lines per switch. Pair ranking: sum of rounded cuts.\nLabor cost and PoE are excluded from the geometric objective. '+caption,fontsize=9)
save(fig,'15-dual-comparison')

# 16: one shed fiber + independent indoor fiber, four protected battery branches.
fig=plt.figure(figsize=(17,13),layout='constrained');gs=fig.add_gridspec(2,2,height_ratios=[1.15,1])
ax=fig.add_subplot(gs[0,:]);ax.set_xlim(0,17);ax.set_ylim(0,7);ax.axis('off')
def box(x,y,w,h,title,body,color=INK):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=BG,edgecolor=color,lw=1.5))
    ax.text(x+.15,y+h-.15,title,va='top',fontsize=13,weight='bold',color=color)
    ax.text(x+.15,y+h-.62,body,va='top',fontsize=10.5,linespacing=1.5,color=INK)
def link(x0,y0,x1,y1,label,color=INK,dy=.18,style='-'):
    ax.plot([x0,x1],[y0,y1],c=color,lw=2,ls=style);ax.text((x0+x1)/2,(y0+y1)/2+dy,label,ha='center',va='bottom',fontsize=10,color=color)
box(.2,4.65,4.2,1.55,'SHED · netPower 16P','Private attached-device inventory omitted\nLocal DC from battery')
box(6.9,4.65,4,1.55,'Reference switch · netPower 16P','Private port allocation omitted',TEAL)
box(13.2,4.65,3.6,1.55,'Reference switch · netPower 16P','Private port allocation omitted',BLUE)
link(4.4,5.45,6.9,5.45,'10G BiDi\nprivate length',TEAL)
link(10.9,5.45,13.2,5.45,'10G · private length\nseparate cable',ORANGE)
ax.text(.2,6.65,'Model: separate optical links in a chain',fontsize=14,weight='bold',color=INK)
box(.2,.75,4.2,1.55,'Battery model','REQUIRES_PRIVATE_BATTERY_OBSERVATIONS')
box(6.9,.3,4,1.15,'Orion 5 V → Pi 3','Model and current to be verified')
ax.plot([2.3,2.3],[2.3,4.65],c=ORANGE,lw=2);ax.text(2.5,3.45,'F1 · local branch',color=ORANGE,fontsize=10)
ax.plot([4.4,8.9,8.9],[2,2,4.65],c=ORANGE,lw=2);ax.text(7.2,2.35,'F2 · private length AWG12',color=ORANGE,fontsize=10)
ax.plot([4.4,15,15],[1.65,1.65,4.65],c=ORANGE,lw=2);ax.text(12.2,2.05,'F3 · private length AWG12',color=ORANGE,fontsize=10)
link(4.4,.95,6.9,.95,'F4',ORANGE,dy=.15)
ax.text(.2,.05,'F1–F4: separate DC protection at battery. Determine ratings and interrupting capacity after checking cable and fault currents.',fontsize=10,color=MUT)
ax.text(12.1,.7,'An upstream switch or optical failure disconnects the downstream switch.\nA chain, not a redundant path.',fontsize=11,color=INK,ha='center',linespacing=1.45)

ax=fig.add_subplot(gs[1,0])
for sid,color in [('REQUIRES_PRIVATE_SELECTION_B',TEAL),('REQUIRES_PRIVATE_SELECTION_C',BLUE)]:
    for cam,style in [(5,':'),(10,'--'),(15.4,'-')]:
        rows=sorted([q for q in p['scenarios'] if q['plan_id']=='REQUIRES_PRIVATE_SELECTION_PAIR_A' and q['switch_id']==sid and q['temperature_c']==60 and q['camera_pse_scenario_w']==cam],key=lambda q:q['source_voltage_v'])
        ax.plot([q['source_voltage_v'] for q in rows],[max(t['known_current_a'] for t in q['groups']) for q in rows],c=color,ls=style,marker='o',markersize=3,label=f'{sid} · camera {cam:g} W')
ax.axhline(1.4,c=ORANGE,lw=1.7,label='Group limit 1.4 A');ax.set_xlabel('Voltage at battery, V');ax.set_ylabel('Current in most-loaded group, A')
ax.set_title('PoE: the budget of each 8-port group matters',weight='bold',fontsize=13,color=INK);ax.grid(alpha=.18);ax.legend(ncol=2,fontsize=8,loc='upper left')
ax=fig.add_subplot(gs[1,1]);ax.axis('off')
ax.text(0,1,'Scenario: battery private lower limit · conductor 60°C',fontsize=16,va='top',weight='bold',color=INK)
y=.90
for cam in [5,10,15.4]:
    rows=[q for q in p['scenarios'] if q['plan_id']=='REQUIRES_PRIVATE_SELECTION_PAIR_A' and q['temperature_c']==60 and q['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and q['camera_pse_scenario_w']==cam]
    energy=next(q for q in p['energy_combined'] if q['plan_id']=='REQUIRES_PRIVATE_SELECTION_PAIR_A' and q['temperature_c']==60 and q['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and q['camera_pse_scenario_w']==cam)
    suffix=' · PoE limits exceeded' if not energy['known_scope_valid'] else ''
    ax.text(0,y,f"Cameras at {cam:g} W PSE → {energy['daily_kwh']:.2f} kWh/day"+suffix,weight='bold',fontsize=11.5,color=ORANGE if suffix else INK)
    ax.text(0,y-.045,'; '.join(f"{q['switch_id']}: {q['switch_voltage_v']:.2f} V / {q['loss_w']:.2f} W loss" for q in rows),fontsize=10.5,color=MUT)
    y-=.145
ax.text(0,.435,'Reserved-power scenario, not measured consumption.',fontsize=12,weight='bold',color=ORANGE)
ax.text(0,.38,'Each AP assumes 30 W at PSE; switch own load 21 W.\nOther lines lack confirmed PoE budgets.\nShed switch, NAS, routers and Pi excluded from daily figures.\n\nPrivate allocation results omitted; the original comparison excludes unknown loads and internal PSE losses.\n\nCamera models/peaks and other PoE loads are needed.\nDirect supply of all devices remains unverified.',fontsize=11,va='top',linespacing=1.5,color=INK)
fig.suptitle('Model: Three switches · two independent house feeders · one shed optical link',fontsize=22,weight='bold',color=INK)
fig.supxlabel('AWG12 pure copper; two working conductors per feeder.\nVerify gauge, outdoor rating, terminations and protection separately. '+caption,fontsize=9)
save(fig,'16-dual-power')

out=['0','SECTION','2','HEADER','9','$INSUNITS','70','6','0','ENDSEC','0','SECTION','2','ENTITIES']
def line(layer,pts):
    out.extend(['0','POLYLINE','8',layer,'66','1','70','8'])
    for x,y,z in pts:out.extend(['0','VERTEX','8',layer,'10',str(x),'20',str(z),'30',str(y),'70','32'])
    out.extend(['0','SEQEND','8',layer])
for room in a['rooms']:line('FLOOR_'+room['id'],[[x,0,z] for x,z in room['polygon']+[room['polygon'][0]]])
for q in r['pairs']+json.loads((R/'data/dual-balanced-alternatives.json').read_text())['scenarios']:
    for row in q['cables']:line(q['id']+'_'+row['switch_id']+'_'+row['endpoint'],row['route_xyz'])
    line(q['id']+'_FIBER_SHED',q['shed_uplink']['route_xyz'])
    line(q['id']+'_FIBER_INDOOR',q['inter_switch_fiber']['route_xyz'])
    for dc in q['dc_feeders']:line(q['id']+'_DC_'+dc['switch_id'],dc['route_xyz'])
out+=['0','ENDSEC','0','EOF'];(R/'exports/dual-routes-3d.dxf').write_text('\n'.join(out)+'\n')
print('Rendered dual figures14–16 and28 original +3 alternate assignments as XYZ DXF.')
