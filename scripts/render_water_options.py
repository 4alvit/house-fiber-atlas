"""Water-loop alternatives: diagram the different storage and draw-only functions."""

def build(inputs, write_figure):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    D = inputs['model']
    compact = next(c for c in D['buffer_cases'] if c['buffer_l']==100)
    ink, muted, heat, cold = '#203d43', '#61777b', '#b7663b', '#3673a6'
    potable, bg = '#118278', '#f6f7f2'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none'})
    fig, ax = plt.subplots(figsize=(17,11),facecolor=bg)
    ax.set(xlim=(0,22),ylim=(0,14));ax.axis('off')

    def box(x,y,w,h,label,edge=muted,fill='white',size=11):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=.12',
                     edgecolor=edge,facecolor=fill,linewidth=1.4))
        ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=size,color=ink,linespacing=1.45)

    def arrow(x1,y1,x2,y2,color):
        ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops={'arrowstyle':'-|>','lw':2.2,
                    'color':color,'shrinkA':0,'shrinkB':0,'mutation_scale':15})

    ax.text(.45,13.5,'29 · Historical storage / heat-exchanger alternatives',fontsize=22,weight='bold',color=ink)
    ax.text(.45,12.92,'Outside the selected scope. Current design: direct potable attic preheat; see Figure 30.',fontsize=12,color=muted)
    ax.plot([11,11],[3.15,12.45],color='#c3cfcb',lw=1)
    ax.text(.5,12.1,'A · STORE DAYTIME HEAT FOR A LATER DRAW',fontsize=13,weight='bold',color=potable)
    ax.text(11.5,12.1,'B · NO DEDICATED BUFFER: DRAW ONLY',fontsize=13,weight='bold',color=potable)

    for x in [.65,11.65]:
        box(x,10.25,9.6,1.15,'ATTIC · two 50 m PEX circuits\nNonpotable water · approximately 2 L/min total',edge=heat,size=11)
        ax.plot([x,x+9.6],[9.65,9.65],ls='--',color=muted,lw=1)
        ax.text(x,9.38,'Garage below / attic above · separation penetrations to verify',fontsize=8.6,color=muted)

    # A: arrows represent the same-fluid collector circuit.
    box(.65,6.5,9.6,1.8,'DOWNSTAIRS NONPOTABLE BUFFER\n100 L compact working case; actual tank/coil not selected\nImmersed listed double-wall potable coil',edge=cold,size=11)
    arrow(3,8.3,3,10.25,cold);arrow(7.9,10.25,7.9,8.3,heat)
    ax.text(3.18,8.76,'Pump → attic',fontsize=9,color=cold)
    ax.text(8.08,8.76,'Warm return',fontsize=9,color=heat)
    ax.text(.7,6.02,'POTABLE PATH ON A DRAW · the coil below is inside the buffer above',fontsize=8.4,color=potable)
    box(.65,4.7,2.1,.95,'Cold mains',edge=potable,size=10)
    box(3.35,4.7,3.4,.95,'Same immersed\npotable coil',edge=potable,size=10)
    box(7.35,4.7,2.9,.95,'Original Rheem\ncold inlet*',edge=potable,size=10)
    arrow(2.75,5.18,3.35,5.18,potable);arrow(6.75,5.18,7.35,5.18,potable)
    ax.text(.7,4.18,'Collector circulation can charge the separate buffer without a domestic draw.',fontsize=9.1,color=muted)
    ax.text(.7,3.62,f"One evening-draw example: {compact['useful_potable_heat_kwh']:.3f} kWh useful; "
            f"{compact['net_electric_saving_kwh_at_cop3']:.3f} kWh net electric at COP 3.",fontsize=9.3,color=ink)

    # B: closed primary circuit exchanges with flowing potable water; no storage claim.
    box(14.35,6.5,4.15,1.8,'COMPACT DOUBLE-WALL HX\nNo buffer vessel\nActual product not selected',edge=cold,size=10)
    arrow(15.1,8.3,15.1,10.25,cold);arrow(17.6,10.25,17.6,8.3,heat)
    ax.text(12.15,8.76,'Pump → attic',fontsize=9,color=cold)
    ax.text(18,8.76,'Warm return',fontsize=9,color=heat)
    box(11.65,6.8,2,.95,'Cold mains',edge=potable,size=10)
    box(19.25,6.8,2,.95,'Rheem inlet*',edge=potable,size=9.5)
    arrow(13.65,7.28,14.35,7.28,potable);arrow(18.5,7.28,19.25,7.28,potable)
    ax.text(11.7,5.72,'Pump permission: real domestic flow + useful temperature difference.',fontsize=9.1,color=muted)
    ax.text(11.7,5.14,'No draw → no sustained transfer into the existing Rheem through one inlet.',fontsize=9.1,color=muted)
    ax.text(11.7,4.55,'Steady example: ~821 W; cold water 20→21.5°C at 8 L/min.',fontsize=10,color=ink)
    ax.text(11.7,3.98,'~0.256 kWh during a 150 L draw while the attic remains at 45°C.',fontsize=9.5,color=ink)
    ax.text(11.7,3.45,'Daytime steady flow; not equivalent to the stored evening-draw example.',fontsize=9,color=muted)

    box(.6,.6,20.7,2.13,'* BOTH POTABLE CONNECTIONS ARE CONDITIONAL\n'
        'HydroBoost uses the same inlet as its cold mixing supply. Confirm an acceptable preheat arrangement and limits first.\n'
        'Keep factory connections intact. No drain/T&P return. An existing tank hotter than the attic cannot collect heat from it.\n'
        'Provide the final design’s expansion, relief, purge, service bypass, flow proof, temperature limits and leak stop.',edge=heat,fill='#fbf6ec',size=11)
    fig.text(.048,.025,'Source: hydronic-constructability.json · fixed 45°C / 100 m / h=6 reference. Schematic only; valves and protective devices are summarized, not fully piped.',fontsize=8.4,color=muted)
    fig.subplots_adjust(left=.025,right=.985,top=.985,bottom=.055)
    for ext in ['png','svg']:
        write_figure(fig, f'thermal-figures/29-water-loop-options.{ext}',dpi=150,facecolor=bg)
    plt.close(fig)


if __name__ == "__main__":
    from thermal_figure_inputs import run
    run('water_options', build)
