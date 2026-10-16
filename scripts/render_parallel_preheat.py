"""Render a tee-tree concept and the finite warm-water draw comparison."""

def build(inputs, write_figure):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    D=inputs['model']
    plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','svg.hashsalt':'parallel-preheat-33'})
    ink='#203d43'; blue='#277f9a'; warm='#ae6438'; muted='#60767b'
    fig=plt.figure(figsize=(15,11),facecolor='#f8f8f3')
    gs=fig.add_gridspec(2,2,height_ratios=[1.05,1],left=.07,right=.97,top=.86,bottom=.20,hspace=.38,wspace=.28)
    ax=fig.add_subplot(gs[0,:]);ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
    def line(xs,ys,color):ax.plot(xs,ys,color=color,lw=2.5)
    line([.01,.12],[.5,.5],blue);line([.12,.12],[.25,.75],blue)
    line([.88,.99],[.5,.5],warm);line([.88,.88],[.25,.75],warm)
    for y in [.25,.75]:
        line([.12,.27],[y,y],blue);line([.27,.27],[y-.10,y+.10],blue)
        line([.73,.88],[y,y],warm);line([.73,.73],[y-.10,y+.10],warm)
    for i,y in enumerate([.85,.65,.35,.15],1):
        line([.27,.35],[y,y],blue);line([.65,.73],[y,y],warm)
        ax.add_patch(plt.Rectangle((.35,y-.055),.30,.11,fc='#e9efea',ec=muted,lw=1))
        ax.text(.5,y,f'Branch {i} · 50 m continuous ¾-inch PEX',ha='center',va='center',fontsize=11,color=ink)
    for x,color in [(.12,blue),(.88,warm)]:ax.plot(x,.5,'o',color=color,ms=7)
    for x,color in [(.27,blue),(.73,warm)]:
        for y in [.25,.75]:ax.plot(x,y,'o',color=color,ms=7)
    ax.annotate('',xy=(.10,.5),xytext=(.02,.5),arrowprops=dict(arrowstyle='->',color=blue,lw=2))
    ax.annotate('',xy=(.98,.5),xytext=(.90,.5),arrowprops=dict(arrowstyle='->',color=warm,lw=2))
    ax.text(.015,.56,'From cold mains\n8 L/min total',fontsize=10,color=blue)
    ax.text(.99,.56,'To inlet assembly\nthen Rheem',ha='right',fontsize=9,color=warm)
    ax.text(.195,.94,'Split: 1 → 2 → 4',ha='center',color=blue,weight='bold')
    ax.text(.805,.94,'Merge: 4 → 2 → 1',ha='center',color=warm,weight='bold')
    ax.text(.5,.015,'Equal branch lengths include tails. Short, mirrored paths; identical fitting sequences. All pipe shown is nominal ¾ inch.',ha='center',fontsize=10,color=muted)
    ax=fig.add_subplot(gs[1,0]);ax.set_facecolor('#f8f8f3')
    colors=[blue,warm,'#647e53','#8c7489']
    for key,color in zip(['two50','four50','six50','eight50'],colors):
        c=next(c for c in D['transient'] if (c['design_id'],c['schedule_id'],c['attic_peak_c'])==(key,'sun',45))
        label=next(d['name'].split(' — ')[0] for d in D['designs'] if d['id']==key)
        ax.plot([p['cumulative_l'] for p in c['draw_trace']],[p['outlet_c'] for p in c['draw_trace']],color=color,lw=2,label=label)
    ax.axhline(30,color=muted,ls='--',lw=1)
    ax.set(title='More exposed pipe extends the warm portion',xlabel='Water drawn into the heater inlet path (L)',ylabel='Preheater outlet before limiting (°C)',xlim=(0,150),ylim=(18,46))
    ax.legend(frameon=False,ncol=2,fontsize=9);ax.grid(alpha=.18)
    ax=fig.add_subplot(gs[1,1]);ax.set_facecolor('#f8f8f3')
    rows=[next(s for s in D['steady'] if s['design_id']==key and s['flow_lpm']==8) for key in ['two50','four50','six50','eight50']]
    ax.bar(range(4),[s['active_water_l'] for s in rows],color=colors)
    for i,s in enumerate(rows):ax.text(i,s['active_water_l']+2,f"{s['active_water_l']:.1f} L",ha='center',fontsize=10,color=ink)
    ax.set(title='Water inventory in active attic tubing only',ylabel='Active water volume (L)',xlabel='Equal parallel branches of ¾-inch PEX',xticks=range(4),xticklabels=['2 × 50 m','4 × 50 m','6 × 50 m','8 × 50 m'],ylim=(0,105))
    ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
    fig.text(.07,.954,'33 · Add equal branches to add useful warm-water capacity',fontsize=22,weight='bold',color=ink)
    fig.text(.07,.911,'Proposed next size: 4 × 50 m. Tee tree is a topology concept, not a valve/pressure-protection installation drawing.',fontsize=11,color=muted)
    fig.text(.07,.08,'Draw scenario: 150 L at 8 L/min from 14:00; 20°C mains; attic rises from 18°C to 45°C at 14:00.\n'
             '20 m common pipe at 23°C; equal flow and prescribed heat source assumed. No actual tee losses or inlet limiter modeled.\n'
             '30°C is a comparison threshold, not a safe/approved setpoint. Added length does not by itself slow overnight cooling.',fontsize=10,color=muted,linespacing=1.45,va='top')
    for ext in ['png','svg']:
        p=f'thermal-figures/33-parallel-preheat-expansion.{ext}'
        write_figure(fig, p,dpi=160,metadata={'Date':None} if ext=='svg' else None)

    plt.close(fig)

    fig=plt.figure(figsize=(15,10),facecolor='#f8f8f3')
    ax=fig.add_axes([.04,.05,.92,.83]);ax.axis('off');ax.set(xlim=(0,1),ylim=(0,1))
    steps=[
     ('01', 'Identify and measure', 'Confirm pipe/fitting compatibility; measure source pressure,\nflow and attic temperatures; resolve the Rheem inlet assembly.', blue),
     ('02', 'Lay out four matched paths', 'Four continuous 50 m branches, including equal tails.\nKeep access, ventilation and separate supports for wet piping.', blue),
     ('03', 'Assemble the mirrored tee tree', 'Three split tees + three merge tees; same fitting sequence.\nUse the selected ring/tool procedure and inspect each joint.', warm),
     ('04', 'Test and commission', 'Flush and pressure-test by the selected system instructions.\nConfirm each branch flows; check balance and total pressure loss.', warm),
     ('05', 'Measure the whole draw', 'Log flow and matched inlet/outlet temperatures.\nInclude the first warm volume and the cooler water after it.', '#647e53'),
     ('06', 'Accept from measured results', 'Check useful heat, first-draw peak, pressure and leaks.\nExpand further only if available heat and attic space justify it.', '#647e53'),
    ]
    for i,(n,title,body,color) in enumerate(steps):
        y=.91-i*.15
        ax.add_patch(plt.Rectangle((0,y-.1),.615,.135,facecolor='#eef1eb',edgecolor='none'))
        ax.add_patch(plt.Rectangle((0,y-.1),.009,.135,facecolor=color,edgecolor='none'))
        ax.text(.025,y+.004,n,color=color,weight='bold',fontsize=15,va='top')
        ax.text(.078,y+.012,title,color=ink,weight='bold',fontsize=13,va='top')
        ax.text(.078,y-.023,body,color=muted,fontsize=10.5,va='top',linespacing=1.45)
        if i<5:ax.annotate('',xy=(.30,y-.119),xytext=(.30,y-.1),arrowprops=dict(arrowstyle='->',color=muted))
    ax.text(.67,.94,'What the extra 100 m buys',weight='bold',fontsize=16,color=ink,va='top')
    ax.text(.67,.865,'2 × 50 m  →  4 × 50 m',fontsize=19,color=warm,weight='bold')
    metrics=[('Active water inventory','22.8 → 45.6 L'),('Afternoon draw at or above 30°C','about 30 → 65 L'),('Flow time at or above 30°C','about 3.8 → 8.1 min'),('Continuous-flow outlet at 45°C source','21.65 → 23.20°C')]
    for i,(label,value) in enumerate(metrics):
        y=.77-i*.13
        ax.text(.67,y,label,color=muted,fontsize=10.5)
        ax.text(.67,y-.045,value,color=ink,fontsize=18,weight='bold')
    ax.text(.67,.195,'What does not follow',fontsize=13,weight='bold',color=warm)
    ax.text(.67,.155,'Not twice the starting temperature.\nNot slower overnight cooling.\nNot proven household electricity savings.',fontsize=11,color=ink,linespacing=1.8,va='top')
    fig.text(.04,.952,'34 · Build in stages; judge the measured result',fontsize=24,weight='bold',color=ink)
    fig.text(.04,.908,'A practical sequence for the proposed direct-potable ¾-inch expansion. No pump, fluid heat exchanger or extra tank.',fontsize=11,color=muted)
    fig.text(.04,.028,'Model example: 150 L draw at 8 L/min from 14:00, 20°C mains, 18→45°C attic, 20 m common pipe at 23°C.\n30°C is only a comparison threshold. Equal flow and a prescribed heat source are assumptions; actual inlet protection remains to be specified.',fontsize=9.5,color=muted)
    for ext in ['png','svg']:
        p=f'thermal-figures/34-parallel-preheat-process.{ext}'
        write_figure(fig, p,dpi=160,metadata={'Date':None} if ext=='svg' else None)

    plt.close(fig)


if __name__ == "__main__":
    from thermal_figure_inputs import run
    run('parallel_preheat', build)
