"""Export five readable, source-driven figures for the independent review."""
raise SystemExit('Historical private review-figure inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

R = Path(__file__).resolve().parents[1]
OUT = R / 'review-figures'
OUT.mkdir(exist_ok=True)
def read(name): return json.loads((R / name).read_text())
D = read('data/final-decision.json'); Q = D['selected']
A = read('source/architecture.json'); G = read('data/deep-route-analysis.json')
P = read('data/deep-power-analysis.json'); N = read('data/deep-network-review.json')
INK='#203d43'; TEAL='#077e86'; MUT='#65797c'; ORANGE='#ab592d'; LIGHT='#eef3f1'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
    'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
def save(fig,name):
    for ext in ['png','svg']: fig.savefig(OUT/f'{name}.{ext}',dpi=170,bbox_inches='tight')
    path=OUT/f'{name}.svg'
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)
def floor(ax):
    for room in A['rooms']:
        ax.add_patch(Polygon(room['polygon'],facecolor=LIGHT,edgecolor='#a6b5b5',lw=.8))
        ax.text(*room['label'],room['id'],ha='center',color=MUT,fontsize=9)
    ax.set(xlim=(-.5,'REQUIRES_PRIVATE_FLOOR_X_EXTENT'),ylim=('REQUIRES_PRIVATE_FLOOR_Z_EXTENT',-1),xlabel='X, m',ylabel='Z, m → front facade')
    ax.set_aspect('equal');ax.grid(alpha=.15)

# Recommendation: the actual chosen root and three distinct cable roles.
fig=plt.figure(figsize=(16,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[.9,1.5])
ax=fig.add_subplot(gs[0]);floor(ax)
for c in Q['cables']:
    ax.plot(*zip(*c['path_xz']),color=TEAL if c['switch_id']=='REQUIRES_PRIVATE_SWITCH_A' else INK,alpha=.55,lw=.9)
for sw in Q['switches']:
    ax.scatter(sw['x'],sw['z'],s=90,marker='s',color=TEAL if sw['id']=='REQUIRES_PRIVATE_SWITCH_A' else INK,zorder=8)
    ax.annotate(sw['id'],(sw['x'],sw['z']),xytext=(10,-8),textcoords='offset points',fontsize=12,weight='bold')
ax.plot(*zip(*Q['shed_uplink']['path_xz']),color=ORANGE,lw=2.7,ls=':',label='Private uplink assignment omitted')
ax.plot(*zip(*Q['inter_switch_fiber']['path_xz']),color=ORANGE,lw=2,ls='--',label='Separate inter-switch fiber')
ax.scatter('REQUIRES_PRIVATE_PENETRATION_X','REQUIRES_PRIVATE_PENETRATION_Z',color=ORANGE,marker='v',s=60,zorder=9)
ax.annotate('Private penetration inventory omitted',('REQUIRES_PRIVATE_PENETRATION_X','REQUIRES_PRIVATE_PENETRATION_Z'),xytext=(30,-20),textcoords='offset points',fontsize=9)
ax.legend(loc='lower left',fontsize=9);ax.set_title('Room enclosures; cables through attic',weight='bold')
ax=fig.add_subplot(gs[1]);ax.axis('off')
ax.text(0,1,'Private selected root and switch pair omitted',weight='bold',fontsize=19,color=INK,va='top')
ax.text(0,.93,'24-line model; private lengths and allocations omitted',fontsize=14,linespacing=1.7,va='top',color=INK)
for x,label in [(.02,'SHED'),(.39,'Private switch placement'),(.76,'Private switch placement')]:
    ax.add_patch(Rectangle((x,.67),.22,.075,facecolor=LIGHT,edgecolor=MUT))
    ax.text(x+.11,.708,label,ha='center',va='center',weight='bold',fontsize=10)
for x in [.24,.61]: ax.annotate('',(x+.15,.706),(x,.706),arrowprops={'arrowstyle':'<->','color':TEAL,'lw':2})
ax.text(.31,.756,'Private length',ha='center',color=TEAL);ax.text(.685,.756,'Private length',ha='center',color=TEAL)
ax.text(0,.61,'Why the uplink entry changes',weight='bold',fontsize=13,color=INK)
ax.text(0,.575,'Private reachability counts and route delta omitted. No redundant path.',fontsize=12,va='top',linespacing=1.5,color=INK)
ax.text(0,.455,'Locations are candidates for inspection',weight='bold',fontsize=13,color=INK)
ax.text(0,.42,'Private switch coordinates and room mapping omitted.\nRoom-side access and cooling are required. The 78 mm case depth\nexcludes connectors, cable bends and mounting hardware.',fontsize=11.5,va='top',linespacing=1.55,color=INK)
ax.text(0,.265,'Electrical suitability remains unconfirmed',weight='bold',fontsize=13,color=ORANGE)
ax.text(0,.23,'Private selection and calculated margins omitted.\nAt assumed 0.5 V internal drop, 60°C and 10 W per camera:\nDuplicate copper is modeled separately; installation remains unapproved.',fontsize=11.5,va='top',linespacing=1.55,color=INK)
ax.text(0,.065,'Source: final decision and AWG10 calculation, 2026-10-15.\nLengths include design allowances; actual routes are not surveyed.',fontsize=9,color=MUT,va='top')
fig.suptitle('House Fiber Atlas · decision after independent review',fontsize=22,weight='bold',color=INK)
save(fig,'17-final-layout-and-topology')

# Geometry: acknowledge both the computed optimum and the real furniture issue.
fig,axs=plt.subplots(2,2,figsize=(15,11),layout='constrained')
ax=axs[0,0];floor(ax)
for s in G['wall_segments']: ax.plot(*zip(s['start_xz'],s['end_xz']),lw=3,color=TEAL)
for s in Q['switches']: ax.scatter(s['x'],s['z'],s=65,color=INK,marker='s');ax.text(s['x']+.2,s['z'],s['id'])
for s in D['refined_comparison']['sites']: ax.scatter(s['x'],s['z'],s=75,color=ORANGE,marker='x')
ax.set_title('Private wall inventory and sampled result omitted; ≤1 cm spacing.\nSquare: selected; cross: alternative',fontsize=11)
ax=axs[0,1];names=['Private configuration','Private configuration','Private configuration','Private configuration'];vals=['REQUIRES_PRIVATE_CUT_LENGTH','REQUIRES_PRIVATE_CUT_LENGTH','REQUIRES_PRIVATE_CUT_LENGTH','REQUIRES_PRIVATE_CUT_LENGTH']
bars=ax.bar(names,vals,color=[MUT,TEAL,ORANGE,MUT]);ax.bar_label(bars,padding=4)
ax.set(ylabel='Total Ethernet cut lengths, m',ylim=(0,'REQUIRES_PRIVATE_CUT_CHART_LIMIT'),xlabel='Calculated configuration')
ax.set_title('Private geometric advantage omitted',weight='bold');ax.grid(axis='y',alpha=.15)
ax=axs[1,0];h=G['height_sensitivity'];ax.plot([v['height_m'] for v in h],[v['main_cut_m'] for v in h],marker='o',color=TEAL)
ax.set(xlabel='Both switch connection heights above floor, m',ylabel='Total Ethernet cut lengths, m',title='Height sensitivity to 1.8 m; private baseline and result omitted')
ax.grid(alpha=.2)
ax=axs[1,1];ax.axis('off')
ax.text(0,1,'Why the exact length minimum is not selected',weight='bold',fontsize=14,va='top',color=INK)
ax.text(0,.88,'Private geometry, furniture conflicts and output totals omitted.\nThe original +1 m shared-route perturbation remains a scenario.\nThe optimum applies only to the selected wall segments and assumed height in the model.\nUsable cavities and freedom from obstructions are unverified.',fontsize=12,va='top',linespacing=1.7,color=INK)
fig.suptitle('Geometry: length matters, so do access and power',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Source: deep-route-analysis; full geometry × 1.15 + 2 m per Ethernet cable, rounded up. Design, not survey.',fontsize=10)
save(fig,'18-geometry-and-sensitivity')

# Power: all values are scenario outputs, never a promised operating voltage.
fig,axs=plt.subplots(2,2,figsize=(15,10),layout='constrained')
for sw,color in [('REQUIRES_PRIVATE_SWITCH_A',TEAL),('REQUIRES_PRIVATE_SWITCH_B',INK)]:
    rows=sorted([x for x in P['scenarios'] if x['switch_id']==sw and x['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10],key=lambda x:x['pse_drop_scenario_v'])
    axs[0,0].plot([x['pse_drop_scenario_v'] for x in rows],[x['pse_voltage_v'] for x in rows],marker='o',label=sw,color=color)
ax=axs[0,0];ax.axhline(50,color=ORANGE,ls='--',label='Type 2 boundary: 50 V');ax.legend()
ax.set(xlabel='Assumed internal PSE drop, V',ylabel='PSE output voltage, V',title='AWG12: internal losses change the conclusion');ax.grid(alpha=.2)
ax=axs[0,1];rows=[]
for x in P['conductor_comparison']:
    if x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['pse_drop_scenario_v']==.5 and x.get('each_corridor_pse_scenario_w',0)==0 and x['camera_pse_scenario_w']==10:
        rows.append(x)

# Field names are exported explicitly by the independent calculation.
rows=[x for x in rows if x['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and x['conductor_temperature_c']==60 and x['contact_loop_ohm']==.02]
assert len(rows)==3
by={str(x['gauge_awg_scenario']):x for x in rows}
assert set(by)=={'12','10','8'}
keys=sorted(by,key=lambda s:-int(s));vals=[by[k]['pse_voltage_v'] for k in keys]
bars=ax.bar(['AWG'+k for k in keys],vals,color=[MUT,TEAL,INK]);ax.bar_label(bars,fmt='%.3f V',padding=4)
ax.axhline(50,color=ORANGE,ls='--');ax.set(ylim=(49.8,51.1),ylabel='PSE voltage, V',xlabel='Copper conductor gauge',title='Same private route: effect of larger conductors')
ax=axs[1,0]
ss=[x for x in P['sensitivity'] if x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['pse_drop_scenario_v']==.5 and x['case'] in ['reference','hot_75C','contacts_0.05','length_plus10pct']]
lab={'reference':'Baseline: 60°C','hot_75C':'Conductor at 75°C','contacts_0.05':'Contacts: 0.05 Ω','length_plus10pct':'Length +10%'}
bars=ax.barh([lab[x['case']] for x in ss],[x['pse_voltage_v'] for x in ss],color=[TEAL if x['conditional_pass'] else ORANGE for x in ss]);ax.bar_label(bars,fmt='%.3f',padding=5)
ax.axvline(50,color=INK,ls='--');ax.set(xlim=(49.75,50.15),xlabel='PSE voltage, V',ylabel='Separate deviation scenario',title='AWG12: modeled headroom is sensitive');ax.invert_yaxis()
ax=axs[1,1];ax.axis('off');ax.text(0,1,'Conditions for all plots',weight='bold',fontsize=14,va='top',color=INK)
ax.text(0,.88,'APs 30 W PSE each; cameras 10 W each.\nswitch own load 21 W each.\nExcept upper left: PSE drop 0.5 V.\nContacts 0.02 Ω and conductor 60°C unless labeled otherwise.\n\nOther loads remain unconfirmed.\nActual internal drop has not been measured.\nNew cameras are native Ethernet/PoE; models unknown.\n\nAWG10 / AWG8, ΔPSE=1 V: private results omitted.\nThis is a calculation, not installation approval.',va='top',fontsize=11.5,linespacing=1.6,color=INK)
fig.suptitle('Direct DC: account for the entire path to the PSE',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Source: deep-power-analysis. Internal PSE heat is included in feeder current; Ethernet losses are not counted twice.',fontsize=9)
save(fig,'19-power-margins')

# Physical reachability, distinct from application availability.
cases=['house_interconnect_break','REQUIRES_PRIVATE_SWITCH_A_FAILURE','REQUIRES_PRIVATE_SWITCH_B_FAILURE','shed_LAN_fiber_or_shed_switch_failure','PON_strand_only_failure','common_battery_or_BMS_failure']
labels=['Indoor fiber broken','Private switch / its DC feeder','Private switch / its DC feeder','Shed LAN / shed switch','PON strand only','Shared battery / BMS']
fig,axs=plt.subplots(1,2,figsize=(16,6),layout='constrained')
for ax,root in zip(axs,['REQUIRES_PRIVATE_SWITCH_A','REQUIRES_PRIVATE_SWITCH_B']):
    rows=[next(x for x in N['failure_domains'] if x['root']==root and x['failure']==c) for c in cases]
    ys=list(range(len(rows)));ax.barh(ys,[x['shed_reachable_count'] for x in rows],color=LIGHT,edgecolor=MUT,label='All reachable endpoints')
    ax.barh(ys,[x['shed_reachable_garage_count'] for x in rows],color=TEAL,label='Garage endpoints included')
    for y,x in zip(ys,rows): ax.text(x['shed_reachable_count']+.3,y,f"{x['shed_reachable_count']}/24 · garage {x['shed_reachable_garage_count']}",va='center',fontsize=9)
    ax.set(yticks=ys,yticklabels=labels,xlim=(0,32),xlabel='Endpoints with a physical path to shed, count',ylabel='Failed element',title=f'Entry at {root}'+(' — selected' if root=='REQUIRES_PRIVATE_SWITCH_B' else ' — comparison'))
    ax.invert_yaxis();ax.legend(loc='lower right',fontsize=9)
fig.suptitle('Root selection changes failure-domain reachability',fontsize=19,weight='bold',color=INK)
fig.supxlabel('Source: deep-network-review. Physical reachability assumes all other elements work; DHCP/VLAN/HA/recording require separate checks.',fontsize=9)
save(fig,'20-failure-domains')
# Current AWG10 revision: separate the selected conductor from hypothetical parallel.
F=json.loads((R/'data/feeder-options.json').read_text())
fig,axs=plt.subplots(2,2,figsize=(15,10),layout='constrained')
options=['awg12','awg10','awg8','parallel_awg10']; labels=['AWG12','AWG10\nreference','AWG8','2×AWG10\nideal parallel']
ax=axs[0,0]
for drop,color,offset in [(.5,TEAL,-.18),(1,ORANGE,.18)]:
    vals=[next(x['pse_voltage_v'] for x in F['reference'] if x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['option_id']==o and x['pse_drop_scenario_v']==drop) for o in options]
    bars=ax.bar([i+offset for i in range(4)],vals,.36,label=f'PSE drop {drop:g} V',color=color)
    ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=9)
ax.axhline(50,color=INK,ls='--',lw=1)
ax.set(xticks=range(4),xticklabels=labels,ylim=(49.3,51.3),xlabel='Copper conductors per polarity',ylabel='PSE voltage, V',title='Private route: headroom above 50 V');ax.legend(fontsize=9)
ax=axs[0,1]
for o,color in [('awg10',TEAL),('parallel_awg10',INK)]:
    rows=sorted([x for x in F['scenarios'] if x['option_id']==o and x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10],key=lambda x:x['pse_drop_scenario_v'])
    ax.plot([x['pse_drop_scenario_v'] for x in rows],[x['pse_voltage_v'] for x in rows],marker='o',color=color,label='AWG10' if o=='awg10' else '2×AWG10, ideal model')
ax.axhline(50,color=ORANGE,ls='--');ax.set(xlabel='Assumed internal PSE drop, V',ylabel='PSE voltage, V',title='Unmeasured drop changes the result');ax.legend(fontsize=9);ax.grid(alpha=.2)
ax=axs[1,0];vals=[sum(x['feeder_loss_w'] for x in F['reference'] if x['option_id']==o and x['pse_drop_scenario_v']==.5) for o in options]
bars=ax.bar(labels,vals,color=[MUT,TEAL,MUT,INK]);ax.bar_label(bars,fmt='%.2f W',padding=4)
ax.set(xlabel='Option applied to each of two feeders',ylabel='Combined feeder losses, W',ylim=(0,8),title='Two feeders: copper and contact losses')
ax=axs[1,1];ax.axis('off')
ax.text(0,1,'Comparison: two independent AWG10 pairs',weight='bold',fontsize=14,va='top',color=INK)
ax.text(0,.9,'conductor 60°C; AP 30 W; camera 10 W.\n21 W per switch; contacts 0.02 ohm per loop.\nLower left: PSE drop 0.5 V. All values are modeled.\n\nIdeal 2×AWG10 halves copper resistance,\nbut NOT shared contact resistance.\nThe 1.4 A PoE group limit remains.\n\nSpare cable ends require isolation; parallel installation is unapproved.\nOne whole parallel branch opening restores AWG10 behavior.\nActual loads, protection and terminations still need checking.',fontsize=11.5,va='top',linespacing=1.55,color=INK)
fig.suptitle('AWG10 and duplicate copper · calculation 2026-10-15',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Source: feeder-options.json, Southwire SPEC10028 and netPower model. Load budget incomplete; parallel installation unapproved.',fontsize=10)
save(fig,'21-awg10-feeders')
print('Rendered five independent-review figures (PNG/SVG).')
