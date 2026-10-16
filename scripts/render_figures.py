"""Render publication-ready offline SVG/PNG drawings from the same route data.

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
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    R = root
    a=json.loads((R/'source/architecture.json').read_text());d=json.loads((R/'data/design.json').read_text());r=json.loads((R/'data/results.json').read_text())
    g=json.loads((R/'source/garage-context.json').read_text())
    power_design=json.loads((R/'data/power-design.json').read_text())
    line_count=len(d['endpoints'])
    port_deficit=max(0,line_count-power_design['switch']['rj45_ports'])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white','svg.fonttype':'none'})
    ACC='#007c83';BLUE='#416caa';INK='#1e3540';MUT='#637980';ORANGE='#b56527';GRAY='#dae3e5'
    col={'ap':ACC,'camera':ORANGE,'tv':BLUE,'socket':BLUE,'iot':INK,'reserve':MUT}
    caption=context['label_001']

    def save(fig,name):
     if name[:2] in ['01','02','03','04','07','08','10','13']:
      fig.text(context['plot_034'],-context['plot_113'],context['label_133'],ha='center',fontsize=10,weight='bold',color=ORANGE)
     fig.savefig(R/'figures'/f'{name}.svg',bbox_inches='tight')
     svg=R/'figures'/f'{name}.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
     fig.savefig(R/'figures'/f'{name}.png',dpi=170,bbox_inches='tight');plt.close(fig)
    def base(ax,labels=True):
     for room in a['rooms']:
      ax.add_patch(Polygon(room['polygon'],closed=True,facecolor='#f2f5f5' if room['id'] not in [context['selector_030'],context['selector_031']] else '#e7eff0',edgecolor='#83969b',lw=.8))
      if labels:
       x,z=room['label'];ax.text(x,z,room['id']+'\n'+room['name'],ha='center',va='center',fontsize=8,color=MUT)
     for o in a['openings']:
      x0,z0,x1,z1=o['rect_m']
      ax.plot([(x0+x1)/2]*2,[z0,z1],lw=2.5,c='#65aabe') if z1-z0>x1-x0 else ax.plot([x0,x1],[(z0+z1)/2]*2,lw=2.5,c='#65aabe')
     ax.set_aspect('equal');ax.set_xlim(-context['plot_034'],context['plot_066']);ax.set_ylim(context['plot_055'],-context['plot_072']);ax.set_xlabel(context['label_080']);ax.set_ylabel(context['label_081']);ax.set_xticks(range(0,9,2));ax.set_yticks(range(0,22,2));ax.grid(alpha=.14)
    def endpoints(ax):
     for e in d['endpoints']:
      if e['id'].startswith('G'):continue
      ax.scatter(e['x'],e['z'],s=35 if e['kind']=='ap' else 23,marker='s' if e['kind']=='ap' else 'o',c=col[e['kind']],zorder=5)
      dx=.13 if e['x']<4 else -.13
      dz=.16
      if e['id']==context['selector_014']:dx=-.18;dz=-.30
      if e['id']==context['selector_015']:dx=.20;dz=0
      if e['id']==context['selector_016']:dx=-.25;dz=.38
      ax.annotate(e['id'],(e['x'],e['z']),(e['x']+dx,e['z']+dz),fontsize=7.5,color=col[e['kind']],ha='left' if dx>0 else 'right',weight='bold')
    def route(ax,s,labels=True):
     for row in r['cables']:
      if row['candidate']!=s['id']:continue
      path=row['path_xz']; ax.plot([x[0] for x in path],[x[1] for x in path],color=col[row['kind']],lw=1.05,alpha=.7)
      e=next(e for e in d['endpoints'] if e['id']==row['endpoint'])
      if row.get('riser_id') or row.get('roof_entry_id'):
       ax.scatter(path[-1][0],path[-1][1],marker='v',s=30,c=col[row['kind']],zorder=6)
       continue
      if row['external_tail_m']>0:ax.plot([e['anchor'][0],e['x']],[e['anchor'][1],e['z']],c=col[e['kind']],ls=':')
     ax.scatter(s['x'],s['z'],marker='D',s=85,c=INK,zorder=7)
     ax.annotate(s['id'],(s['x'],s['z']),(s['x']-.15,s['z']-.5),fontsize=10,weight='bold',color=INK)
     if labels:endpoints(ax)
    # Three side-by-side, consistent scale.
    fig,axs=plt.subplots(1,3,figsize=(14,12),layout='constrained')
    for ax,s in zip(axs,r['summary']):
     base(ax);route(ax,s);ax.set_title(s['id']+' · '+[context['label_151'],context['label_152'],context['label_153']][int(s['id'][1])-1]+'\n'+f"{s['copper_cut_m']}{context['label_141']}{s['fiber']['design_m']:.1f} m",fontsize=12,weight='bold',color=INK)
    fig.suptitle(f"{context['label_082']}{line_count}{context['label_083']}",fontsize=18,color=INK)
    fig.supxlabel(context['label_084']+caption,fontsize=9)
    save(fig,'01-three-options')
    # Detailed selected plan with schedule panel.
    fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.15]);ax=fig.add_subplot(gs[0]);base(ax);route(ax,r['summary'][0]);ax.set_title(context['label_002'],weight='bold')
    bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(context['plot_001'],context['plot_002'],f"{line_count}{context['label_085']}{r['summary'][0]['copper_cut_m']}{context['label_086']}",fontsize=19,weight='bold',va='top',color=INK)
    bx.text(context['plot_001'],context['plot_003'],context['label_003'],fontsize=10,va='top',color=MUT)
    y=.875
    for e in d['endpoints']:
     row=next(x for x in r['cables'] if x['candidate']==context['selector_001'] and x['endpoint']==e['id'])
     bx.text(context['plot_001'],y,e['id'],weight='bold',color=col[e['kind']]);bx.text(context['plot_067'],y,{context['selector_025']:context['label_147'],context['selector_017']:context['label_148'],context['selector_018']:context['label_149'],context['selector_027']:context['label_150']}.get(e['id'],e['name']),fontsize=10);bx.text(context['plot_068'],y,f"{row['cut_m']} m",ha='right',weight='bold');y-=.63/line_count
    bx.text(context['plot_001'],context['plot_004'],'Decision',fontsize=14,weight='bold',color=INK)
    bx.text(context['plot_001'],context['plot_005'],f"{context['label_087']}{r['summary'][0]['copper_cut_m'] - r['summary'][2]['copper_cut_m']}{context['label_088']}{r['summary'][0]['longest_cut_m']} m.",fontsize=11,va='top',linespacing=1.65)
    fig.supxlabel(caption,fontsize=9);save(fig,'02-preferred-routes')
    # Cost comparisons + optimization heatmap.
    fig=plt.figure(figsize=(14,10),layout='constrained');gs=fig.add_gridspec(2,2,width_ratios=[1.15,1]);ax=fig.add_subplot(gs[:,0]);base(ax,False)
    q=r['grid'];sc=ax.scatter([v[0] for v in q],[v[1] for v in q],c=[v[2] for v in q],cmap='cividis_r',marker='s',s=13,edgecolors='none')
    for s in r['summary']:
     ax.scatter(s['x'],s['z'],s=80,c='white',edgecolor=INK,zorder=5);ax.text(s['x']+.15,s['z']-.2,s['id'],weight='bold',color=INK)
    b=r['grid_min'];ax.scatter(b['x'],b['z'],marker='*',s=150,c=ORANGE,zorder=6);ax.text(b['x']+.15,b['z']+.5,'min',weight='bold')
    ax.set_title(f"{context['label_089']}{line_count}{context['label_083']}",weight='bold');fig.colorbar(sc,ax=ax,shrink=.6,label=context['label_090'])
    ax=fig.add_subplot(gs[0,1]);names=[s['id'] for s in r['summary']];yy=range(3)
    ax.barh(yy,[s['copper_cut_m'] for s in r['summary']],height=.55,color=[ACC,GRAY,GRAY]);ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xlim(context['plot_001'],max(s['copper_cut_m'] for s in r['summary'])+context['plot_069']);ax.set_xlabel(context['label_004']);ax.set_title(f"All {line_count}{context['label_091']}",loc='left',weight='bold')
    for i,s in enumerate(r['summary']):ax.text(s['copper_cut_m']+2,i,str(s['copper_cut_m'])+' m',va='center')
    ax=fig.add_subplot(gs[1,1]);ax.axis('off');ax.text(context['plot_001'],context['plot_002'],context['label_005'],fontsize=17,weight='bold',va='top',color=INK)
    ax.text(context['plot_001'],context['plot_006'],f"{context['label_092']}{r['summary'][2]['copper_cut_m']}{context['label_093']}{r['summary'][0]['copper_cut_m'] - r['summary'][2]['copper_cut_m']}{context['label_094']}{b['x']:.1f}; Z≈{b['z']:.1f}{context['label_095']}",fontsize=12,va='top',linespacing=1.5,color=INK)
    fig.supxlabel(caption,fontsize=9);save(fig,'03-optimization')
    # Outdoor diagram and vertical route.
    fig,axs=plt.subplots(1,2,figsize=(14,10),layout='constrained');ax=axs[0];base(ax,False);ax.set_ylim(context['plot_007'],-context['plot_036'])
    for zone in a['yard']['zones']:
     x0,z0,x1,z1=zone['bounds_m'];ax.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,facecolor='#e8e0ce' if zone['id']=='shed' else '#e3e8e9',edgecolor=MUT,lw=1,ls='--'));ax.text((x0+x1)/2,(z0+z1)/2,{'shed':'SHED','solar':context['label_142'],'play':context['label_143']}[zone['id']],ha='center',va='center',fontsize=9,rotation=90 if zone['id']=='play' else 0)
    s=r['summary'][0];f=s['fiber'];ax.plot([x[0] for x in f['path_xz']],[x[1] for x in f['path_xz']],lw=2,c=ACC,label=context['label_096'])
    ax.plot([x[0] for x in f['duct_xz']],[x[1] for x in f['duct_xz']],lw=2,ls='--',c=ORANGE,label=context['label_097']);ax.scatter(s['x'],s['z'],c=INK,s=70,marker='D');ax.text(s['x']+.2,s['z'],context['selector_001']);ax.scatter(context['plot_008'],-context['plot_070'],c=INK,s=70,marker='D');ax.legend(loc='lower right',fontsize=9);ax.set_title(context['label_006'],weight='bold')
    ax=axs[1];path=f['route_xyz'];xx=[0]
    for u,v in zip(path,path[1:]):xx.append(xx[-1]+math.hypot(u[0]-v[0],u[2]-v[2]))
    ax.plot(xx,[v[1] for v in path],'-o',lw=2,c=ACC,markersize=4)
    for y,label in [(context['plot_001'],context['label_098']),(context['level_001'],context['label_099']),(-context['level_004'],context['label_100'])]:ax.axhline(y,c=MUT,lw=.7,ls=':');ax.text(context['plot_051'],y+.12,label,fontsize=9,color=MUT)
    ax.set_xlabel(context['label_007']);ax.set_ylabel(context['label_008']);ax.set_ylim(-context['plot_056'],context['plot_009']);ax.set_title(context['label_009'],weight='bold');ax.grid(alpha=.15)
    ax.text(context['plot_010'],context['plot_011'],f"{context['label_101']}{f['geometric_m']:.1f}{context['label_102']}{f['design_m']:.1f}{context['label_103']}",transform=ax.transAxes,va='top',fontsize=11,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
    fig.supxlabel(context['label_104']+caption,fontsize=9);save(fig,'04-fiber-site-section')
    # RF channels.
    fig=plt.figure(figsize=(13,11),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.1]);ax=fig.add_subplot(gs[0]);base(ax)
    rf=[(context['selector_009'],'1','36'),(context['selector_010'],'off','149'),(context['selector_011'],'6','44'),(context['selector_012'],'off','157'),(context['selector_013'],'11','161')]
    for id,two,five in rf:
     e=next(e for e in d['endpoints'] if e['id']==id);ax.scatter(e['x'],e['z'],s=90,c=ACC,marker='s');ax.annotate(id+'\n2.4: '+two+'\n5: '+five,(e['x'],e['z']),(e['x']+.35,e['z']-.4),fontsize=8,weight='bold',color=INK)
    bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(context['plot_001'],context['plot_002'],context['label_010'],fontsize=18,weight='bold',va='top',color=INK)
    bx.text(context['plot_001'],context['plot_012'],context['label_011'],fontsize=12,va='top',linespacing=1.55,color=INK)
    fig.supxlabel(context['label_012'],fontsize=9);save(fig,'05-radio-plan')
    # Cabinet detail, schematic dimensions not equipment fit.
    fig,axs=plt.subplots(1,2,figsize=(14,8),layout='constrained');ax=axs[0]
    for room in a['rooms']:
     ax.add_patch(Polygon(room['polygon'],closed=True,facecolor='#f2f5f5',edgecolor=MUT,lw=1))
    ax.add_patch(Rectangle((context['plot_093'],context['plot_094']),context['plot_071'],context['plot_072'],facecolor='#dee6e3',edgecolor=ACC,lw=1.5));ax.text(context['plot_013'],context['plot_014'],context['label_013'],ha='center',va='center',fontsize=10)
    ax.plot([context['plot_034'],context['plot_073']],[context['plot_015'],context['plot_015']],lw=7,c=ACC);ax.scatter(context['plot_013'],context['plot_015'],c=INK,marker='D',s=70);ax.text(context['plot_013'],context['plot_016'],context['label_014'],ha='center',weight='bold',color=ACC)
    ax.text(context['plot_017'],context['plot_018'],context['label_015'],ha='center');ax.text(context['plot_017'],context['plot_019'],context['label_016'],ha='center');ax.text(context['plot_020'],context['plot_021'],context['label_017'],ha='center',color=ORANGE)
    ax.annotate(context['label_018'],xy=(context['plot_095'],context['plot_096']),xytext=(context['plot_090'],context['plot_097']),arrowprops={'arrowstyle':'->','color':ORANGE},color=ORANGE,fontsize=9)
    ax.set_xlim(-context['plot_074'],context['plot_022']);ax.set_ylim(context['plot_023'],context['plot_024']);ax.set_aspect('equal');ax.set_xlabel('X, m');ax.set_ylabel('Z, m');ax.set_title(context['label_019'],weight='bold');ax.grid(alpha=.12)
    ax=axs[1];ax.set_xlim(context['plot_001'],context['plot_025']);ax.set_ylim(context['plot_001'],context['plot_025']);ax.axis('off');ax.set_title(context['label_020'],weight='bold')
    ax.add_patch(Rectangle((context['plot_002'],context['plot_002']),context['plot_075'],context['plot_036'],facecolor=GRAY,edgecolor=MUT));ax.text(context['plot_026'],context['plot_027'],'Wall',ha='center');ax.add_patch(Rectangle((context['plot_078'],context['plot_098']),context['plot_038'],context['plot_076'],facecolor='#f2f5f5',edgecolor=INK,lw=1.7));ax.add_patch(Rectangle((context['plot_020'],context['plot_099']),context['plot_077'],context['plot_078'],facecolor=INK));ax.text(context['plot_028'],context['plot_029'],'Switch',ha='center',va='center',color='white');ax.text(context['plot_028'],context['plot_030'],context['label_021'],ha='center',fontsize=10)
    for y,to_right in [(2.4,False),(7.4,True)]:ax.annotate('',xy=(8.5,y) if to_right else (3,y),xytext=(3,y) if to_right else (8.5,y),arrowprops={'arrowstyle':'->','lw':2,'color':ACC})
    ax.text(context['plot_031'],context['plot_032'],context['label_022'],fontsize=10);ax.text(context['plot_031'],context['plot_024'],context['label_023'],fontsize=10);ax.text(context['plot_031'],context['plot_033'],context['label_024'],fontsize=10)
    ax.text(context['plot_034'],context['plot_035'],context['label_025'],fontsize=10,color=INK)
    fig.supxlabel(context['label_105']+caption,fontsize=9);save(fig,'06-cabinet-detail')
    # Genuine XYZ traces with upper floor walls clipped for visibility.
    fig=plt.figure(figsize=(14,10));ax=fig.add_subplot(111,projection='3d')
    for room in a['rooms']:
     poly3=[(x,z,0) for x,z in room['polygon']];ax.add_collection3d(Poly3DCollection([poly3],facecolor='#edf2f3',edgecolor='#aebdc1',alpha=.7,lw=.5))
    for row in r['cables']:
     if row['candidate']==context['selector_001']:
      pth=row['route_xyz'];ax.plot([v[0] for v in pth],[v[2] for v in pth],[v[1] for v in pth],c=col[row['kind']],lw=1.4)
    ax.add_collection3d(Poly3DCollection([[(x,z,g['elevations']['garage_floor_y_upper_m']) for x,z in g['garage_polygon_xz_m']]],facecolor='#edf2f3',edgecolor=MUT,alpha=.5,lw=.7))
    s=r['summary'][0];ax.scatter(s['x'],s['z'],s['y'],marker='D',s=80,c=INK);ax.text(s['x'],s['z'],s['y']+.2,context['selector_001'])
    for e in d['endpoints']:
     if e['id'] in [context['selector_017'],context['selector_018']]:continue
     ax.scatter(e['x'],e['z'],e['y'],c=col[e['kind']],s=15);ax.text(e['x'],e['z'],e['y']+.1,context['selector_019'] if e['id']==context['selector_025'] else e['id'],fontsize=7)
    ax.set_xlabel('X, m');ax.set_ylabel('Z, m');ax.set_zlabel(context['label_026']);ax.set_xlim(context['plot_001'],context['plot_036']);ax.set_ylim(context['plot_037'],context['plot_001']);ax.set_zlim(-context['plot_079'],context['plot_038']);ax.set_box_aspect((context['plot_036'],context['plot_037'],context['plot_080']));ax.view_init(elev=42,azim=-63);ax.set_title(context['label_027'],fontsize=15,pad=15)
    fig.text(context['plot_034'],context['plot_039'],context['label_106']+caption,ha='center',fontsize=9);save(fig,'07-routes-3d')
    # DXF 3D polylines + room footprints, no external CAD dependency.
    out=['0','SECTION','2','ENTITIES']
    def line3(layer,pts):
     out.extend(['0','POLYLINE','8',layer,'66','1','70','8'])
     for x,y,z in pts:out.extend(['0','VERTEX','8',layer,'10',str(x),'20',str(z),'30',str(y),'70','32'])
     out.extend(['0','SEQEND','8',layer])
    for room in a['rooms']:line3('FLOOR_'+room['id'],[[x,0,z] for x,z in room['polygon']+[room['polygon'][0]]])
    line3('FLOOR_GARAGE',[[x,g['elevations']['garage_floor_y_upper_m'],z] for x,z in g['garage_polygon_xz_m']+[g['garage_polygon_xz_m'][0]]])
    for row in r['cables']:line3(row['candidate']+'_'+row['endpoint'],row['route_xyz'])
    for s in r['summary']:line3(s['id']+'_FIBER',s['fiber']['route_xyz'])
    power=json.loads((R/'data/power-results.json').read_text())
    for b in power['baselines']:line3(b['candidate']+'_DC_POWER',b['route_xyz'])
    out+=['0','ENDSEC','0','EOF'];(R/'exports/routes-3d.dxf').write_text('\n'.join(out)+'\n')
    print(context['label_028'])
    # Two independent services over the user's two fibers.
    fig,ax=plt.subplots(figsize=(17,10),layout='constrained');ax.set_xlim(context['plot_001'],context['plot_040']);ax.set_ylim(context['plot_001'],context['plot_025']);ax.axis('off')
    def block(x,y,w,h,title,body):
     ax.add_patch(Rectangle((x,y),w,h,facecolor='#f2f5f5',edgecolor=INK,lw=1.2));ax.text(x+.18,y+h-.22,title,fontsize=12,weight='bold',va='top',color=INK);ax.text(x+.18,y+h-.65,body,fontsize=10,va='top',linespacing=1.6,color=INK)
    ax.text(context['plot_041'],context['plot_042'],'HOUSE',fontsize=16,weight='bold',color=INK);ax.text(context['plot_043'],context['plot_042'],context['label_029'],fontsize=16,weight='bold',color=INK)
    block(.25,7.35,4.25,1.7,context['label_030'],context['label_031'])
    block(9.95,7.35,6.8,1.7,context['label_032'],context['label_033'])
    ax.plot([context['plot_047'],context['plot_043']],[context['plot_066'],context['plot_066']],lw=3,c=ORANGE)
    ax.text(context['plot_044'],context['plot_045'],context['label_034'],ha='center',weight='bold',color=ORANGE)
    ax.text(context['plot_044'],context['plot_046'],context['label_035'],ha='center',fontsize=10,linespacing=1.5)
    block(12.05,5.15,4.7,1.55,context['label_036'],context['label_037'])
    ax.annotate('',xy=(context['plot_100'],context['plot_101']),xytext=(context['plot_100'],context['plot_102']),arrowprops={'arrowstyle':'->','color':MUT,'lw':1.7})
    block(.25,3.1,4.25,2.55,context['label_038'],f"{context['label_107']}{line_count}{context['label_108']}{port_deficit}{context['label_109']}")
    block(9.95,2.8,3.55,1.95,context['label_039'],context['label_040'])
    ax.plot([context['plot_047'],context['plot_043']],[context['plot_056'],context['plot_056']],lw=3,c=ACC)
    ax.text(context['plot_044'],context['plot_047'],context['label_041'],ha='center',weight='bold',color=ACC)
    ax.text(context['plot_044'],context['plot_048'],context['label_042'],ha='center',fontsize=10,linespacing=1.5)
    ax.plot([context['plot_081'],context['plot_082'],context['plot_082']],[context['plot_083'],context['plot_083'],context['plot_084']],c=MUT,lw=1.7);ax.text(context['plot_049'],context['plot_050'],context['label_043'],fontsize=10,color=MUT)
    block(14.0,3.2,2.75,1.05,'Synology',context['label_044'])
    block(14.0,1.55,2.75,1.05,context['label_045'],context['label_046'])
    ax.plot([context['plot_085'],context['plot_086']],[context['plot_087'],context['plot_087']],c=ACC,lw=1.7);ax.plot([context['plot_088'],context['plot_088'],context['plot_089']],[context['plot_032'],context['plot_090'],context['plot_090']],c=ACC,lw=1.7)
    ax.text(context['plot_051'],context['plot_052'],f"{context['label_110']}{r['summary'][0]['copper_cut_m']}{context['label_111']}{line_count}{context['label_112']}",fontsize=11,va='top',linespacing=1.6)
    ax.text(context['plot_053'],context['plot_052'],context['label_047'],fontsize=11,va='top',linespacing=1.6)
    ax.text(context['plot_051'],context['plot_054'],context['label_048'],fontsize=11,linespacing=1.6,color=INK)
    ax.set_title(context['label_049'],fontsize=19,pad=18,weight='bold')
    fig.supxlabel(context['label_050'],fontsize=9);save(fig,'08-network-topology')

    # Potential RF paths to the documented receivers, explicitly not coverage.
    fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.25]);ax=fig.add_subplot(gs[0]);base(ax,False);ax.set_ylim(context['plot_055'],-context['plot_091']);ax.set_yticks(range(-6,22,2))
    zone=next(z for z in a['yard']['zones'] if z['id']=='shed');x0,z0,x1,z1=zone['bounds_m'];ax.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,facecolor=GRAY,edgecolor=MUT));ax.text((x0+x1)/2,(z0+z1)/2,'SHED',ha='center',va='center')
    ap=d['shed']['ap'];ay=ap['height_above_yard_m']-d['parameters']['yard_below_upper_floor_m']
    ax.scatter(ap['x'],ap['z'],marker='s',c=ACC,s=90,zorder=6);ax.text(ap['x']+.25,ap['z']+.45,context['selector_002'],weight='bold',color=ACC)
    distances=[]
    for n in d['sensing']['receivers']:
     distance=math.dist([ap['x'],ay,ap['z']],[n['x'],n['y'],n['z']]);distances.append(f"{n['id']}: {distance:.1f} m")
     ax.plot([ap['x'],n['x']],[ap['z'],n['z']],ls='--',lw=1.2,c=ACC,alpha=.8);ax.scatter(n['x'],n['z'],c=INK,s=50,zorder=5);ax.text(n['x']-.2,n['z']+.5,n['id'],weight='bold',ha='right')
    for room in a['rooms']:
     if room['id'] in [context['selector_020'],context['selector_021'],context['selector_022'],'K','L']:ax.text(*room['label'],room['id'],color=MUT,fontsize=10)
    ax.set_title(context['label_051'],fontsize=14,weight='bold')
    bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(context['plot_001'],context['plot_002'],context['label_052'],fontsize=17,weight='bold',va='top',color=INK)
    sections=[
     (.94,context['label_113'],context['label_144']+ ' · '.join(distances)+'.'),
     (.77,context['label_114'],context['label_115']),
     (.59,context['label_116'],context['label_117']),
     (.41,context['label_118'],context['label_119']),
     (.23,context['label_120'],context['label_121'])]
    for y,title,body in sections:
     bx.text(context['plot_001'],y,title,fontsize=12,weight='bold',va='top',color=ACC);bx.text(context['plot_001'],y-.035,body,fontsize=10.5,va='top',linespacing=1.7,color=INK)
    fig.supxlabel(context['label_053'],fontsize=9);save(fig,'09-shed-sensing')

    # Four separate garage cables share one provisional exterior/roof corridor.
    fig=plt.figure(figsize=(16,13),layout='constrained');gs=fig.add_gridspec(3,2,width_ratios=[1,1.25],height_ratios=[1.3,1,1.0]);ax=fig.add_subplot(gs[:2,0])
    ax.add_patch(Polygon(g['garage_polygon_xz_m'],closed=True,facecolor='#f2f5f5',edgecolor=INK,lw=1.4))
    lane=g['garage_perimeter_ceiling_lane_xz_m'];lane=lane+[lane[0]]
    ax.plot([v[0] for v in lane],[v[1] for v in lane],ls=':',lw=1,c=MUT)
    gr=[v for v in r['cables'] if v['candidate']==context['selector_001'] and v['endpoint'].startswith('G')]
    for row in gr:
     if row['endpoint'] in [context['selector_017'],context['selector_018']]:continue
     level=g['elevations']['garage_ceiling_service_y_upper_m']
     lower=[v for v in row['route_xyz'] if abs(v[1]-level)<1e-6]
     ax.plot([v[0] for v in lower],[v[2] for v in lower],c=col[row['kind']],lw=2.5,label=context['label_145'] if row['endpoint']==context['selector_025'] else context['label_146'])
     e=next(v for v in d['endpoints'] if v['id']==row['endpoint']);ax.scatter(e['x'],e['z'],c=col[row['kind']],s=75,zorder=5)
    ext=gr[0]['outdoor_route_xyz'];exit_xyz=ext[-1]
    ax.scatter(exit_xyz[0],exit_xyz[2],marker='^',s=90,c=ACC,zorder=5)
    ax.annotate(context['label_054'],xy=(exit_xyz[0],exit_xyz[2]),xytext=(context['plot_077'],context['plot_103']),arrowprops={'arrowstyle':'->','color':ACC},color=ACC,fontsize=11)
    ax.annotate(context['label_055'],xy=(context['plot_104'],context['plot_105']),xytext=(context['plot_106'],context['plot_107']),arrowprops={'arrowstyle':'->','color':INK},fontsize=11,linespacing=1.5)
    ax.annotate(context['label_056'],xy=(context['plot_108'],context['plot_109']),xytext=(context['plot_032'],context['plot_110']),arrowprops={'arrowstyle':'->','color':ORANGE},color=ORANGE,fontsize=11)
    ax.annotate('',xy=(context['plot_056'],context['plot_111']),xytext=(context['plot_108'],context['plot_109']),arrowprops={'arrowstyle':'->','color':ORANGE,'lw':1.1,'linestyle':'--'})
    ax.text(context['plot_056'],context['plot_057'],context['label_057'],ha='center',weight='bold',fontsize=11)
    ax.set_aspect('equal');ax.set_xlim(context['plot_002'],context['plot_036']);ax.set_ylim(context['plot_037'],context['plot_058']);ax.set_xlabel('X, m');ax.set_ylabel(context['label_058']);ax.grid(alpha=.12);ax.legend(loc='lower left',fontsize=9);ax.set_title(context['label_059'],weight='bold',fontsize=13)
    bx=fig.add_subplot(gs[0,1]);base(bx,False);bx.set_ylim(context['plot_037'],context['plot_036']);bx.set_xlim(-context['plot_074'],context['plot_036'])
    bx.plot([v[0] for v in ext],[v[2] for v in ext],c=ORANGE,lw=2.5,ls='--',label=context['label_122'])
    pth=gr[0]['path_xz'];bx.plot([v[0] for v in pth],[v[1] for v in pth],c=ACC,lw=2.5,label=context['label_123'])
    bx.scatter(*pth[0],c=INK,marker='D',s=60);bx.annotate(context['selector_001'],xy=pth[0],xytext=(context['plot_051'],context['plot_112']),weight='bold')
    bx.scatter(*pth[-1],c=ORANGE,marker='^',s=65);bx.annotate(context['label_060'],xy=pth[-1],xytext=(context['plot_099'],context['plot_025']),arrowprops={'arrowstyle':'->','color':ORANGE},fontsize=9,color=ORANGE)
    bx.text(context['plot_059'],context['plot_060'],context['label_061'],fontsize=9,color=MUT)
    bx.legend(loc='lower left',fontsize=8);bx.set_title(context['label_062'],weight='bold',fontsize=13)
    cx=fig.add_subplot(gs[1,1])
    for row in [gr[0],gr[-1]]:
     path=row['route_xyz'];xx=[0]
     for u,v in zip(path,path[1:]):xx.append(xx[-1]+math.hypot(u[0]-v[0],u[2]-v[2]))
     cx.plot(xx,[v[1] for v in path],'-o',markersize=3,lw=1.8,c=col[row['kind']],label=context['selector_026'] if row['endpoint']==context['selector_025'] else context['selector_027'])
    for y,label in [(context['level_002'],context['label_124']),(context['level_003'],context['label_125']),(context['plot_001'],context['label_126']),(-context['level_004'],context['label_127'])]:cx.axhline(y,c=MUT,lw=.7,ls=':');cx.text(context['plot_092'],y+.08,label,fontsize=8,color=MUT)
    cx.set_ylim(-context['plot_079'],context['plot_061']);cx.set_xlabel(context['label_063']);cx.set_ylabel('Y, m');cx.legend(loc='upper right',fontsize=8);cx.set_title(context['label_064'],weight='bold',fontsize=12)
    ax=fig.add_subplot(gs[2,0]);ax.axis('off');ax.text(context['plot_001'],context['plot_002'],context['label_065'],weight='bold',fontsize=14,va='top',color=INK)
    for i,(row,label) in enumerate(zip(gr,[context['label_134'],context['label_135'],context['label_136'],context['label_137']])):
     y=.8-i*.13;ax.text(context['plot_001'],y,f"{row['endpoint']}  {label}",fontsize=11);ax.text(context['plot_002'],y,f"{row['design_m']:.1f} → {row['cut_m']} m",ha='right',weight='bold',fontsize=11)
    ax.text(context['plot_001'],context['plot_062'],f"{context['label_128']}{sum((v['cut_m'] for v in gr))}{context['label_129']}{r['summary'][0]['copper_cut_m']}{context['label_130']}",fontsize=11,color=MUT,va='top')
    ax=fig.add_subplot(gs[2,1]);ax.axis('off');ax.text(context['plot_001'],context['plot_002'],context['label_066'],weight='bold',fontsize=14,va='top',color=ORANGE)
    ax.text(context['plot_001'],context['plot_063'],context['label_067'],fontsize=11,va='top',linespacing=1.6,color=INK)
    fig.suptitle(context['label_068'],fontsize=20,weight='bold',color=INK)
    fig.supxlabel(context['label_131']+caption,fontsize=9);save(fig,'10-garage-routes')

    # Six additional PoE camera handoffs, separate from the three existing routes.
    new_cameras=[e for e in d['endpoints'] if e['id'].startswith('C')]
    fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.2]);ax=fig.add_subplot(gs[0]);base(ax,False)
    for room in a['rooms']:
     if room['id'] not in [context['selector_023'],context['selector_024']]:ax.text(*room['label'],room['id'],ha='center',color=MUT,fontsize=9)
    for e in d['endpoints']:
     if e['kind']=='camera' and e['floor']=='upper' and not e['id'].startswith('C'):
      ax.scatter(e['x'],e['z'],c=MUT,s=25);ax.text(e['x']+.18,e['z']-.2,e['id'],fontsize=8,color=MUT)
    for e in new_cameras:
     row=next(v for v in r['cables'] if v['candidate']==context['selector_001'] and v['endpoint']==e['id']);pth=row['path_xz']
     ax.plot([v[0] for v in pth],[v[1] for v in pth],c=ORANGE,lw=1.1,alpha=.7)
     ax.scatter(e['x'],e['z'],c=ORANGE,s=65,marker='o',zorder=6)
     ax.annotate(e['id'],xy=(e['x'],e['z']),xytext=(e['x']+(.2 if e['x']<4 else -.25),e['z']+.4),ha='left' if e['x']<4 else 'right',weight='bold',color=ORANGE,fontsize=11)
    v1=r['summary'][0];ax.scatter(v1['x'],v1['z'],c=INK,marker='D',s=70);ax.annotate(context['selector_001'],xy=(v1['x'],v1['z']),xytext=(v1['x']-.15,v1['z']-.45),weight='bold',color=INK)
    ax.set_title(context['label_069'],weight='bold',fontsize=15)
    bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(context['plot_001'],context['plot_002'],context['label_070'],fontsize=21,weight='bold',color=INK,va='top')
    bx.text(context['plot_001'],context['plot_064'],context['label_071'],fontsize=11,va='top',color=MUT,linespacing=1.5)
    labels={context['selector_003']:context['label_072'],context['selector_004']:context['label_073'],context['selector_005']:context['label_074'],context['selector_006']:context['label_075'],context['selector_007']:context['label_076'],context['selector_008']:context['label_077']}
    for i,e in enumerate(new_cameras):
     y=.83-i*.102
     bx.text(context['plot_001'],y,e['id']+'  '+labels[e['id']],fontsize=11.5,weight='bold',color=ORANGE,va='top')
     cuts=[next(v['cut_m'] for v in r['cables'] if v['candidate']==c and v['endpoint']==e['id']) for c in [context['selector_001'],context['selector_028'],context['selector_029']]]
     bx.text(context['plot_001'],y-.035,f"X={e['x']:.2f}; Z={e['z']:.2f}; Y={e['y']:.2f}{context['label_138']}{cuts[0]}{context['label_139']}{cuts[1]}{context['label_140']}{cuts[2]} m",fontsize=10.5,va='top',linespacing=1.5,color=INK)
    bx.text(context['plot_001'],context['plot_004'],context['label_078'],fontsize=15,weight='bold',color=INK,va='top')
    bx.text(context['plot_001'],context['plot_065'],context['label_079'],fontsize=11,va='top',linespacing=1.6,color=MUT)
    fig.supxlabel(context['label_132']+caption,fontsize=9);save(fig,'13-camera-additions')


if __name__ == '__main__':
    run('render_figures', build)
