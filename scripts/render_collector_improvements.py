"""Illustrate passive collector hypotheses; no roof survey or fitting design."""

def build(inputs, write_figure):
    import math

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle


    layout=inputs['layout']
    model=inputs['model']
    base=next(row for row in model['steady'] if row['design_id']=='base' and row['flow_lpm']==8)
    surface=next(row for row in model['steady'] if row['design_id']=='surface' and row['flow_lpm']==8)
    point=layout['partition_riser_candidate']['attic_xyz_m']
    old_m=layout['manifold_xyz_m']
    distance=math.dist(point,old_m)
    short_pair=layout['common_pair_geometry_m']-2*distance
    tails=4*distance
    assert math.isclose(short_pair+tails-layout['common_pair_geometry_m'],2*distance)

    INK='#233d45';MUTED='#61757c';BLUE='#227a9e';ORANGE='#b9692d';METAL='#66767c'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none',
                         'svg.hashsalt':'collector-improvements-31'})
    fig=plt.figure(figsize=(18,11.3),facecolor='#fafaf6')
    grid=fig.add_gridspec(2,3,height_ratios=[1.15,.85],left=.04,right=.975,top=.82,bottom=.23,
                          wspace=.16,hspace=.08)


    def arrow(ax,start,end,color=ORANGE,lw=1.6):
        ax.annotate('',xy=end,xytext=start,arrowprops=dict(arrowstyle='-|>',color=color,lw=lw,mutation_scale=13))


    def envelope(ax):
        ax.set(xlim=(0,10),ylim=(.2,9.5));ax.axis('off')
        ax.plot([.35,5,9.65],[5.7,8.8,5.7],lw=5,c='#9a8d79',solid_capstyle='round')
        ax.text(5,9.2,'Roof temperature / shape unknown',ha='center',fontsize=10,color=MUTED)
        ax.add_patch(Rectangle((.35,1.15),9.3,1.05,facecolor='#e0e2d3',edgecolor='#b4baa8',hatch='///',lw=.7))
        ax.plot([.35,9.65],[1.1,1.1],lw=2,c=MUTED)
        ax.text(5,.5,'Ceiling insulation stays intact',ha='center',fontsize=10,color=MUTED)
        # Air path is conceptual, not an assigned vent-channel dimension.
        arrow(ax,(.8,5.55),(4.15,7.82),BLUE,1.3)
        arrow(ax,(5.8,7.82),(9.15,5.55),BLUE,1.3)
        ax.text(7.6,7.7,'Keep vent\npaths clear',ha='center',fontsize=9,color=BLUE)
        ax.add_patch(Rectangle((1.0,2.6),.65,.42,facecolor='white',edgecolor=MUTED,lw=1))
        ax.text(1.33,2.3,'AP',fontsize=9,color=MUTED,ha='center')
        ax.add_patch(Rectangle((8.2,2.7),.85,.55,facecolor='#e2ebee',edgecolor=MUTED,lw=1))
        ax.text(8.62,2.3,'Duct',fontsize=9,color=MUTED,ha='center')


    def support(ax,y):
        ax.plot([2.7,7.1],[y,y],c=MUTED,lw=1.4)
        ax.plot([2.8,2.8],[2.35,y],c=MUTED,lw=1.4)
        ax.plot([7,7],[2.35,y],c=MUTED,lw=1.4)
        ax.text(5,y-.4,'Support detail to be designed',ha='center',fontsize=8.5,color=MUTED)


    titles=['A · Supported bare PEX','B · Finned module to test first','C · Roof-facing module']
    for i,title in enumerate(titles):
        ax=fig.add_subplot(grid[0,i]);envelope(ax);ax.set_title(title,fontsize=14,weight='bold',color=INK,pad=18)
        if i==0:
            support(ax,3.2)
            for x in [3.35,4.85,6.35]:
                ax.add_patch(Circle((x,3.48),.20,facecolor='#fafaf6',edgecolor=ORANGE,lw=2.3))
                arrow(ax,(x,5.1),(x,3.9))
            ax.text(5,5.6,'Small exposed tube surface',ha='center',color=ORANGE,fontsize=10)
        elif i==1:
            support(ax,3.2)
            for x in [3.35,4.85,6.35]:
                ax.plot([x-.59,x+.59],[4.05,4.05],c=METAL,lw=5)
                ax.add_patch(Circle((x,3.9),.20,facecolor='#fafaf6',edgecolor=ORANGE,lw=2.3))
                arrow(ax,(x,5.8),(x,4.45))
            ax.text(5,6.1,'Open surfaces + positive tube contact',ha='center',color=ORANGE,fontsize=10)
            ax.text(5,4.85,'Metal finish and fin efficiency matter',ha='center',fontsize=9,color=MUTED)
        else:
            ax.plot([2.45,5.2],[5.4,7.25],c=METAL,lw=6)
            for x,y in [(2.9,5.47),(3.8,6.07),(4.7,6.68)]:
                ax.add_patch(Circle((x,y),.18,facecolor='#fafaf6',edgecolor=ORANGE,lw=2.2))
            arrow(ax,(2.9,7.08),(2.8,6.1))
            arrow(ax,(4.6,8.18),(4.5,7.22))
            ax.text(5.2,4.6,'Separate supporting frame;\nno roof penetration or deck contact',ha='center',
                    fontsize=10,color=ORANGE,linespacing=1.5)
            ax.text(5.2,3.65,'Higher placement ≠ proven higher output',ha='center',fontsize=9,color=MUTED)

    notes=[
        ('KEEP AS THE REFERENCE',
         '100 m of model ¾-inch tube: 6.98 m² exterior area.\n'
         'Keep it exposed, accessible and off the insulation.\n'
         'More length also adds water volume and routing.\n\n'
         'No measured attic temperature or mounting height\n'
         'is established by the drawing.'),
        ('BEST NEXT EXPERIMENT',
         'Compare the same tube with and without a fitted\n'
         'external spreader. Loose foil is not good contact.\n'
         'Shiny metal can reduce roof-radiation absorption.\n\n'
         'Two exposed faces are not twice the useful area.\n'
         'Check condensation, expansion and potable compatibility.'),
        ('AFTER ROOF / ACCESS SURVEY',
         'Measure roof surface and local air conditions.\n'
         'Preserve ventilation, drying and service access.\n'
         'Keep PEX shaded; do not modify trusses.\n\n'
         'A cool or reflective roof underside can limit the gain.\n'
         'No under-roof clearance is assigned here.')]
    for i,(heading,body) in enumerate(notes):
        ax=fig.add_subplot(grid[1,i]);ax.axis('off')
        ax.text(0,.97,heading,weight='bold',fontsize=12,color=INK,va='top')
        ax.text(0,.80,body,fontsize=10.5,color=MUTED,va='top',linespacing=1.65)

    fig.text(.04,.958,'31 · Improve the collecting surface before adding more pipe',fontsize=24,weight='bold',color=INK)
    fig.text(.04,.914,'DIRECT POTABLE PREHEAT · Three passive hypotheses. Cross-sections are schematic; the existing route is unchanged.',fontsize=12,color=MUTED)
    fig.text(.04,.175,'A performance target, not a plate claim',fontsize=13,weight='bold',color=ORANGE)
    fig.text(.04,.146,f"At the assumed 45°C source, 20°C inlet and 8 L/min: 100 m bare PEX gives {base['steady_heat_w']:.0f} W.\n"
             f"50 m with a hypothetical doubled external coefficient gives {surface['steady_heat_w']:.0f} W, with {surface['total_water_l']:.2f} L added water vs {base['total_water_l']:.2f} L.\n"
             'Only a matched flow/temperature trial can establish the surface gain; gross metal area cannot.',fontsize=10.7,color=INK,linespacing=1.45,va='top')
    fig.text(.59,.175,'Moving the manifold alone can add pipe',fontsize=13,weight='bold',color=ORANGE)
    fig.text(.59,.146,f"At the partition top: common pair shrinks to {short_pair:.2f} m (−{2*distance:.2f} m).\n"
             f"Keeping the old two branch shapes adds four tails: +{tails:.2f} m.\n"
             f"Net: +{2*distance:.2f} m. Redesign the headers and collector modules together.",
             fontsize=10.7,color=INK,linespacing=1.45,va='top')
    fig.text(.04,.025,'Proof required: actual heat delivered over draws, first-draw peak, pressure loss, moisture, service access and permitted Rheem inlet conditions.\n'
             'Sources and calculation basis: research/attic-collector-improvements.md. No roof attachment, valve, material listing or safe setpoint is specified.',
             fontsize=9.8,color=MUTED,linespacing=1.5)
    for extension in ['svg','png']:
        path = f'thermal-figures/31-collector-improvements.{extension}'
        write_figure(fig, path,dpi=170,facecolor=fig.get_facecolor(),
                    metadata={'Date':None} if extension=='svg' else None)
    plt.close(fig)


if __name__ == "__main__":
    from thermal_figure_inputs import run
    run('collector_improvements', build)
