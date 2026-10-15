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
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white','svg.fonttype':'none'})
ACC='#007c83';BLUE='#416caa';INK='#1e3540';MUT='#637980';ORANGE='#b56527';GRAY='#dae3e5'
col={'ap':ACC,'camera':ORANGE,'tv':BLUE,'socket':BLUE,'iot':INK,'reserve':MUT}
caption='Источник: закрытая модель + проектные точки • 14.10.2026 • размеры модели, не натурный обмер'

def save(fig,name):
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
  if row['external_tail_m']>0:ax.plot([e['anchor'][0],e['x']],[e['anchor'][1],e['z']],c=col[e['kind']],ls=':')
 ax.scatter(s['x'],s['z'],marker='D',s=85,c=INK,zorder=7)
 ax.annotate(s['id'],(s['x'],s['z']),(s['x']-.15,s['z']-.5),fontsize=10,weight='bold',color=INK)
 if labels:endpoints(ax)
# Three side-by-side, consistent scale.
fig,axs=plt.subplots(1,3,figsize=(14,12),layout='constrained')
for ax,s in zip(axs,r['summary']):
 base(ax);route(ax,s);ax.set_title(s['id']+' · '+['Закрытое размещение','Закрытое помещение','Закрытое размещение'][int(s['id'][1])-1]+'\n'+f"{s['copper_cut_m']} м меди к нарезке; оптика ≈ {s['fiber']['design_m']:.1f} м",fontsize=12,weight='bold',color=INK)
fig.suptitle('Сценарий трёх мест свитча: одинаковые 14 линий',fontsize=18,color=INK)
fig.supxlabel('Бирюзовый: AP; синий: TV/розетка; охра: камеры; серый: коридор. Ромб: свитч.\nЛинии — проекция по чердаку; спуски включены. '+caption,fontsize=9)
save(fig,'01-three-options')
# Detailed selected plan with schedule panel.
fig=plt.figure(figsize=(14,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.15]);ax=fig.add_subplot(gs[0]);base(ax);route(ax,r['summary'][0]);ax.set_title('V1 · закрытые сведения о размещении отсека удалены',weight='bold')
bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(0,1,'Закрытые результаты и инвентаризация линий удалены',fontsize=19,weight='bold',va='top',color=INK)
bx.text(0,.95,'Включены спуски, 15% на обходы и 2 м запаса на линию.\nЭто проектная ведомость; перед резкой — обмер.',fontsize=10,va='top',color=MUT)
y=.875
for e in d['endpoints']:
 row=next(x for x in r['cables'] if x['candidate']=='V1' and x['endpoint']==e['id'])
 bx.text(0,y,e['id'],weight='bold',color=col[e['kind']]);bx.text(.09,y,e['name'],fontsize=11);bx.text(.99,y,f"{row['cut_m']} м",ha='right',weight='bold');y-=.045
bx.text(0,.18,'Решение',fontsize=14,weight='bold',color=INK)
bx.text(0,.145,'Закрытое размещение отсека и результаты сценариев удалены.\nДоступ и воздух требуют проверки.',fontsize=11,va='top',linespacing=1.65)
fig.supxlabel(caption,fontsize=9);save(fig,'02-preferred-routes')
# Cost comparisons + optimization heatmap.
fig=plt.figure(figsize=(14,10),layout='constrained');gs=fig.add_gridspec(2,2,width_ratios=[1.15,1]);ax=fig.add_subplot(gs[:,0]);base(ax,False)
q=r['grid'];sc=ax.scatter([v[0] for v in q],[v[1] for v in q],c=[v[2] for v in q],cmap='cividis_r',marker='s',s=13,edgecolors='none')
for s in r['summary']:
 ax.scatter(s['x'],s['z'],s=80,c='white',edgecolor=INK,zorder=5);ax.text(s['x']+.15,s['z']-.2,s['id'],weight='bold',color=INK)
b=r['grid_min'];ax.scatter(b['x'],b['z'],marker='*',s=150,c=ORANGE,zorder=6);ax.text(b['x']+.15,b['z']+.5,'min',weight='bold')
ax.set_title('Сценарий: сумма геометрических длин 14 линий',weight='bold');fig.colorbar(sc,ax=ax,shrink=.6,label='Сумма, м (со спусками, без запаса)')
ax=fig.add_subplot(gs[0,1]);names=[s['id'] for s in r['summary']];yy=range(3)
ax.barh(yy,[s['copper_cut_m'] for s in r['summary']],height=.55,color=[ACC,GRAY,GRAY]);ax.set_yticks(yy,names);ax.invert_yaxis();ax.set_xlim(0,190);ax.set_xlabel('Сумма нарезаемых отрезков Cat6A, м');ax.set_title('Сравнение сценариев размещения',loc='left',weight='bold')
for i,s in enumerate(r['summary']):ax.text(s['copper_cut_m']+2,i,str(s['copper_cut_m'])+' м',va='center')
ax=fig.add_subplot(gs[1,1]);ax.axis('off');ax.text(0,1,'Сценарий V1',fontsize=17,weight='bold',va='top',color=INK)
ax.text(0,.88,'Закрытые размещение и результаты сценариев удалены.\nНеобходимость панели, питания и обслуживания сохраняется.\nПолость стены не доказана.\n\nСетка 0,20 м; карта не учитывает стропила,\nвоздуховоды и локальные препятствия.',fontsize=12,va='top',linespacing=1.5,color=INK)
fig.supxlabel(caption,fontsize=9);save(fig,'03-optimization')
# Outdoor diagram and vertical route.
fig,axs=plt.subplots(1,2,figsize=(14,10),layout='constrained');ax=axs[0];base(ax,False);ax.set_ylim('REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT','REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT')
for zone in a['yard']['zones']:
 x0,z0,x1,z1=zone['bounds_m'];ax.add_patch(Rectangle((x0,z0),x1-x0,z1-z0,facecolor='#e8e0ce' if zone['id']=='shed' else '#e3e8e9',edgecolor=MUT,lw=1,ls='--'));ax.text((x0+x1)/2,(z0+z1)/2,{'shed':'ШЕД','solar':'Солнечные панели','play':'Игровая зона'}[zone['id']],ha='center',va='center',fontsize=9,rotation=90 if zone['id']=='play' else 0)
s=r['summary'][0];f=s['fiber'];ax.plot([x[0] for x in f['path_xz']],[x[1] for x in f['path_xz']],lw=2,c=ACC,label='По чердаку')
ax.plot([x[0] for x in f['duct_xz']],[x[1] for x in f['duct_xz']],lw=2,ls='--',c=ORANGE,label='Наружная трасса — гипотеза');ax.scatter(s['x'],s['z'],c=INK,s=70,marker='D');ax.text(s['x']+.2,s['z'],'V1');ax.scatter('REQUIRES_PRIVATE_OUTDOOR_SOURCE_COORDINATE','REQUIRES_PRIVATE_OUTDOOR_SOURCE_COORDINATE',c=INK,s=70,marker='D');ax.legend(loc='lower right',fontsize=9);ax.set_title('Оптика OS2 · вид сверху',weight='bold')
ax=axs[1];path=f['route_xyz'];xx=[0]
for u,v in zip(path,path[1:]):xx.append(xx[-1]+math.hypot(u[0]-v[0],u[2]-v[2]))
ax.plot(xx,[v[1] for v in path],'-o',lw=2,c=ACC,markersize=4)
for y,label in [(0,'Пол второго этажа'),('REQUIRES_PRIVATE_CEILING_OR_YARD_LEVEL','Закрытая отметка потолка'),('REQUIRES_PRIVATE_CEILING_OR_YARD_LEVEL','Закрытая условная отметка двора')]:ax.axhline(y,c=MUT,lw=.7,ls=':');ax.text(.3,y+.12,label,fontsize=9,color=MUT)
ax.set_xlabel('Накопленная горизонтальная длина трассы, м');ax.set_ylabel('Y, м относительно пола второго этажа');ax.set_ylim('REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT','REQUIRES_PRIVATE_OUTDOOR_PLOT_EXTENT');ax.set_title('Развёртка V1 → шед',weight='bold');ax.grid(alpha=.15)
ax.text(.02,.96,f"Геометрия: {f['geometric_m']:.1f} м\n+15% и петли 3 + 3 м: {f['design_m']:.1f} м\nЗакрытый предварительный типоразмер удалён,\nзаказывать после замера трассы.",transform=ax.transAxes,va='top',fontsize=11,bbox={'facecolor':'white','edgecolor':'none','alpha':.9})
fig.supxlabel('Закрытые размеры двора и межэтажная отметка — допущения. Глубина трубы лишь для модели, не монтажное требование.\n'+caption,fontsize=9);save(fig,'04-fiber-site-section')
# RF channels.
fig=plt.figure(figsize=(13,11),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.1]);ax=fig.add_subplot(gs[0]);base(ax)
rf=[('A1','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A2','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A3','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A4','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT'),('A5','REQUIRES_PRIVATE_RADIO_ASSIGNMENT','REQUIRES_PRIVATE_RADIO_ASSIGNMENT')]
for id,two,five in rf:
 e=next(e for e in d['endpoints'] if e['id']==id);ax.scatter(e['x'],e['z'],s=90,c=ACC,marker='s');ax.annotate(id+'\n2,4: '+two+'\n5: '+five,(e['x'],e['z']),(e['x']+.35,e['z']-.4),fontsize=8,weight='bold',color=INK)
bx=fig.add_subplot(gs[1]);bx.axis('off');bx.text(0,1,'Пять кабелей ≠ пять радио 2,4 ГГц',fontsize=18,weight='bold',va='top',color=INK)
bx.text(0,.92,'Стартовый план; ширина везде 20 МГц.\nЧастотный регион: подтвердить в Mist.\n\nЗакрытые назначения AP и каналов удалены.\nРазные 20-МГц каналы. Не ставить 80 МГц\nс теми же номерами без нового планирования.\n\nРезервная AP: радио выключены до отказа.\nSamsung: учесть в этом же плане либо\nотключить Wi-Fi, если он не нужен.\nZigbee: канал задаёт координатор;\nне менять отдельно на роутере.\n\nЛицом вниз — проверить на временном\nкреплении. Не класть корпус на вату.\nКрепить к конструкции, не к гипсокартону.\n\nНет расчётных «кругов покрытия»:\nсостав потолка и радиозатухание неизвестны.\nЗакрытое помещение проверить отдельно.',fontsize=12,va='top',linespacing=1.55,color=INK)
fig.supxlabel('Источники: Juniper AP63 / Mist RRM; полный список в research/hardware-review.md • 14.10.2026\nЭто пусковой план, не результат RF-обследования.',fontsize=9);save(fig,'05-radio-plan')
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
ax.text(.5,.6,'Габариты отсека — после выбора свитча.\nОбщая толщина стены — это не полезная глубина.\nКорпус может выступать. Заподлицо не обещается.',fontsize=10,color=INK)
fig.supxlabel('Схема вентиляции без масштаба; строительная конструкция и зазоры оборудования не обследованы.\n'+caption,fontsize=9);save(fig,'06-cabinet-detail')
# Genuine XYZ traces with upper floor walls clipped for visibility.
fig=plt.figure(figsize=(14,10));ax=fig.add_subplot(111,projection='3d')
for room in a['rooms']:
 poly3=[(x,z,0) for x,z in room['polygon']];ax.add_collection3d(Poly3DCollection([poly3],facecolor='#edf2f3',edgecolor='#aebdc1',alpha=.7,lw=.5))
for row in r['cables']:
 if row['candidate']=='V1':
  pth=row['route_xyz'];ax.plot([v[0] for v in pth],[v[2] for v in pth],[v[1] for v in pth],c=col[row['kind']],lw=1.4)
s=r['summary'][0];ax.scatter(s['x'],s['z'],s['y'],marker='D',s=80,c=INK);ax.text(s['x'],s['z'],s['y']+.2,'V1')
for e in d['endpoints']:ax.scatter(e['x'],e['z'],e['y'],c=col[e['kind']],s=15);ax.text(e['x'],e['z'],e['y']+.1,e['id'],fontsize=7)
ax.set_xlabel('X, м');ax.set_ylabel('Z, м');ax.set_zlabel('Y, м (высота)');ax.set_xlim(0,'REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT');ax.set_ylim('REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT',0);ax.set_zlim(0,'REQUIRES_PRIVATE_PHYSICAL_SCENE_EXTENT');ax.set_box_aspect(('REQUIRES_PRIVATE_PHYSICAL_SCENE_ASPECT_EXTENT','REQUIRES_PRIVATE_PHYSICAL_SCENE_ASPECT_EXTENT','REQUIRES_PRIVATE_PHYSICAL_SCENE_ASPECT_EXTENT'));ax.view_init(elev=42,azim=-63);ax.set_title('V1 · 3D-трассы со спусками\nЗакрытые условные отметки удалены',fontsize=15,pad=15)
fig.text(.5,.035,'Бирюзовый: AP; синий: TV/розетка; охра: камеры; серый: коридор.\n'+caption,ha='center',fontsize=9);save(fig,'07-routes-3d')
# DXF 3D polylines + room footprints, no external CAD dependency.
out=['0','SECTION','2','ENTITIES']
def line3(layer,pts):
 out.extend(['0','POLYLINE','8',layer,'66','1','70','8'])
 for x,y,z in pts:out.extend(['0','VERTEX','8',layer,'10',str(x),'20',str(z),'30',str(y),'70','32'])
 out.extend(['0','SEQEND','8',layer])
for room in a['rooms']:line3('FLOOR_'+room['id'],[[x,0,z] for x,z in room['polygon']+[room['polygon'][0]]])
for row in r['cables']:line3(row['candidate']+'_'+row['endpoint'],row['route_xyz'])
for s in r['summary']:line3(s['id']+'_FIBER',s['fiber']['route_xyz'])
out+=['0','ENDSEC','0','EOF'];(R/'exports/routes-3d.dxf').write_text('\n'.join(out)+'\n')
print('Rendered base figures and CAD traces (DXF, model metre units).')
# Topology and explicit home port allocation (device models still unconfirmed).
fig,ax=plt.subplots(figsize=(14,7),layout='constrained');ax.set_xlim(0,14);ax.set_ylim(0,7);ax.axis('off')
def block(x,y,w,h,title,body):
 ax.add_patch(Rectangle((x,y),w,h,facecolor='#f2f5f5',edgecolor=INK,lw=1.2));ax.text(x+.2,y+h-.3,title,fontsize=13,weight='bold',va='top',color=INK);ax.text(x+.2,y+h-.8,body,fontsize=10,va='top',linespacing=1.7,color=INK)
block(.2,2.9,3.1,2.3,'Свитч в шеде','Модель / питание / нагрузка\nуточняются отдельно\nСобственное питание\nSFP+ 10GBASE-LR')
block(6.0,2.4,3.8,3.2,'V1 · закрытое размещение свитча удалено','24 RJ45 + минимум 2 SFP+\nЗакрытое распределение портов удалено')
ax.plot([3.3,6.0],[4,4],lw=3,c=ACC);ax.text(4.65,4.4,'OS2 · 10 Гбит/с',ha='center',weight='bold',color=ACC);ax.text(4.65,3.2,'2 активные жилы\nLC/UPC duplex\n+ запасные жилы',ha='center',fontsize=10)
for y,label in [(6.2,'Закрытая инвентаризация AP63 удалена'),(4.7,'E01 · закрытая функция точки'),(3.6,'E02–E03 · закрытые функции точек'),(2.5,'E04–E06 · закрытые функции точек'),(1.4,'E07–E09 · закрытые функции точек')]:
 ax.plot([9.8,10.3,10.3,10.8],[4,4,y,y],c=MUT,lw=1);ax.text(10.9,y,label,va='center',fontsize=10)
ax.text(.3,1.9,'Звезда: отдельный кабель к каждой точке.\nОптика передаёт данные, не питание.\nЛокальная сеть / WAN-шлюз в этом задании не определены.',fontsize=11,linespacing=1.7,color=INK)
ax.text(6.05,.6,'Закрытые агрегированные оценки PoE удалены.\nБюджет уточнить по моделям и классам.\nEthernet / PoE Zigbee и Samsung пока не подтверждены.',fontsize=10,linespacing=1.7,color=INK)
ax.set_title('Топология и порты · закрытая инвентаризация удалена',fontsize=16,pad=15,weight='bold')
fig.supxlabel('Проектная схема • 14.10.2026 • характеристики AP: Juniper; оборудование свитчей ещё не выбрано',fontsize=9);save(fig,'08-network-topology')
