"""Export five readable, source-driven figures for the independent review.

Requires explicit approved private inputs and a new private output directory.
"""
from render_radio_inputs import run


def build(root, context, expected):
    import json
    from pathlib import Path
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle

    R = root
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
        ax.set(xlim=(-context['plot_034'],context['plot_029']),ylim=(context['plot_030'],-context['plot_004']),xlabel='X, m',ylabel=context['label_071'])
        ax.set_aspect('equal');ax.grid(alpha=.15)

    # Recommendation: the actual chosen root and three distinct cable roles.
    fig=plt.figure(figsize=(16,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[.9,1.5])
    ax=fig.add_subplot(gs[0]);floor(ax)
    for c in Q['cables']:
        ax.plot(*zip(*c['path_xz']),color=TEAL if c['switch_id']==context['selector_003'] else INK,alpha=.55,lw=.9)
    for sw in Q['switches']:
        ax.scatter(sw['x'],sw['z'],s=90,marker='s',color=TEAL if sw['id']==context['selector_003'] else INK,zorder=8)
        ax.annotate(sw['id'],(sw['x'],sw['z']),xytext=(context['plot_031'],-context['plot_029']),textcoords='offset points',fontsize=12,weight='bold')
    ax.plot(*zip(*Q['shed_uplink']['path_xz']),color=ORANGE,lw=2.7,ls=':',label=context['label_046'])
    ax.plot(*zip(*Q['inter_switch_fiber']['path_xz']),color=ORANGE,lw=2,ls='--',label=context['label_047'])
    ax.scatter(context['plot_001'],context['plot_002'],color=ORANGE,marker='v',s=60,zorder=9)
    ax.annotate(context['label_001'],(context['plot_001'],context['plot_002']),xytext=(context['plot_019'],-context['plot_032']),textcoords='offset points',fontsize=9)
    ax.legend(loc='lower left',fontsize=9);ax.set_title(context['label_002'],weight='bold')
    ax=fig.add_subplot(gs[1]);ax.axis('off')
    ax.text(context['plot_003'],context['plot_004'],context['label_003'],weight='bold',fontsize=19,color=INK,va='top')
    ax.text(context['plot_003'],context['plot_005'],context['label_004'],fontsize=14,linespacing=1.7,va='top',color=INK)
    for x,label in [(.02,'SHED'),(.39,context['label_048']),(.76,context['label_049'])]:
        ax.add_patch(Rectangle((x,.67),context['plot_020'],context['plot_021'],facecolor=LIGHT,edgecolor=MUT))
        ax.text(x+.11,context['plot_018'],label,ha='center',va='center',weight='bold',fontsize=10)
    for x in [.24,.61]: ax.annotate('',(x+.15,.706),(x,.706),arrowprops={'arrowstyle':'<->','color':TEAL,'lw':2})
    ax.text(context['plot_006'],context['plot_007'],'39 m',ha='center',color=TEAL);ax.text(context['plot_008'],context['plot_007'],'15 m',ha='center',color=TEAL)
    ax.text(context['plot_003'],context['plot_009'],context['label_005'],weight='bold',fontsize=13,color=INK)
    ax.text(context['plot_003'],context['plot_010'],context['label_006'],fontsize=12,va='top',linespacing=1.5,color=INK)
    ax.text(context['plot_003'],context['plot_011'],context['label_007'],weight='bold',fontsize=13,color=INK)
    ax.text(context['plot_003'],context['plot_012'],context['label_008'],fontsize=11.5,va='top',linespacing=1.55,color=INK)
    ax.text(context['plot_003'],context['plot_013'],context['label_009'],weight='bold',fontsize=13,color=ORANGE)
    ax.text(context['plot_003'],context['plot_014'],context['label_010'],fontsize=11.5,va='top',linespacing=1.55,color=INK)
    ax.text(context['plot_003'],context['plot_015'],context['label_011'],fontsize=9,color=MUT,va='top')
    fig.suptitle(context['label_012'],fontsize=22,weight='bold',color=INK)
    save(fig,'17-final-layout-and-topology')

    # Geometry: acknowledge both the computed optimum and the real furniture issue.
    fig,axs=plt.subplots(2,2,figsize=(15,11),layout='constrained')
    ax=axs[0,0];floor(ax)
    for s in G['wall_segments']: ax.plot(*zip(s['start_xz'],s['end_xz']),lw=3,color=TEAL)
    for s in Q['switches']: ax.scatter(s['x'],s['z'],s=65,color=INK,marker='s');ax.text(s['x']+.2,s['z'],s['id'])
    for s in D['refined_comparison']['sites']: ax.scatter(s['x'],s['z'],s=75,color=ORANGE,marker='x')
    ax.set_title(context['label_013'],fontsize=11)
    ax=axs[0,1];names=[context['label_014'],context['label_015'],context['label_016'],context['label_017']];vals=[context['series_001'],context['series_002'],context['series_003'],context['series_004']]
    bars=ax.bar(names,vals,color=[MUT,TEAL,ORANGE,MUT]);ax.bar_label(bars,padding=4)
    ax.set(ylabel=context['label_050'],ylim=(context['plot_003'],context['plot_022']),xlabel=context['label_051'])
    ax.set_title(context['label_018'],weight='bold');ax.grid(axis='y',alpha=.15)
    ax=axs[1,0];h=G['height_sensitivity'];ax.plot([v['height_m'] for v in h],[v['main_cut_m'] for v in h],marker='o',color=TEAL)
    ax.set(xlabel=context['label_052'],ylabel=context['label_050'],title=context['label_053'])
    ax.grid(alpha=.2)
    ax=axs[1,1];ax.axis('off')
    ax.text(context['plot_003'],context['plot_004'],context['label_019'],weight='bold',fontsize=14,va='top',color=INK)
    ax.text(context['plot_003'],context['plot_016'],context['label_020'],fontsize=12,va='top',linespacing=1.7,color=INK)
    fig.suptitle(context['label_021'],fontsize=21,weight='bold',color=INK)
    fig.supxlabel(context['label_022'],fontsize=10)
    save(fig,'18-geometry-and-sensitivity')

    # Power: all values are scenario outputs, never a promised operating voltage.
    fig,axs=plt.subplots(2,2,figsize=(15,10),layout='constrained')
    for sw,color in [(context['selector_003'],TEAL),(context['selector_004'],INK)]:
        rows=sorted([x for x in P['scenarios'] if x['switch_id']==sw and x['source_voltage_v']==context['scenario_001'] and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10],key=lambda x:x['pse_drop_scenario_v'])
        axs[0,0].plot([x['pse_drop_scenario_v'] for x in rows],[x['pse_voltage_v'] for x in rows],marker='o',label=sw,color=color)
    ax=axs[0,0];ax.axhline(50,color=ORANGE,ls='--',label=context['label_054']);ax.legend()
    ax.set(xlabel=context['label_055'],ylabel=context['label_056'],title=context['label_057']);ax.grid(alpha=.2)
    ax=axs[0,1];rows=[]
    for x in P['conductor_comparison']:
        if x['switch_id']==context['selector_004'] and x['pse_drop_scenario_v']==.5 and x.get('each_corridor_pse_scenario_w',0)==0 and x['camera_pse_scenario_w']==10:
            rows.append(x)

    # Field names are exported explicitly by the independent calculation.
    rows=[x for x in rows if x['source_voltage_v']==context['scenario_001'] and x['conductor_temperature_c']==60 and x['contact_loop_ohm']==.02]
    assert len(rows)==3
    by={str(x['gauge_awg_scenario']):x for x in rows}
    assert set(by)=={'12','10','8'}
    keys=sorted(by,key=lambda s:-int(s));vals=[by[k]['pse_voltage_v'] for k in keys]
    bars=ax.bar(['AWG'+k for k in keys],vals,color=[MUT,TEAL,INK]);ax.bar_label(bars,fmt=context['label_058'],padding=4)
    ax.axhline(50,color=ORANGE,ls='--');ax.set(ylim=(context['plot_023'],context['plot_024']),ylabel=context['label_059'],xlabel=context['label_060'],title=context['label_061'])
    ax=axs[1,0]
    ss=[x for x in P['sensitivity'] if x['switch_id']==context['selector_004'] and x['pse_drop_scenario_v']==.5 and x['case'] in ['reference','hot_75C','contacts_0.05','length_plus10pct']]
    lab={'reference':context['label_023'],'hot_75C':context['label_024'],'contacts_0.05':context['label_025'],'length_plus10pct':context['label_026']}
    bars=ax.barh([lab[x['case']] for x in ss],[x['pse_voltage_v'] for x in ss],color=[TEAL if x['conditional_pass'] else ORANGE for x in ss]);ax.bar_label(bars,fmt='%.3f',padding=5)
    ax.axvline(50,color=INK,ls='--');ax.set(xlim=(context['plot_025'],context['plot_026']),xlabel=context['label_059'],ylabel=context['label_062'],title=context['label_063']);ax.invert_yaxis()
    ax=axs[1,1];ax.axis('off');ax.text(context['plot_003'],context['plot_004'],context['label_027'],weight='bold',fontsize=14,va='top',color=INK)
    ax.text(context['plot_003'],context['plot_016'],context['label_028'],va='top',fontsize=11.5,linespacing=1.6,color=INK)
    fig.suptitle(context['label_029'],fontsize=21,weight='bold',color=INK)
    fig.supxlabel(context['label_030'],fontsize=9)
    save(fig,'19-power-margins')

    # Physical reachability, distinct from application availability.
    cases=['house_interconnect_break',context['selector_001'],context['selector_002'],'shed_LAN_fiber_or_shed_switch_failure','PON_strand_only_failure','common_battery_or_BMS_failure']
    labels=[context['label_031'],context['label_032'],context['label_033'],context['label_034'],context['label_035'],context['label_036']]
    fig,axs=plt.subplots(1,2,figsize=(16,6),layout='constrained')
    for ax,root in zip(axs,[context['selector_003'],context['selector_004']]):
        rows=[next(x for x in N['failure_domains'] if x['root']==root and x['failure']==c) for c in cases]
        ys=list(range(len(rows)));ax.barh(ys,[x['shed_reachable_count'] for x in rows],color=LIGHT,edgecolor=MUT,label=context['label_072'])
        ax.barh(ys,[x['shed_reachable_garage_count'] for x in rows],color=TEAL,label=context['label_073'])
        for y,x in zip(ys,rows): ax.text(x['shed_reachable_count']+.3,y,f"{x['shed_reachable_count']}{context['label_076']}{x['shed_reachable_garage_count']}/4",va='center',fontsize=9)
        ax.set(yticks=ys,yticklabels=labels,xlim=(context['plot_003'],context['plot_033']),xlabel=context['label_074'],ylabel=context['label_075'],title=f"{context['label_079']}{root}"+(context['label_080'] if root==context['selector_004'] else context['label_081']))
        ax.invert_yaxis();ax.legend(loc='lower right',fontsize=9)
    fig.suptitle(context['label_037'],fontsize=19,weight='bold',color=INK)
    fig.supxlabel(context['label_038'],fontsize=9)
    save(fig,'20-failure-domains')
    # Current AWG10 revision: separate the selected conductor from hypothetical parallel.
    F=json.loads((R/'data/feeder-options.json').read_text())
    fig,axs=plt.subplots(2,2,figsize=(15,10),layout='constrained')
    options=['awg12','awg10','awg8','parallel_awg10']; labels=['AWG12',context['label_039'],'AWG8',context['label_040']]
    ax=axs[0,0]
    for drop,color,offset in [(.5,TEAL,-.18),(1,ORANGE,.18)]:
        vals=[next(x['pse_voltage_v'] for x in F['reference'] if x['switch_id']==context['selector_004'] and x['option_id']==o and x['pse_drop_scenario_v']==drop) for o in options]
        bars=ax.bar([i+offset for i in range(4)],vals,.36,label=f"{context['label_077']}{drop:g} V",color=color)
        ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=9)
    ax.axhline(50,color=INK,ls='--',lw=1)
    ax.set(xticks=range(4),xticklabels=labels,ylim=(context['plot_027'],context['plot_028']),xlabel=context['label_064'],ylabel=context['label_059'],title=context['label_065']);ax.legend(fontsize=9)
    ax=axs[0,1]
    for o,color in [('awg10',TEAL),('parallel_awg10',INK)]:
        rows=sorted([x for x in F['scenarios'] if x['option_id']==o and x['switch_id']==context['selector_004'] and x['source_voltage_v']==context['scenario_001'] and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10],key=lambda x:x['pse_drop_scenario_v'])
        ax.plot([x['pse_drop_scenario_v'] for x in rows],[x['pse_voltage_v'] for x in rows],marker='o',color=color,label='AWG10' if o=='awg10' else context['label_078'])
    ax.axhline(50,color=ORANGE,ls='--');ax.set(xlabel=context['label_055'],ylabel=context['label_059'],title=context['label_066']);ax.legend(fontsize=9);ax.grid(alpha=.2)
    ax=axs[1,0];vals=[sum(x['feeder_loss_w'] for x in F['reference'] if x['option_id']==o and x['pse_drop_scenario_v']==.5) for o in options]
    bars=ax.bar(labels,vals,color=[MUT,TEAL,MUT,INK]);ax.bar_label(bars,fmt=context['label_067'],padding=4)
    ax.set(xlabel=context['label_068'],ylabel=context['label_069'],ylim=(context['plot_003'],context['plot_029']),title=context['label_070'])
    ax=axs[1,1];ax.axis('off')
    ax.text(context['plot_003'],context['plot_004'],context['label_041'],weight='bold',fontsize=14,va='top',color=INK)
    ax.text(context['plot_003'],context['plot_017'],context['label_042'],fontsize=11.5,va='top',linespacing=1.55,color=INK)
    fig.suptitle(context['label_043'],fontsize=21,weight='bold',color=INK)
    fig.supxlabel(context['label_044'],fontsize=10)
    save(fig,'21-awg10-feeders')
    print(context['label_045'])


if __name__ == '__main__':
    run('render_deep_review', build)
