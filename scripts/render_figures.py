"""Render publication-ready offline SVG/PNG drawings from the same route data."""
raise SystemExit('Historical private figure inputs are unavailable in this source. Reproduction requires the preserved private archive.')
import json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
R=Path(__file__).resolve().parents[1]
a=json.loads((R/'source/architecture.json').read_text());d=json.loads((R/'data/design.json').read_text());r=json.loads((R/'data/results.json').read_text())
g=json.loads((R/'source/garage-context.json').read_text())
power_design=json.loads((R/'data/power-design.json').read_text())
line_count=len(d['endpoints'])
port_deficit=max(0,line_count-power_design['switch']['rj45_ports'])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white','svg.fonttype':'none'})
ACC='#007c83';BLUE='#416caa';INK='#1e3540';MUT='#637980';ORANGE='#b56527';GRAY='#dae3e5'
col={'ap':ACC,'camera':ORANGE,'tv':BLUE,'socket':BLUE,'iot':INK,'reserve':MUT}
caption='Источник: закрытая модель + проектные точки • 14.10.2026 • размеры модели, не натурный обмер'

def save(fig,name):
 if name[:2] in ['01','02','03','04','07','08','10','13']:
  fig.text(.5,-.025,'СЦЕНАРИЙ СРАВНЕНИЯ: один свитч в доме. Сценарий с двумя свитчами — рисунки 14–16.',ha='center',fontsize=10,weight='bold',color=ORANGE)
 fig.savefig(R/'figures'/f'{name}.svg',bbox_inches='tight')
 svg=R/'figures'/f'{name}.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
 fig.savefig(R/'figures'/f'{name}.png',dpi=170,bbox_inches='tight');plt.close(fig)
def base(ax,labels=True):
 for room in a['rooms']:
  ax.add_patch(Polygon(room['polygon'],closed=True,facecolor='#f2f5f5' if room['id'] not in ['BA1','BA2'] else '#e7eff0',edgecolor='#83969b',lw=.8))
  if labels:
   x,z=room['label'];ax.text(x,z,room['id']+'\n'+room['name'],ha='center',va='center',fontsize=8,color=MUT)
 for o in a['openings']:
  x0,z0,x1,z1=o['rect_m']
  ax.plot([(x0+x1)/2]*2,[z0,z1],lw=2.5,c='#65aabe') if z1-z0>x1-x0 else ax.plot([x0,x1],[(z0+z1)/2]*2,lw=2.5,c='#65aabe')
 ax.set_aspect('equal');ax.set_xlim(-.5,'REQUIRES_PRIVATE_FLOOR_X_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_FLOOR_Z_EXTENT',-.7);ax.set_xlabel('X, м → вправо по чертежу');ax.set_ylabel('Z, м → к переднему фасаду');ax.set_xticks(range(0,'REQUIRES_PRIVATE_FLOOR_TICK_EXTENT',2));ax.set_yticks(range(0,'REQUIRES_PRIVATE_FLOOR_TICK_EXTENT',2));ax.grid(alpha=.14)
def endpoints(ax):
 for e in d['endpoints']:
  if e['id'].startswith('G'):continue
  ax.scatter(e['x'],e['z'],s=35 if e['kind']=='ap' else 23,marker='s' if e['kind']=='ap' else 'o',c=col[e['kind']],zorder=5)
  dx=.13 if e['x']<4 else -.13
  dz=.16
  if e['id']=='E07':dx=-.18;dz=-.30
  if e['id']=='E08':dx=.20;dz=0
  if e['id']=='E09':dx=-.25;dz=.38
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
 base(ax);route(ax,s);ax.set_title(s['id']+' · '+['Закрытое размещение','Закрытое помещение','Закрытое размещение'][int(s['id'][1])-1]+'\n'+f"{s['copper_cut_m']} м меди к нарезке; оптика ≈ {s['fiber']['design_m']:.1f} м",fontsize=12,weight='bold',color=INK)
fig.suptitle(f'Три места домашнего свитча: одинаковые {line_count} линии',fontsize=18,color=INK)
fig.supxlabel('Бирюзовый: AP; синий: TV/розетка; охра: камеры; серый: коридор. Ромб: свитч.\nЛинии — чердак; треугольники — выход к крыше для гаражных линий. Наружный маршрут: рисунок 10. '+caption,fontsize=9)
save(fig,'01-three-options')
# Detailed selected plan with schedule panel.
fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.15]);ax=fig.add_subplot(gs[0]);base(ax);route(ax,r['summary'][0]);ax.set_title('V1 · закрытые сведения о размещении отсека удалены',weight='bold')
bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(0,1,f"{line_count} линии · {r['summary'][0]['copper_cut_m']} м к нарезке",fontsize=19,weight='bold',va='top',color=INK)
bx.text(0,.95,'Включены спуски, 15% на обходы и 2 м запаса на линию.\nЭто проектная ведомость; перед резкой — обмер.',fontsize=10,va='top',color=MUT)
y=.875
for e in d['endpoints']:
 row=next(x for x in r['cables'] if x['candidate']=='V1' and x['endpoint']==e['id'])
 bx.text(0,y,e['id'],weight='bold',color=col[e['kind']]);bx.text(.09,y,{'G01':'Закрытая точка','G02':'Закрытая точка','G03':'Закрытая точка','G04':'Закрытая точка'}.get(e['id'],e['name']),fontsize=10);bx.text(.99,y,f"{row['cut_m']} м",ha='right',weight='bold');y-=.63/line_count
bx.text(0,.18,'Решение',fontsize=14,weight='bold',color=INK)
bx.text(0,.145,f"Закрытое размещение отсека удалено.\nДоступ и воздух требуют проверки.\nРазница сценариев: +{r['summary'][0]['copper_cut_m']-r['summary'][2]['copper_cut_m']} м меди к нарезке\nотносительно V3; самая длинная линия — {r['summary'][0]['longest_cut_m']} м.",fontsize=11,va='top',linespacing=1.65)
fig.supxlabel(caption,fontsize=9);save(fig,'02-preferred-routes')
# Cost comparisons + optimization heatmap.
fig=plt.figure(figsize=(14,10),layout='constrained');gs=fig.add_gridspec(2,2,width_ratios=[1.15,1]);ax=fig.add_subplot(gs[:,0]);base(ax,False)
q=r['grid'];sc=ax.scatter([v[0] for v in q],[v[1] for v in q],c=[v[2] for v in q],cmap='cividis_r',marker='s',s=13,edgecolors='none')
for s in r['summary']:
 ax.scatter(s['x'],s['z'],s=80,c='white',edgecolor=INK,zorder=5);ax.text(s['x']+.15,s['z']-.2,s['id'],weight='bold',color=INK)
b=r['grid_min'];ax.scatter(b['x'],b['z'],marker='*',s=150,c=ORANGE,zorder=6);ax.text(b['x']+.15,b['z']+.5,'min',weight='bold')
ax.set_title(f'Сумма геометрических длин {line_count} линий',weight='bold');fig.colorbar(sc,ax=ax,shrink=.6,label='Сумма, м (со спусками, без запаса)')
ax=fig.add_subplot(gs[0,1]);names=[s['id'] for s in r['summary']];yy=range(3)
ax.barh(yy,[s['copper_cut_m'] for s in r['summary']],height=.55,color=[ACC,GRAY,GRAY]);ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xlim(0,max(s['copper_cut_m'] for s in r['summary'])+28);ax.set_xlabel('Сумма нарезаемых отрезков Cat6A, м');ax.set_title(f'Все {line_count} линии с монтажным запасом',loc='left',weight='bold')
for i,s in enumerate(r['summary']):ax.text(s['copper_cut_m']+2,i,str(s['copper_cut_m'])+' м',va='center')
ax=fig.add_subplot(gs[1,1]);ax.axis('off');ax.text(0,1,'Сценарий V1',fontsize=17,weight='bold',va='top',color=INK)
ax.text(0,.88,f"Сценарий V3: {r['summary'][2]['copper_cut_m']} м нарезки.\nЗакрытое обоснование размещения удалено.\n\nРазница сценария V1:\n{r['summary'][0]['copper_cut_m']-r['summary'][2]['copper_cut_m']} м дополнительного кабеля.\nЗакрытый порядок предпочтений удалён.\n\nМинимум на сетке: X≈{b['x']:.1f}; Z≈{b['z']:.1f} м.\nЭто точка пространства, а не проверенное\nместо монтажа.\n\nСетка 0,20 м; стропила, воздуховоды\nи реальные полости стен не обследованы.",fontsize=12,va='top',linespacing=1.5,color=INK)
fig.supxlabel(caption,fontsize=9);save(fig,'03-optimization')
# Outdoor diagram and vertical route.
fig,axs=plt.subplots(1,2,figsize=(14,10),layout='constrained');ax=axs[0];base(ax,False);ax.set_ylim('REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT','REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT')
for zone in a['yard']['zones']:
 x0,z0,x1,z1=zone['bounds_m'];ax.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,facecolor='#e8e0ce' if zone['id']=='shed' else '#e3e8e9',edgecolor=MUT,lw=1,ls='--'));ax.text((x0+x1)/2,(z0+z1)/2,{'shed':'ШЕД','solar':'Солнечные панели','play':'Игровая зона'}[zone['id']],ha='center',va='center',fontsize=9,rotation=90 if zone['id']=='play' else 0)
s=r['summary'][0];f=s['fiber'];ax.plot([x[0] for x in f['path_xz']],[x[1] for x in f['path_xz']],lw=2,c=ACC,label='По чердаку')
ax.plot([x[0] for x in f['duct_xz']],[x[1] for x in f['duct_xz']],lw=2,ls='--',c=ORANGE,label='Наружная трасса — гипотеза');ax.scatter(s['x'],s['z'],c=INK,s=70,marker='D');ax.text(s['x']+.2,s['z'],'V1');ax.scatter('REQUIRES_PRIVATE_OUTDOOR_SOURCE_COORDINATE','REQUIRES_PRIVATE_OUTDOOR_SOURCE_COORDINATE',c=INK,s=70,marker='D');ax.legend(loc='lower right',fontsize=9);ax.set_title('LAN V1 → шед · вид сверху',weight='bold')
ax=axs[1];path=f['route_xyz'];xx=[0]
for u,v in zip(path,path[1:]):xx.append(xx[-1]+math.hypot(u[0]-v[0],u[2]-v[2]))
ax.plot(xx,[v[1] for v in path],'-o',lw=2,c=ACC,markersize=4)
for y,label in [(0,'Пол второго этажа'),('REQUIRES_PRIVATE_CEILING_OR_YARD_LEVEL','Закрытая отметка потолка'),('REQUIRES_PRIVATE_CEILING_OR_YARD_LEVEL','Закрытая условная отметка двора')]:ax.axhline(y,c=MUT,lw=.7,ls=':');ax.text(.3,y+.12,label,fontsize=9,color=MUT)
ax.set_xlabel('Накопленная горизонтальная длина трассы, м');ax.set_ylabel('Y, м относительно пола второго этажа');ax.set_ylim('REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT','REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT');ax.set_title('Развёртка LAN V1 → шед',weight='bold');ax.grid(alpha=.15)
ax.text(.02,.96,f"Геометрия: {f['geometric_m']:.1f} м\n+15% и петли 3 + 3 м: {f['design_m']:.1f} м\nЗакрытые сведения о покупке сборки удалены.\nОтрезок требует нового оконцевания.",transform=ax.transAxes,va='top',fontsize=11,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
fig.supxlabel('Расчёт только LAN. Длина полного пути AT&T пока неизвестна. Закрытые размеры двора и межэтажная отметка — допущения. Глубина трубы лишь для модели, не монтажное требование.\n'+caption,fontsize=9);save(fig,'04-fiber-site-section')
# RF channels.
fig=plt.figure(figsize=(13,11),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.1]);ax=fig.add_subplot(gs[0]);base(ax)
rf=[('A1','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A2','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A3','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A4','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A5','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT')]
for id,two,five in rf:
 e=next(e for e in d['endpoints'] if e['id']==id);ax.scatter(e['x'],e['z'],s=90,c=ACC,marker='s');ax.annotate(id+'\n2,4: '+two+'\n5: '+five,(e['x'],e['z']),(e['x']+.35,e['z']-.4),fontsize=8,weight='bold',color=INK)
bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(0,1,'Пять кабелей ≠ пять радио 2,4 ГГц',fontsize=18,weight='bold',va='top',color=INK)
bx.text(0,.92,'Стартовый план; ширина везде 20 МГц.\nЧастотный регион: подтвердить в Mist.\n\nЗакрытые назначения AP и каналов удалены.\nРазные 20-МГц каналы. Не ставить 80 МГц\nс теми же номерами без нового планирования.\n\nРезервная AP: радио выключены до отказа.\nSamsung: учесть в этом же плане либо\nотключить Wi-Fi, если он не нужен.\nZigbee: канал задаёт координатор;\nне менять отдельно на роутере.\n\nЛицом вниз — проверить на временном\nкреплении. Не класть корпус на вату.\nКрепить к конструкции, не к гипсокартону.\n\nНет расчётных «кругов покрытия»:\nсостав потолка и радиозатухание неизвестны.\nЗакрытое помещение проверить отдельно.',fontsize=12,va='top',linespacing=1.55,color=INK)
fig.supxlabel('Источники: Juniper AP63 / Mist RRM; полный список в research/hardware-review.md • 14.10.2026\nРадиоплан требует проверки питания: netPower 16P не гарантирует максимум пяти AP63. Сценарий A6: рисунок 09.',fontsize=9);save(fig,'05-radio-plan')
# Cabinet detail, schematic dimensions not equipment fit.
fig,axs=plt.subplots(1,2,figsize=(14,8),layout='constrained');ax=axs[0]
for room in a['rooms']:
 ax.add_patch(Polygon(room['polygon'],closed=True,facecolor='#f2f5f5',edgecolor=MUT,lw=1))
ax.add_patch(Rectangle(('REQUIRES_PRIVATE_CABINET_PLAN_RECTANGLE','REQUIRES_PRIVATE_CABINET_PLAN_RECTANGLE'),'REQUIRES_PRIVATE_CABINET_PLAN_RECTANGLE','REQUIRES_PRIVATE_CABINET_PLAN_RECTANGLE',facecolor='#dee6e3',edgecolor=ACC,lw=1.5));ax.text('REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','Закрытые габариты\nи размещение удалены',ha='center',va='center',fontsize=10)
ax.plot(['REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE'],['REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE'],lw=7,c=ACC);ax.scatter('REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE',c=INK,marker='D',s=70);ax.text('REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','V1 · закрытое размещение перегородки удалено',ha='center',weight='bold',color=ACC)
ax.text('REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','B2 · закрытое помещение удалено',ha='center');ax.text('REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','B3 · закрытое помещение',ha='center');ax.text('REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','REQUIRES_PRIVATE_CABINET_PLAN_COORDINATE','BA1\nзакрытое помещение удалено',ha='center',color=ORANGE)
ax.annotate('Эту стенку не выбирать\nбез осмотра труб',xy=('REQUIRES_PRIVATE_CABINET_ANNOTATION_COORDINATE','REQUIRES_PRIVATE_CABINET_ANNOTATION_COORDINATE'),xytext=('REQUIRES_PRIVATE_CABINET_ANNOTATION_COORDINATE','REQUIRES_PRIVATE_CABINET_ANNOTATION_COORDINATE'),arrowprops={'arrowstyle':'->','color':ORANGE},color=ORANGE,fontsize=9)
ax.set_xlim('REQUIRES_PRIVATE_CABINET_PLAN_EXTENT','REQUIRES_PRIVATE_CABINET_PLAN_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_CABINET_PLAN_EXTENT','REQUIRES_PRIVATE_CABINET_PLAN_EXTENT');ax.set_aspect('equal');ax.set_xlabel('X, м');ax.set_ylabel('Z, м');ax.set_title('Закрытое размещение · фрагмент плана',weight='bold');ax.grid(alpha=.12)
ax=axs[1];ax.set_xlim(0,10);ax.set_ylim(0,10);ax.axis('off');ax.set_title('Разрез: воздух и доступ',weight='bold')
ax.add_patch(Rectangle((1,1),1.1,8,facecolor=GRAY,edgecolor=MUT));ax.text(1.5,9.3,'Стена',ha='center');ax.add_patch(Rectangle((1.2,2),4.7,5.8,facecolor='#f2f5f5',edgecolor=INK,lw=1.7));ax.add_patch(Rectangle((2.4,4.4),2.2,1.2,facecolor=INK));ax.text(3.5,5,'Свитч',ha='center',va='center',color='white');ax.text(3.5,6.5,'Патч-панель / оптика',ha='center',fontsize=10)
for y,to_right in [(2.4,False),(7.4,True)]:ax.annotate('',xy=(8.5,y) if to_right else (3,y),xytext=(3,y) if to_right else (8.5,y),arrowprops={'arrowstyle':'->','lw':2,'color':ACC})
ax.text(6.3,2.8,'Приток из комнаты',fontsize=10);ax.text(6.3,7.8,'Выход в комнату',fontsize=10);ax.text(6.3,5.1,'Съёмная дверца\nБез одежды перед ней',fontsize=10)
ax.text(.5,.6,'netPower 16P: 303 × 212 × 78 мм без запаса на кабели.\nОбщая толщина стены — это не полезная глубина.\nЗазоры, радиусы кабелей и доступ проверяются отдельно.',fontsize=10,color=INK)
fig.supxlabel('Схема вентиляции без масштаба; строительная конструкция и зазоры оборудования не обследованы.\n'+caption,fontsize=9);save(fig,'06-cabinet-detail')
# Genuine XYZ traces with upper floor walls clipped for visibility.
fig=plt.figure(figsize=(14,10));ax=fig.add_subplot(111,projection='3d')
for room in a['rooms']:
 poly3=[(x,z,0) for x,z in room['polygon']];ax.add_collection3d(Poly3DCollection([poly3],facecolor='#edf2f3',edgecolor='#aebdc1',alpha=.7,lw=.5))
for row in r['cables']:
 if row['candidate']=='V1':
  pth=row['route_xyz'];ax.plot([v[0] for v in pth],[v[2] for v in pth],[v[1] for v in pth],c=col[row['kind']],lw=1.4)
ax.add_collection3d(Poly3DCollection([[(x,z,g['elevations']['garage_floor_y_upper_m']) for x,z in g['garage_polygon_xz_m']]],facecolor='#edf2f3',edgecolor=MUT,alpha=.5,lw=.7))
s=r['summary'][0];ax.scatter(s['x'],s['z'],s['y'],marker='D',s=80,c=INK);ax.text(s['x'],s['z'],s['y']+.2,'V1')
for e in d['endpoints']:
 if e['id'] in ['G02','G03']:continue
 ax.scatter(e['x'],e['z'],e['y'],c=col[e['kind']],s=15);ax.text(e['x'],e['z'],e['y']+.1,'G01–03' if e['id']=='G01' else e['id'],fontsize=7)
ax.set_xlabel('X, м');ax.set_ylabel('Z, м');ax.set_zlabel('Y, м (высота)');ax.set_xlim(0,'REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT',0);ax.set_zlim('REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT','REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT');ax.set_box_aspect(('REQUIRES_PRIVATE_PHYSICAL_SCENE_ASPECT_EXTENT','REQUIRES_PRIVATE_PHYSICAL_SCENE_ASPECT_EXTENT','REQUIRES_PRIVATE_PHYSICAL_SCENE_ASPECT_EXTENT'));ax.view_init(elev=42,azim=-63);ax.set_title('V1 · 3D-трассы: чердак, крыша и гараж\nЗакрытые условные отметки удалены',fontsize=15,pad=15)
fig.text(.5,.035,'Бирюзовый: AP; синий: TV/розетка; охра: камеры; серый: коридор.\n'+caption,ha='center',fontsize=9);save(fig,'07-routes-3d')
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
print('Rendered base figures and CAD traces (DXF, model metre units).')
# Two independent services over the model's two fibers.
fig,ax=plt.subplots(figsize=(17,10),layout='constrained');ax.set_xlim(0,17);ax.set_ylim(0,10);ax.axis('off')
def block(x,y,w,h,title,body):
 ax.add_patch(Rectangle((x,y),w,h,facecolor='#f2f5f5',edgecolor=INK,lw=1.2));ax.text(x+.18,y+h-.22,title,fontsize=12,weight='bold',va='top',color=INK);ax.text(x+.18,y+h-.65,body,fontsize=10,va='top',linespacing=1.6,color=INK)
ax.text(.25,9.65,'ДОМ',fontsize=16,weight='bold',color=INK);ax.text(9.95,9.65,'Закрытое размещение · питание и охлаждение требуют проверки',fontsize=16,weight='bold',color=INK)
block(.25,7.35,4.25,1.7,'Закрытый ввод AT&T','Закрытые сведения об оптическом вводе удалены.\nТочное место ввода ещё не нанесено.')
block(9.95,7.35,6.8,1.7,'AT&T gateway + штатный PON-модуль','Закрытые сведения об оптическом окончании удалены.\nМодель и допустимый оптический бюджет уточнить.')
ax.plot([4.5,9.95],[8.1,8.1],lw=3,c=ORANGE)
ax.text(7.2,8.5,'ЖИЛА A · AT&T PON',ha='center',weight='bold',color=ORANGE)
ax.text(7.2,7.45,'Пассивное удлинение\nБез Ethernet-SFP и без свитча',ha='center',fontsize=10,linespacing=1.5)
block(12.05,5.15,4.7,1.55,'h3 · OpenWrt / ER-4','WAN и LAN: порты 1 Гбит/с.\nIP Passthrough у AT&T — по модели.')
ax.annotate('',xy=(14.3,6.7),xytext=(14.3,7.35),arrowprops={'arrowstyle':'->','color':MUT,'lw':1.7})
block(.25,3.1,4.25,2.55,'V1 · netPower 16P',f'16×1GbE PoE + 2×10G SFP+\nНужно {line_count} медных подключений\nНе хватает {port_deficit} RJ45\nЗакрытые сведения о питании удалены')
block(9.95,2.8,3.55,1.95,'netPower 16P · шед','10G SFP+\nЗакрытое распределение портов удалено')
ax.plot([4.5,9.95],[4,4],lw=3,c=ACC)
ax.text(7.2,4.5,'ЖИЛА B · 10G BiDi LAN',ha='center',weight='bold',color=ACC)
ax.text(7.2,3.15,'Требуется подтверждённая 10G-пара\nЗакрытые сведения о заказе удалены',ha='center',fontsize=10,linespacing=1.5)
ax.plot([12.05,11.7,11.7],[5.75,5.75,4.75],c=MUT,lw=1.7);ax.text(10.1,5.35,'1G LAN',fontsize=10,color=MUT)
block(14.0,3.2,2.75,1.05,'Synology','10G — только с 10G NIC')
block(14.0,1.55,2.75,1.05,'A6 · закрытое размещение Mist удалено','Локальный PoE-кабель')
ax.plot([13.5,14],[3.7,3.7],c=ACC,lw=1.7);ax.plot([13.0,13.0,14.0],[2.8,2.05,2.05],c=ACC,lw=1.7)
ax.text(.3,2.45,f"Дом + гараж: {r['summary'][0]['copper_cut_m']} м к нарезке; {line_count} линии.\nЗакрытая инвентаризация локальных соединений удалена.\nИх длины зависят от компоновки оборудования.",fontsize=11,va='top',linespacing=1.6)
ax.text(5.7,2.45,'Закрытая оценка маршрута LAN удалена.\nПолная длина AT&T пока не посчитана:\nеё исходная точка отличается от свитча V1.',fontsize=11,va='top',linespacing=1.6)
ax.text(.3,.45,'Закрытые сведения о покупке удалены. APC напрямую с UPC не соединять.\nЗакрытая цепь питания удалена; модель Orion уточняется.',fontsize=11,linespacing=1.6,color=INK)
ax.set_title('Две жилы до шеда · раздельно AT&T PON и 10G Ethernet',fontsize=19,pad=18,weight='bold')
fig.supxlabel('Источники: AT&T BGW320 FAQ; Ubiquiti ER-4 QSG; подробности в research/bidi-att-shed-review.md • 14.10.2026',fontsize=9);save(fig,'08-network-topology')

# Potential RF paths to the documented receivers, explicitly not coverage.
fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.25]);ax=fig.add_subplot(gs[0]);base(ax,False);ax.set_ylim('REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT','REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT');ax.set_yticks(range('REQUIRES_PRIVATE_OUTDOOR_TICK_EXTENT','REQUIRES_PRIVATE_OUTDOOR_TICK_EXTENT',2))
zone=next(z for z in a['yard']['zones'] if z['id']=='shed');x0,z0,x1,z1=zone['bounds_m'];ax.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,facecolor=GRAY,edgecolor=MUT));ax.text((x0+x1)/2,(z0+z1)/2,'ШЕД',ha='center',va='center')
ap=d['shed']['ap'];ay=ap['height_above_yard_m']-d['parameters']['yard_below_upper_floor_m']
ax.scatter(ap['x'],ap['z'],marker='s',c=ACC,s=90,zorder=6);ax.text(ap['x']+.25,ap['z']+.45,'A6',weight='bold',color=ACC)
distances=[]
for n in d['sensing']['receivers']:
 distance=math.dist([ap['x'],ay,ap['z']],[n['x'],n['y'],n['z']]);distances.append(f"{n['id']}: {distance:.1f} м")
 ax.plot([ap['x'],n['x']],[ap['z'],n['z']],ls='--',lw=1.2,c=ACC,alpha=.8);ax.scatter(n['x'],n['z'],c=INK,s=50,zorder=5);ax.text(n['x']-.2,n['z']+.5,n['id'],weight='bold',ha='right')
for room in a['rooms']:
 if room['id'] in ['B1','B2','B3','K','L']:ax.text(*room['label'],room['id'],color=MUT,fontsize=10)
ax.set_title('Возможные пути A6 → ESP32',fontsize=14,weight='bold')
bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(0,1,'Новый передатчик ≠ новый CSI-приёмник',fontsize=17,weight='bold',va='top',color=INK)
sections=[
 (.94,'Геометрия для испытания','Закрытое размещение AP и приёмников удалено.\nПредложенная высота не измерена.\nПрямые 3D-дистанции: '+ ' · '.join(distances)+'.'),
 (.77,'Что действительно добавит информацию','ESP32-S3 принимают CSI от своего AP, только 2,4 ГГц.\nДля дополнительного одновременного пути — ещё один\nприёмник с подтверждённой привязкой к целевому BSSID.\nПерепривязка прежнего ESP32 заменяет его старый путь.'),
 (.59,'Поворот корпуса — проверяемая гипотеза','У AP63 не подтверждён режим чистой H-поляризации.\nСначала фиксируем место, высоту и направление лица;\nзатем сравниваем исходную ориентацию и поворот 90°.\nДля каждой конфигурации — отдельная калибровка.'),
 (.41,'Сравнение по этапам','1. A6 выкл./вкл.: помехи, пропуски, устойчивость сети.\n2. Подтверждённый линк A6 → CSI-приёмник: 2,4 ГГц / 20 МГц.\n3. Фиксированные канал, мощность и BSSID: тест ориентации.\n4. Независимые сессии: пусто / ходьба / сидит / стоит.'),
 (.23,'Граница выводов','Пунктир — геометрия, не покрытие и не активные линки.\nЗакрытый контекст путей удалён; фоновые\nдвижения могут мешать. Улучшение поз, координат и\nдетекции падений пока не продемонстрировано.')]
for y,title,body in sections:
 bx.text(0,y,title,fontsize=12,weight='bold',va='top',color=ACC);bx.text(0,y-.035,body,fontsize=10.5,va='top',linespacing=1.7,color=INK)
fig.supxlabel('Источник: config/placements.json и прошивка RuView, ESP32-S3 datasheet, Juniper AP63 • 14.10.2026\nЗакрытые координаты удалены; положение и перепад высот условны. Частоты действующей сети этим проектом не менялись.',fontsize=9);save(fig,'09-shed-sensing')

# Four separate garage cables share one provisional exterior/roof corridor.
fig=plt.figure(figsize=(16,13),layout='constrained');gs=fig.add_gridspec(3,2,width_ratios=[1,1.25],height_ratios=[1.3,1,1.0]);ax=fig.add_subplot(gs[:2,0])
ax.add_patch(Polygon(g['garage_polygon_xz_m'],closed=True,facecolor='#f2f5f5',edgecolor=INK,lw=1.4))
lane=g['garage_perimeter_ceiling_lane_xz_m'];lane=lane+[lane[0]]
ax.plot([v[0] for v in lane],[v[1] for v in lane],ls=':',lw=1,c=MUT)
gr=[v for v in r['cables'] if v['candidate']=='V1' and v['endpoint'].startswith('G')]
for row in gr:
 if row['endpoint'] in ['G02','G03']:continue
 level=g['elevations']['garage_ceiling_service_y_upper_m']
 lower=[v for v in row['route_xyz'] if abs(v[1]-level)<1e-6]
 ax.plot([v[0] for v in lower],[v[2] for v in lower],c=col[row['kind']],lw=2.5,label='G01–G03 · три кабеля' if row['endpoint']=='G01' else 'G04 · кабель камеры')
 e=next(v for v in d['endpoints'] if v['id']==row['endpoint']);ax.scatter(e['x'],e['z'],c=col[row['kind']],s=75,zorder=5)
ext=gr[0]['outdoor_route_xyz'];exit_xyz=ext[-1]
ax.scatter(exit_xyz[0],exit_xyz[2],marker='^',s=90,c=ACC,zorder=5)
ax.annotate('Общий выход\nна фасад → вверх',xy=(exit_xyz[0],exit_xyz[2]),xytext=(2.2,15.4),arrowprops={'arrowstyle':'->','color':ACC},color=ACC,fontsize=11)
ax.annotate('G01 / G02 / G03\nЗакрытое размещение удалено',xy=('REQUIRES_PRIVATE_GARAGE_POINT_COORDINATE','REQUIRES_PRIVATE_GARAGE_POINT_COORDINATE'),xytext=(2.5,17.5),arrowprops={'arrowstyle':'->','color':INK},fontsize=11,linespacing=1.5)
ax.annotate('G04 · закрытая высота камеры',xy=('REQUIRES_PRIVATE_GARAGE_POINT_COORDINATE','REQUIRES_PRIVATE_GARAGE_POINT_COORDINATE'),xytext=(2.8,14.5),arrowprops={'arrowstyle':'->','color':ORANGE},color=ORANGE,fontsize=11)
ax.annotate('',xy=('REQUIRES_PRIVATE_GARAGE_POINT_COORDINATE','REQUIRES_PRIVATE_GARAGE_POINT_COORDINATE'),xytext=(6,13.65),arrowprops={'arrowstyle':'->','color':ORANGE,'lw':1.1,'linestyle':'--'})
ax.text('REQUIRES_PRIVATE_GARAGE_MAP_LABEL_COORDINATE','REQUIRES_PRIVATE_GARAGE_MAP_LABEL_COORDINATE','ВОРОТА',ha='center',weight='bold',fontsize=11)
ax.set_aspect('equal');ax.set_xlim('REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT','REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT','REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT');ax.set_xlabel('X, м');ax.set_ylabel('Z, м → к воротам');ax.grid(alpha=.12);ax.legend(loc='lower left',fontsize=9);ax.set_title('1 · Гараж: четыре кабеля к одному выходу',weight='bold',fontsize=13)
bx=fig.add_subplot(gs[0,1]);base(bx,False);bx.set_ylim('REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT','REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT');bx.set_xlim('REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT','REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT')
bx.plot([v[0] for v in ext],[v[2] for v in ext],c=ORANGE,lw=2.5,ls='--',label='Наружу, вверх и по крыше')
pth=gr[0]['path_xz'];bx.plot([v[0] for v in pth],[v[1] for v in pth],c=ACC,lw=2.5,label='По чердаку к V1')
bx.scatter(*pth[0],c=INK,marker='D',s=60);bx.annotate('V1',xy=pth[0],xytext=(.3,8.7),weight='bold')
bx.scatter(*pth[-1],c=ORANGE,marker='^',s=65);bx.annotate('R1 · закрытое размещение удалено',xy=pth[-1],xytext=(4.4,10),arrowprops={'arrowstyle':'->','color':ORANGE},fontsize=9,color=ORANGE)
bx.text('REQUIRES_PRIVATE_GARAGE_MAP_LABEL_COORDINATE','REQUIRES_PRIVATE_GARAGE_MAP_LABEL_COORDINATE','Контуры комнат —\nтолько ориентиры;\nформа крыши неизвестна',fontsize=9,color=MUT)
bx.legend(loc='lower left',fontsize=8);bx.set_title('2 · Фасад → крыша → ввод R1 → чердак',weight='bold',fontsize=13)
cx=fig.add_subplot(gs[1,1])
for row in [gr[0],gr[-1]]:
 path=row['route_xyz'];xx=[0]
 for u,v in zip(path,path[1:]):xx.append(xx[-1]+math.hypot(u[0]-v[0],u[2]-v[2]))
 cx.plot(xx,[v[1] for v in path],'-o',markersize=3,lw=1.8,c=col[row['kind']],label='G01–G03' if row['endpoint']=='G01' else 'G04')
for y,label in [('REQUIRES_PRIVATE_PRIVATE_LEVEL','Закрытая отметка ввода'),('REQUIRES_PRIVATE_PRIVATE_LEVEL','Закрытая отметка чердака'),(0,'Пол этажа 0'),('REQUIRES_PRIVATE_CEILING_OR_YARD_LEVEL','Закрытая отметка гаража')]:cx.axhline(y,c=MUT,lw=.7,ls=':');cx.text(.15,y+.08,label,fontsize=8,color=MUT)
cx.set_ylim('REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT','REQUIRES_PRIVATE_GARAGE_PLOT_EXTENT');cx.set_xlabel('От свитча к гаражу: горизонтальная длина пути, м');cx.set_ylabel('Y, м');cx.legend(loc='upper right',fontsize=8);cx.set_title('3 · Развёртка полных трасс; высоты условны',weight='bold',fontsize=12)
ax=fig.add_subplot(gs[2,0]);ax.axis('off');ax.text(0,1,'Ведомость V1: расчётная → нарезка',weight='bold',fontsize=14,va='top',color=INK)
for i,(row,label) in enumerate(zip(gr,['Закрытая функция точки','Закрытая функция точки','Private endpoint role','Закрытая функция точки'])):
 y=.8-i*.13;ax.text(0,y,f"{row['endpoint']}  {label}",fontsize=11);ax.text(1,y,f"{row['design_m']:.1f} → {row['cut_m']} м",ha='right',weight='bold',fontsize=11)
ax.text(0,.16,f"Гараж: {sum(v['cut_m'] for v in gr)} м; весь V1: {r['summary'][0]['copper_cut_m']} м.\nКаждая линия: +15% и 2 м петель, затем округление.",fontsize=11,color=MUT,va='top')
ax=fig.add_subplot(gs[2,1]);ax.axis('off');ax.text(0,1,'Проходка рядом с трубой — не внутри неё',weight='bold',fontsize=14,va='top',color=ORANGE)
ax.text(0,.79,'Закрытые допущения о маршруте и высотах удалены.\nФорма крыши не обмерена. Нужна отдельная герметичная\nпроходка и подходящий цельномедный наружный кабель.\nКаждый лишний 1 м общего пути = +4 м геометрии,\nили +4,6 м с запасом до округления. Закрытая инвентаризация свитчей удалена.\nСтарые внутренние стояки сохранены только для сравнения.',fontsize=11,va='top',linespacing=1.6,color=INK)
fig.suptitle('Новый маршрут гаража: наружный пучок через крышу',fontsize=20,weight='bold',color=INK)
fig.supxlabel('Закрытые коридор и XYZ удалены; кровельный профиль и проходка проектные. Схема не разрешает проход кабеля через действующую вентиляцию/дымоход.\n'+caption,fontsize=9);save(fig,'10-garage-routes')

# Six additional PoE camera handoffs, separate from the three existing routes.
new_cameras=[e for e in d['endpoints'] if e['id'].startswith('C')]
fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.2]);ax=fig.add_subplot(gs[0]);base(ax,False)
for room in a['rooms']:
 if room['id'] not in ['DK','P']:ax.text(*room['label'],room['id'],ha='center',color=MUT,fontsize=9)
for e in d['endpoints']:
 if e['kind']=='camera' and e['floor']=='upper' and not e['id'].startswith('C'):
  ax.scatter(e['x'],e['z'],c=MUT,s=25);ax.text(e['x']+.18,e['z']-.2,e['id'],fontsize=8,color=MUT)
for e in new_cameras:
 row=next(v for v in r['cables'] if v['candidate']=='V1' and v['endpoint']==e['id']);pth=row['path_xz']
 ax.plot([v[0] for v in pth],[v[1] for v in pth],c=ORANGE,lw=1.1,alpha=.7)
 ax.scatter(e['x'],e['z'],c=ORANGE,s=65,marker='o',zorder=6)
 ax.annotate(e['id'],xy=(e['x'],e['z']),xytext=(e['x']+(.2 if e['x']<4 else -.25),e['z']+.4),ha='left' if e['x']<4 else 'right',weight='bold',color=ORANGE,fontsize=11)
v1=r['summary'][0];ax.scatter(v1['x'],v1['z'],c=INK,marker='D',s=70);ax.annotate('V1',xy=(v1['x'],v1['z']),xytext=(v1['x']-.15,v1['z']-.45),weight='bold',color=INK)
ax.set_title('Закрытая инвентаризация новых кабелей удалена',weight='bold',fontsize=15)
bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(0,1,'Новые камеры C01–C06',fontsize=21,weight='bold',color=INK,va='top')
bx.text(0,.94,'Закрытое подтверждение владельца удалено.\nТочки и высоты вывода проектные; углы обзора не рассчитаны.',fontsize=11,va='top',color=MUT,linespacing=1.5)
labels={'C01':'Закрытое размещение','C02':'Закрытое размещение','C03':'Закрытое размещение','C04':'Закрытое размещение','C05':'Закрытое размещение','C06':'Закрытое размещение'}
for i,e in enumerate(new_cameras):
 y=.83-i*.102
 bx.text(0,y,e['id']+'  '+labels[e['id']],fontsize=11.5,weight='bold',color=ORANGE,va='top')
 cuts=[next(v['cut_m'] for v in r['cables'] if v['candidate']==c and v['endpoint']==e['id']) for c in ['V1','V2','V3']]
 bx.text(0,y-.035,f"X={e['x']:.2f}; Z={e['z']:.2f}; Y={e['y']:.2f} м\nНарезка: V1 {cuts[0]} м · V2 {cuts[1]} м · V3 {cuts[2]} м",fontsize=10.5,va='top',linespacing=1.5,color=INK)
bx.text(0,.18,'Закрытая инвентаризация линий, камер и портов удалена',fontsize=15,weight='bold',color=INK,va='top')
bx.text(0,.125,'Закрытые высоты выводов и размещение камер удалены;\nгеометрии вытяжки в модели нет.\nМодели камер и фактическая мощность PoE не заданы.\nЗакрытый результат инвентаризации RJ45 удалён.',fontsize=11,va='top',linespacing=1.6,color=MUT)
fig.supxlabel('Охра: новые камеры; серые: уже учтённые камеры. Закрытое размещение точек удалено.\nВедомость включает 15% на обходы и 2 м петель на кабель. Источник координат: source/additional-camera-placements.json.\n'+caption,fontsize=9);save(fig,'13-camera-additions')
