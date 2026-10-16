"""Draw the two-house-switch design and export its independent XYZ traces.

Requires explicit approved private inputs and a new private output directory.
"""
from render_radio_inputs import run


def build(root, context, expected):
    import json, math
    from pathlib import Path
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

    R = root
    a=json.loads((R/'source/architecture.json').read_text())
    r=json.loads((R/'data/dual-results.json').read_text())
    p=json.loads((R/'data/dual-power-results.json').read_text())
    g=json.loads((R/'source/garage-context.json').read_text())
    ends={e['id']:e for e in r['endpoints']}
    pairs={q['id']:q for q in r['pairs']}
    chosen=pairs[context['selector_001']]
    INK='#193844'; MUT='#637980'; TEAL='#087f87'; BLUE='#5d65b3'; ORANGE='#c26e2c'; BG='#eff4f4'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
    caption=context['label_001']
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
        ax.set_aspect('equal');ax.set_xlim(-context['plot_037'],context['plot_025']);ax.set_ylim(context['plot_026'],-context['plot_022'])
        ax.set_xlabel('X, m');ax.set_ylabel(context['label_041']);ax.grid(alpha=.12)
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
                offset={context['selector_006']:(-.3,-.38),context['selector_007']:(.18,.03),context['selector_008']:(-.46,.43),context['selector_009']:(-.4,-.28),context['selector_010']:(.13,.33),context['selector_011']:(-.6,0)}.get(e['id'],(.14,-.18))
                ax.text(e['x']+offset[0],e['z']+offset[1],e['id'],fontsize=7.5,color=color,weight='bold')
        f=q['inter_switch_fiber']['path_xz'];ax.plot(*zip(*f),c=ORANGE,lw=2.5,ls='--',zorder=6)
        f=q['shed_uplink']['path_xz'];ax.plot(*zip(*f),c=INK,lw=2,ls=':',zorder=6)
        ax.text(context['plot_027'],context['plot_012'],context['label_042'],fontsize=8,color=INK)
        for s in q['switches']:
            ax.scatter(s['x'],s['z'],marker='D',s=85,c=colors[s['id']],edgecolors='white',zorder=7)
            ax.text(s['x']+.24,s['z']-.3,s['id'],color=colors[s['id']],weight='bold',fontsize=12,zorder=8)
        x,z=g['roof_route']['roof_entry_xz'];ax.scatter(x,z,marker='v',c=ORANGE,s=55,zorder=8)
        ax.text(x+.24,z+.55,context['label_043'],fontsize=8,color=ORANGE)

    # 14: the complete recommended assignment and cut sheet.
    fig=plt.figure(figsize=(16,13),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.5])
    ax=fig.add_subplot(gs[0]);plan(ax,chosen);ax.set_title(context['label_002'],fontsize=12,weight='bold')
    ax=fig.add_subplot(gs[1]);ax.axis('off')
    ax.text(context['plot_001'],context['plot_002'],context['label_003'],fontsize=18,weight='bold',va='top',color=INK)
    ax.text(context['plot_001'],context['plot_003'],context['label_004'],fontsize=12,va='top',linespacing=1.6,color=INK)
    ax.text(context['plot_001'],context['plot_004'],context['label_005'],color=MUT,fontsize=9);ax.text(context['plot_005'],context['plot_004'],'SWITCH',color=MUT,fontsize=9);ax.text(context['plot_006'],context['plot_004'],context['label_006'],ha='right',color=MUT,fontsize=9)
    for i,row in enumerate(chosen['cables']):
        y=.845-i*.0257; color=TEAL if row['switch_id']==context['selector_004'] else BLUE
        ax.text(context['plot_001'],y,row['endpoint'],weight='bold',color=color,fontsize=10)
        name=ends[row['endpoint']]['name'].replace(context['label_044'],context['label_045'])
        ax.text(context['plot_028'],y,name,fontsize=9.5,color=INK)
        ax.text(context['plot_029'],y,row['switch_id'],weight='bold',color=color)
        ax.text(context['plot_006'],y,f"{row['cut_m']} m",ha='right',color=INK)
    ax.text(context['plot_001'],context['plot_007'],context['label_007'],fontsize=11,weight='bold',color=INK)
    ax.text(context['plot_001'],context['plot_008'],context['label_008'],fontsize=12,va='top',linespacing=1.6,color=INK)
    ax.text(context['plot_001'],context['plot_009'],context['label_009'],fontsize=10,va='top',linespacing=1.5,color=MUT)
    fig.suptitle(context['label_010'],fontsize=23,weight='bold',color=INK)
    fig.supxlabel(caption,fontsize=9);save(fig,'14-dual-layout')

    # 15: practical alternatives, with each material kept in its own units.
    fig=plt.figure(figsize=(17,13),layout='constrained');gs=fig.add_gridspec(2,3,height_ratios=[2.4,1])
    ids=[context['selector_001'],context['selector_002'],context['selector_003']];titles=[context['label_011'],context['label_012'],context['label_013']]
    for i,(pid,title) in enumerate(zip(ids,titles)):
        q=pairs[pid];ax=fig.add_subplot(gs[0,i]);plan(ax,q,False)
        ax.set_title(title+'\n'+pid.replace('_',' + ')+f" · {q['copper_cut_m']}{context['label_059']}",fontsize=12,weight='bold',color=INK)
        ax=fig.add_subplot(gs[1,i]);ax.axis('off')
        s=q['switches'];fiber=q['shed_uplink'];inner=q['inter_switch_fiber']; dc=q['dc_feeders']
        lines=[f"{context['label_053']}{s[0]['id']} — {s[0]['rj45_used']}/16; {s[1]['id']} — {s[1]['rj45_used']}/16",f"{context['label_054']}{fiber['entry_switch_id']}: {fiber['cut_m']} m",f"{context['label_055']}{inner['cut_m']} m",context['label_060']+' + '.join(str(x['one_way_design_m']) for x in dc)+' m',f"{context['label_056']}{q['copper_geometric_m']:.1f} m",f"{context['label_057']}{q['copper_cut_rank']}"]
        ax.text(context['plot_001'],context['plot_002'],'\n'.join(lines),va='top',fontsize=12,linespacing=1.65,color=INK)
        notes=[context['label_046'], context['label_047'], context['label_048']]
        ax.text(context['plot_001'],context['plot_030'],notes[i],va='top',fontsize=11,linespacing=1.5,color=ORANGE)
        if i>0:
            ax.text(context['plot_001'],context['plot_038'],context['label_058'],va='top',fontsize=10,color=ORANGE)
    fig.suptitle(context['label_014'],fontsize=21,weight='bold',color=INK)
    fig.supxlabel(context['label_049']+caption,fontsize=9)
    save(fig,'15-dual-comparison')

    # 16: one shed fiber + independent indoor fiber, four protected battery branches.
    fig=plt.figure(figsize=(17,13),layout='constrained');gs=fig.add_gridspec(2,2,height_ratios=[1.15,1])
    ax=fig.add_subplot(gs[0,:]);ax.set_xlim(context['plot_001'],context['plot_010']);ax.set_ylim(context['plot_001'],context['plot_011']);ax.axis('off')
    def box(x,y,w,h,title,body,color=INK):
        ax.add_patch(Rectangle((x,y),w,h,facecolor=BG,edgecolor=color,lw=1.5))
        ax.text(x+.15,y+h-.15,title,va='top',fontsize=13,weight='bold',color=color)
        ax.text(x+.15,y+h-.62,body,va='top',fontsize=10.5,linespacing=1.5,color=INK)
    def link(x0,y0,x1,y1,label,color=INK,dy=.18,style='-'):
        ax.plot([x0,x1],[y0,y1],c=color,lw=2,ls=style);ax.text((x0+x1)/2,(y0+y1)/2+dy,label,ha='center',va='bottom',fontsize=10,color=color)
    box(.2,4.65,4.2,1.55,context['label_015'],context['label_016'])
    box(6.9,4.65,4,1.55,context['label_017'],context['label_018'],TEAL)
    box(13.2,4.65,3.6,1.55,context['label_019'],context['label_020'],BLUE)
    link(4.4,5.45,6.9,5.45,context['label_021'],TEAL)
    link(10.9,5.45,13.2,5.45,context['label_022'],ORANGE)
    ax.text(context['plot_012'],context['plot_013'],context['label_023'],fontsize=14,weight='bold',color=INK)
    box(.2,.75,4.2,1.55,context['label_024'],context['label_025'])
    box(6.9,.3,4,1.15,context['label_026'],context['label_027'])
    ax.plot([context['plot_031'],context['plot_031']],[context['plot_031'],context['plot_027']],c=ORANGE,lw=2);ax.text(context['plot_014'],context['plot_015'],context['label_028'],color=ORANGE,fontsize=10)
    ax.plot([context['plot_032'],context['plot_033'],context['plot_033']],[context['plot_034'],context['plot_034'],context['plot_027']],c=ORANGE,lw=2);ax.text(context['plot_016'],context['plot_017'],context['label_029'],color=ORANGE,fontsize=10)
    ax.plot([context['plot_032'],context['plot_035'],context['plot_035']],[context['plot_036'],context['plot_036'],context['plot_027']],c=ORANGE,lw=2);ax.text(context['plot_018'],context['plot_019'],context['label_030'],color=ORANGE,fontsize=10)
    link(4.4,.95,6.9,.95,'F4',ORANGE,dy=.15)
    ax.text(context['plot_012'],context['plot_020'],context['label_031'],fontsize=10,color=MUT)
    ax.text(context['plot_021'],context['plot_022'],context['label_032'],fontsize=11,color=INK,ha='center',linespacing=1.45)

    ax=fig.add_subplot(gs[1,0])
    for sid,color in [(context['selector_004'],TEAL),(context['selector_005'],BLUE)]:
        for cam,style in [(5,':'),(10,'--'),(15.4,'-')]:
            rows=sorted([q for q in p['scenarios'] if q['plan_id']==context['selector_001'] and q['switch_id']==sid and q['temperature_c']==60 and q['camera_pse_scenario_w']==cam],key=lambda q:q['source_voltage_v'])
            ax.plot([q['source_voltage_v'] for q in rows],[max(t['known_current_a'] for t in q['groups']) for q in rows],c=color,ls=style,marker='o',markersize=3,label=f"{sid}{context['label_064']}{cam:g} W")
    ax.axhline(1.4,c=ORANGE,lw=1.7,label=context['label_050']);ax.set_xlabel(context['label_033']);ax.set_ylabel(context['label_034'])
    ax.set_title(context['label_035'],weight='bold',fontsize=13,color=INK);ax.grid(alpha=.18);ax.legend(ncol=2,fontsize=8,loc='upper left')
    ax=fig.add_subplot(gs[1,1]);ax.axis('off')
    ax.text(context['plot_001'],context['plot_002'],context['label_036'],fontsize=16,va='top',weight='bold',color=INK)
    y=.90
    for cam in [5,10,15.4]:
        rows=[q for q in p['scenarios'] if q['plan_id']==context['selector_001'] and q['temperature_c']==60 and q['source_voltage_v']==context['scenario_001'] and q['camera_pse_scenario_w']==cam]
        energy=next(q for q in p['energy_combined'] if q['plan_id']==context['selector_001'] and q['temperature_c']==60 and q['source_voltage_v']==context['scenario_001'] and q['camera_pse_scenario_w']==cam)
        suffix=context['label_051'] if not energy['known_scope_valid'] else ''
        ax.text(context['plot_001'],y,f"{context['label_061']}{cam:g}{context['label_062']}{energy['daily_kwh']:.2f}{context['label_063']}"+suffix,weight='bold',fontsize=11.5,color=ORANGE if suffix else INK)
        ax.text(context['plot_001'],y-.045,'; '.join(f"{q['switch_id']}: {q['switch_voltage_v']:.2f} V / {q['loss_w']:.2f}{context['label_065']}" for q in rows),fontsize=10.5,color=MUT)
        y-=.145
    ax.text(context['plot_001'],context['plot_023'],context['label_037'],fontsize=12,weight='bold',color=ORANGE)
    ax.text(context['plot_001'],context['plot_024'],context['label_038'],fontsize=11,va='top',linespacing=1.5,color=INK)
    fig.suptitle(context['label_039'],fontsize=22,weight='bold',color=INK)
    fig.supxlabel(context['label_052']+caption,fontsize=9)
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
    print(context['label_040'])


if __name__ == '__main__':
    run('render_dual_figures', build)
