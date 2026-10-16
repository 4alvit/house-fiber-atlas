"""Render reproducible DC architecture and performance from checked power results.

Requires explicit approved private inputs and a new private output directory.
"""
from render_radio_inputs import run


def build(root, context, expected):
    import csv, json
    from pathlib import Path
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    R = root
    r=json.loads((R/'data/power-results.json').read_text())
    p=r['parameters']
    ACC='#007c83'; BLUE='#416caa'; INK='#1e3540'; MUT='#637980'; ORANGE='#b56527'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
    def save(fig,name):
        fig.text(context['plot_014'],-context['plot_023'],context['label_033'],ha='center',fontsize=10,weight='bold',color=ORANGE)
        fig.savefig(R/'figures'/f'{name}.svg',bbox_inches='tight')
        f=R/'figures'/f'{name}.svg'; f.write_text('\n'.join(s.rstrip() for s in f.read_text().splitlines())+'\n')
        fig.savefig(R/'figures'/f'{name}.png',dpi=170,bbox_inches='tight'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(18,11));ax.set_xlim(context['plot_001'],context['plot_002']);ax.set_ylim(context['plot_001'],context['plot_003']);ax.axis('off')
    def box(x,y,w,h,title,body,color=ACC):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08,rounding_size=0.12',facecolor='#f0f5f4',edgecolor=color,lw=1.4))
        ax.text(x+.18,y+h-.2,title,ha='left',va='top',fontsize=12.5,weight='bold',color=color)
        ax.text(x+.18,y+h-.68,body,ha='left',va='top',fontsize=11,linespacing=1.55,color=INK)
    def arrow(a,b,label=None):
        ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':ACC,'lw':2})
        if label:ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.14,label,ha='center',va='bottom',fontsize=10,color=INK)
    ax.text(context['plot_001'],context['plot_004'],context['label_001'],fontsize=24,weight='bold',color=INK)
    ax.text(context['plot_001'],context['plot_005'],context['label_002'],fontsize=12,color=MUT)
    box(.1,4.7,3.05,3.2,context['label_003'],context['label_004'])
    arrow((3.23,6.3),(4.05,6.3));ax.plot([context['plot_016'],context['plot_016']],[context['plot_017'],context['plot_018']],c=ACC,lw=2)
    box(4.65,7.85,2.6,1.35,context['label_005'],context['label_006'])
    arrow((4.05,8.5),(4.57,8.5));arrow((7.33,8.5),(11.35,8.5),context['label_007'])
    box(11.45,7.35,6.35,2.5,context['label_008'],f"{context['label_034']}{p['switch']['required_copper_lines']}{context['label_035']}{p['switch']['copper_port_deficit']}{context['label_036']}")
    box(4.65,5.15,2.6,1.35,context['label_009'],context['label_010'])
    arrow((4.05,5.8),(4.57,5.8));arrow((7.33,5.8),(11.35,5.8),context['label_011'])
    box(11.45,4.8,6.35,2.1,context['label_012'],context['label_013'])
    box(4.65,2.05,2.6,1.35,context['label_014'],context['label_015'])
    arrow((4.05,2.7),(4.57,2.7));arrow((7.33,2.7),(8.25,2.7))
    box(8.35,1.85,4.0,1.95,context['label_016'],context['label_017'],BLUE)
    arrow((12.43,2.7),(13.75,2.7),context['label_018'])
    box(13.85,1.85,3.95,1.95,context['label_019'],context['label_020'],BLUE)
    ax.text(context['plot_006'],context['plot_007'],context['label_021'],fontsize=11,color=MUT,linespacing=1.5,va='top')
    ax.text(context['plot_006'],context['plot_008'],context['label_022'],fontsize=11,color=INK)
    ax.text(context['plot_006'],context['plot_009'],context['label_023'],fontsize=11,color=INK)
    ax.text(context['plot_006'],context['plot_010'],context['label_024'],fontsize=10,color=MUT)
    fig.subplots_adjust(left=.025,right=.99,bottom=.03,top=.97);save(fig,'11-dc-power')

    fig,axs=plt.subplots(2,2,figsize=(15,11),layout='constrained')
    colors=[MUT,ACC,BLUE,ORANGE]
    ax=axs[0,0]
    for load,c in zip(p['scenarios']['switch_loads_w'],colors):
        rows=[s for s in r['curve'] if s['switch_load_w']==load]
        ax.plot([s['source_voltage_v'] for s in rows],[s['switch_voltage_v'] for s in rows],label=f'{load} W',c=c,lw=2)
    ax.axhspan(48,57,color=ACC,alpha=.08);ax.axhline(48,c=INK,lw=.8,ls='--');ax.axhline(57,c=INK,lw=.8,ls='--');ax.axvline(context['scenario_001'],c=INK,lw=1,ls=':')
    ax.text(context['plot_011'],context['plot_012'],context['label_025'],fontsize=9,rotation=90,va='bottom',color=INK)
    ax.set(xlim=(context['plot_024'],context['plot_025']),ylim=(context['plot_026'],context['plot_025']),xlabel=context['label_037'],ylabel=context['label_038'],title=context['label_039'])
    ax.legend(title=context['label_040'],ncol=2,fontsize=9,title_fontsize=9,loc='upper left');ax.grid(alpha=.15)
    ax=axs[0,1]
    for temp,c in [(25,BLUE),(60,ORANGE)]:
        rows=[s for s in r['scenarios'] if s['candidate']==context['selector_001'] and s['temperature_c']==temp and s['source_voltage_v']==context['scenario_001']]
        ax.plot([s['switch_load_w'] for s in rows],[s['loss_w'] for s in rows],'-o',label=f"{context['label_053']}{temp} °C",c=c,lw=2)
    ax.set(xlabel=context['label_041'],ylabel=context['label_042'],title=context['label_043']);ax.set_xticks([context['plot_019'],context['plot_020'],context['plot_021'],context['plot_022']]);ax.legend(fontsize=10);ax.grid(alpha=.15)
    s=next(s for s in r['scenarios'] if s['candidate']==context['selector_001'] and s['temperature_c']==60 and s['source_voltage_v']==context['scenario_001'] and s['switch_load_w']==160)
    ax.text(context['plot_013'],context['plot_008'],f"{context['label_044']}{s['switch_voltage_v']:.2f}{context['label_045']}{s['loss_w']:.2f}{context['label_046']}{s['current_a']:.2f} A",transform=ax.transAxes,va='top',fontsize=11,color=INK)
    ax=axs[1,0]; vals=[60,90,57*1.4];labels=[context['label_026'],context['label_027'],context['label_028']]
    bars=ax.bar(labels,vals,color=[ACC,ORANGE,MUT],width=.6)
    for b,v in zip(bars,vals):ax.text(b.get_x()+b.get_width()/2,v+2,f'{v:g} W',ha='center')
    ax.set(ylim=(context['plot_001'],context['plot_021']),ylabel=context['label_047'],title=context['label_048'])
    ax.text(context['plot_014'],context['plot_015'],context['label_029'],transform=ax.transAxes,ha='center',va='top',fontsize=10,color=INK);ax.grid(axis='y',alpha=.15)
    ax=axs[1,1];rows=[s for s in r['energy_examples'] if s['candidate']==context['selector_001']];x=range(len(rows));base=[s['switch_daily_kwh'] for s in rows];loss=[s['cable_and_connectors_daily_loss_kwh'] for s in rows]
    ax.bar(x,base,color=ACC,label=context['label_049']);ax.bar(x,loss,bottom=base,color=ORANGE,label=context['label_050'])
    for i,s in enumerate(rows):ax.text(i,s['battery_daily_kwh']+.08,f"{s['battery_daily_kwh']:.2f}",ha='center')
    ax.set_xticks(list(x),[str(s['switch_load_w'])+' W' for s in rows]);ax.set(ylim=(context['plot_001'],context['plot_027']),ylabel=context['label_051'],title=context['label_052']);ax.legend(loc='upper left',fontsize=10);ax.grid(axis='y',alpha=.15)
    fig.suptitle(context['label_030'],fontsize=20,color=INK)
    fig.supxlabel(context['label_031'],fontsize=10,color=MUT)
    save(fig,'12-dc-performance')
    with (R/'exports/power-route-vertices.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['candidate','vertex','x_m','y_m','z_m','status'])
        for b in r['baselines']:
            for i,xyz in enumerate(b['route_xyz']):w.writerow([b['candidate'],i,*xyz,context['label_054']])
    print(context['label_032'])


if __name__ == '__main__':
    run('render_power_figures', build)
