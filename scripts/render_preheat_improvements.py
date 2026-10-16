"""Publication-style comparison, all values from the reproducible synthetic model."""

def build(inputs, write_figure):
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    D=inputs['model']
    ids=['base','compact','split','slim','slim140','surface']
    labels=['2×50 m · ¾ in','2×25 m · ¾ in','4×25 m · ¾ in','4×25 m · ½ in','4×35 m · ½ in','2×25 m · h target 12']
    colors=['#1b727b','#869899','#678c91','#a4b7b6','#536a79','#b16a3c']
    plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#24414a','text.color':'#24414a','xtick.color':'#526970','ytick.color':'#526970'})
    fig,axs=plt.subplots(2,2,figsize=(16,11),facecolor='#fafaf6')
    for ax in axs.flat:ax.set_facecolor('#fafaf6');ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    ss=[next(x for x in D['steady'] if x['design_id']==i and x['flow_lpm']==8) for i in ids]
    axs[0,0].bar(np.arange(6),[x['steady_heat_w'] for x in ss],color=colors)
    axs[0,0].set(title='Steady heat pickup at 45°C / 8 L/min',ylabel='Heat delivered to flowing water (W)',xticks=np.arange(6),xticklabels=labels,ylim=(0,1100))
    for i,x in enumerate(ss):axs[0,0].text(i,x['steady_heat_w']+20,f"{x['steady_heat_w']:.0f}",ha='center',fontsize=10)
    axs[0,1].bar(np.arange(6),[x['total_water_l'] for x in ss],color=colors)
    axs[0,1].set(title='Added water volume, including 20 m common pipe',ylabel='Potable water inventory (L)',xticks=np.arange(6),xticklabels=labels,ylim=(0,33))
    for i,x in enumerate(ss):axs[0,1].text(i,x['total_water_l']+.5,f"{x['total_water_l']:.1f}",ha='center',fontsize=10)
    for ax in axs[0]:ax.tick_params(axis='x',labelrotation=25);ax.set_xlabel('Equal parallel-branch layout')
    for k,i in enumerate(['base','compact','surface']):
     vals=[next(x for x in D['transient'] if x['design_id']==i and x['schedule_id']==s and x['attic_peak_c']==45)['delivered_signed_heat_kwh'] for s in ['morning','sun','evening','distributed']]
     axs[1,0].bar(np.arange(4)+(k-1)*.24,vals,width=.23,color=colors[ids.index(i)],label=labels[ids.index(i)])
    axs[1,0].set(title='Draw timing changes the result',ylabel='Signed heat at Rheem inlet (kWh per synthetic day)',xlabel='150 L/day through the inlet path; 8 L/min while drawing',xticks=np.arange(4),xticklabels=['07:00 only','14:00 only','20:00 only','4 draws'])
    axs[1,0].axhline(0,color='#526970',lw=.6);axs[1,0].legend(frameon=False,fontsize=9)
    for i in ['base','surface']:
     c=next(x for x in D['transient'] if x['design_id']==i and x['schedule_id']=='sun' and x['attic_peak_c']==45)
     axs[1,1].plot([x['cumulative_l'] for x in c['draw_trace']],[x['outlet_c'] for x in c['draw_trace']],label=labels[ids.index(i)],color=colors[ids.index(i)],lw=2)
    axs[1,1].axhline(20,color='#8b9b9b',ls='--',lw=1,label='20°C cold reference')
    axs[1,1].set(title='Warm first volume is finite',xlabel='Cumulative inlet water during the 14:00 draw (L)',ylabel='Water at proposed Rheem inlet (°C)',ylim=(18,47));axs[1,1].legend(frameon=False,fontsize=9)
    fig.suptitle('32 · Improve useful delivery, not pipe length alone',fontsize=23,x=.06,ha='left',y=.98,weight='bold')
    fig.text(.06,.932,'No tank, heat exchanger or pump. All curves are model comparisons, not measurements or approved inlet temperatures.',fontsize=11)
    fig.text(.06,.048,'Transient profile: attic 18°C overnight → 45°C at 14:00 → 18°C at 22:00; common-pipe surroundings 23°C.\nWater and PEX-wall storage included. h=12 is an unverified surface-improvement target; faster heating also means faster cooling.\nSame 150 L inlet volume is not necessarily equal household hot-water service. Source: data/preheat-improvements.json.',fontsize=9.4,linespacing=1.5)
    fig.subplots_adjust(left=.07,right=.97,top=.88,bottom=.18,hspace=.55,wspace=.23)
    for ext in ['png','svg']:
     p=f'thermal-figures/32-preheat-improvement-comparison.{ext}'
     write_figure(fig, p,dpi=160,metadata={'Date':None} if ext=='svg' else None)



if __name__ == "__main__":
    from thermal_figure_inputs import run
    run('preheat_improvements', build)
