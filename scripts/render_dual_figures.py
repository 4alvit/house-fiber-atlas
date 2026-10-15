"""Draw the two-house-switch design and export its independent XYZ traces."""
import json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

R=Path(__file__).resolve().parents[1]
a=json.loads((R/'source/architecture.json').read_text())
r=json.loads((R/'data/dual-results.json').read_text())
p=json.loads((R/'data/dual-power-results.json').read_text())
g=json.loads((R/'source/garage-context.json').read_text())
ends={e['id']:e for e in r['endpoints']}
pairs={q['id']:q for q in r['pairs']}
chosen=pairs['V2_V3']
INK='#193844'; MUT='#637980'; TEAL='#087f87'; BLUE='#5d65b3'; ORANGE='#c26e2c'; BG='#eff4f4'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
caption='Проектные координаты и длины по HA 3d; не натурный обмер. Все места требуют проверки полости, доступа и охлаждения.'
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
    ax.set_aspect('equal');ax.set_xlim(-.6,8.1);ax.set_ylim(21.1,-.7)
    ax.set_xlabel('X, м');ax.set_ylabel('Z, м → к переднему фасаду');ax.grid(alpha=.12)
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
            offset={'E07':(-.3,-.38),'E08':(.18,.03),'E09':(-.46,.43),'C01':(-.4,-.28),'C06':(.13,.33),'A2':(-.6,0)}.get(e['id'],(.14,-.18))
            ax.text(e['x']+offset[0],e['z']+offset[1],e['id'],fontsize=7.5,color=color,weight='bold')
    f=q['inter_switch_fiber']['path_xz'];ax.plot(*zip(*f),c=ORANGE,lw=2.5,ls='--',zorder=6)
    f=q['shed_uplink']['path_xz'];ax.plot(*zip(*f),c=INK,lw=2,ls=':',zorder=6)
    ax.text(4.65,.2,'к шеду',fontsize=8,color=INK)
    for s in q['switches']:
        ax.scatter(s['x'],s['z'],marker='D',s=85,c=colors[s['id']],edgecolors='white',zorder=7)
        ax.text(s['x']+.24,s['z']-.3,s['id'],color=colors[s['id']],weight='bold',fontsize=12,zorder=8)
    x,z=g['roof_route']['roof_entry_xz'];ax.scatter(x,z,marker='v',c=ORANGE,s=55,zorder=8)
    ax.text(x+.24,z+.55,'R1 · 4 линии\nиз гаража',fontsize=8,color=ORANGE)

# 14: the complete recommended assignment and cut sheet.
fig=plt.figure(figsize=(16,13),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[1,1.5])
ax=fig.add_subplot(gs[0]);plan(ax,chosen);ax.set_title('Два свитча в комнатах; трассы по чердаку',fontsize=12,weight='bold')
ax=fig.add_subplot(gs[1]);ax.axis('off')
ax.text(0,1,'282 м Ethernet · 24 линии · 8 свободных портов',fontsize=18,weight='bold',va='top',color=INK)
ax.text(0,.953,'V2: вторая спальня, перегородка у TV · 11 / 16 портов · 93 м\nV3: студия, перегородка у входа · 13 / 16 портов · 189 м',fontsize=12,va='top',linespacing=1.6,color=INK)
ax.text(0,.877,'ТОЧКА / НАЗНАЧЕНИЕ',color=MUT,fontsize=9);ax.text(.79,.877,'СВИТЧ',color=MUT,fontsize=9);ax.text(.99,.877,'ОТРЕЗОК',ha='right',color=MUT,fontsize=9)
for i,row in enumerate(chosen['cables']):
    y=.845-i*.0257; color=TEAL if row['switch_id']=='V2' else BLUE
    ax.text(0,y,row['endpoint'],weight='bold',color=color,fontsize=10)
    name=ends[row['endpoint']]['name'].replace('Mist AP63 — ','AP63 · ')
    ax.text(.09,y,name,fontsize=9.5,color=INK)
    ax.text(.80,y,row['switch_id'],weight='bold',color=color)
    ax.text(.99,y,f"{row['cut_m']} м",ha='right',color=INK)
ax.text(0,.195,'ДВА ОТДЕЛЬНЫХ ОПТИЧЕСКИХ КАБЕЛЯ',fontsize=11,weight='bold',color=INK)
ax.text(0,.159,'Шед → V2: 34 м · V2 → V3 по чердаку: 15 м\nВторого оптического кабеля из шеда нет.\nDC от батареи шеда: отдельно 30 м к V2 и 35 м к V3.',fontsize=12,va='top',linespacing=1.6,color=INK)
ax.text(0,.058,'Отрезки включают 15% и сервисные петли. Самая длинная линия: 29 м.\nЦвет кабеля означает свитч. Оранжевый пунктир — внутренняя оптика.\nШедовый кабель: LAN на одной жиле; вторая — отдельный сервис AT&T PON.',fontsize=10,va='top',linespacing=1.5,color=MUT)
fig.suptitle('Основной вариант · V2 + V3',fontsize=23,weight='bold',color=INK)
fig.supxlabel(caption,fontsize=9);save(fig,'14-dual-layout')

# 15: practical alternatives, with each material kept in its own units.
fig=plt.figure(figsize=(17,13),layout='constrained');gs=fig.add_gridspec(2,3,height_ratios=[2.4,1])
ids=['V2_V3','V1_V3','V3_V4'];titles=['1 · минимум кабеля','2 · сохранить шкаф студии','3 · новая ниша в дальней спальне']
for i,(pid,title) in enumerate(zip(ids,titles)):
    q=pairs[pid];ax=fig.add_subplot(gs[0,i]);plan(ax,q,False)
    ax.set_title(title+'\n'+pid.replace('_',' + ')+f" · {q['copper_cut_m']} м Ethernet",fontsize=12,weight='bold',color=INK)
    ax=fig.add_subplot(gs[1,i]);ax.axis('off')
    s=q['switches'];fiber=q['shed_uplink'];inner=q['inter_switch_fiber']; dc=q['dc_feeders']
    lines=[f"Порты: {s[0]['id']} — {s[0]['rj45_used']}/16; {s[1]['id']} — {s[1]['rj45_used']}/16",f"Оптика шед → {fiber['entry_switch_id']}: {fiber['cut_m']} м",f"Отдельная оптика между свитчами: {inner['cut_m']} м",'Отдельные DC: '+' + '.join(str(x['one_way_design_m']) for x in dc)+' м',f"Геометрия Ethernet: {q['copper_geometric_m']:.1f} м",f"Место в рейтинге 28 пар по нарезке: {q['copper_cut_rank']}"]
    ax.text(0,1,'\n'.join(lines),va='top',fontsize=12,linespacing=1.65,color=INK)
    notes=['Два обслуживаемых отсека внутри комнат.\nЭкономит 43 м против одного V3\nи 64 м против одного V1.', '+26 м Ethernet к минимуму.\nИспользует исходную нишу V1;\nоба свитча доступны из студии.', '+3 м Ethernet, −3 м DC к минимуму.\nУ V3 заняты все 16 портов.\nРезерв остаётся только в дальней спальне.']
    ax.text(0,.37,notes[i],va='top',fontsize=11,linespacing=1.5,color=ORANGE)
    if i>0:
        ax.text(0,.12,'При 30 Вт/AP и 15,4 Вт/камеру:\nэта раскладка не проходит PoE даже при 57 В.',va='top',fontsize=10,color=ORANGE)
fig.suptitle('Выбор из 8 мест и 28 пар · метраж, скрытность, распределение портов',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Оптимизация назначения: полная геометрия Ethernet при ≤16 линиях на свитч. Рейтинг пар: сумма округлённых отрезков.\nЦена работ и PoE не входят в геометрическую целевую функцию. '+caption,fontsize=9)
save(fig,'15-dual-comparison')

# 16: one shed fiber + independent indoor fiber, four protected battery branches.
fig=plt.figure(figsize=(17,13),layout='constrained');gs=fig.add_gridspec(2,2,height_ratios=[1.15,1])
ax=fig.add_subplot(gs[0,:]);ax.set_xlim(0,17);ax.set_ylim(0,7);ax.axis('off')
def box(x,y,w,h,title,body,color=INK):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=BG,edgecolor=color,lw=1.5))
    ax.text(x+.15,y+h-.15,title,va='top',fontsize=13,weight='bold',color=color)
    ax.text(x+.15,y+h-.62,body,va='top',fontsize=10.5,linespacing=1.5,color=INK)
def link(x0,y0,x1,y1,label,color=INK,dy=.18,style='-'):
    ax.plot([x0,x1],[y0,y1],c=color,lw=2,ls=style);ax.text((x0+x1)/2,(y0+y1)/2+dy,label,ha='center',va='bottom',fontsize=10,color=color)
box(.2,4.65,4.2,1.55,'ШЕД · netPower 16P','AT&T / h3 / Synology / A6\nЛокальное DC от батареи')
box(6.9,4.65,4,1.55,'ДОМ · V2 / netPower 16P','11 RJ45: 3 AP + 3 камеры + 5 прочих\nОба SFP+ заняты',TEAL)
box(13.2,4.65,3.6,1.55,'ДОМ · V3 / netPower 16P','13 RJ45: 2 AP + 6 камер + 5 прочих\nОдин SFP+ свободен',BLUE)
link(4.4,5.45,6.9,5.45,'10G BiDi\n34 м',TEAL)
link(10.9,5.45,13.2,5.45,'10G · 15 м\nдругой кабель',ORANGE)
ax.text(.2,6.65,'LAN: только одна оптическая линия из шеда; затем самостоятельная линия V2 → V3',fontsize=14,weight='bold',color=INK)
box(.2,.75,4.2,1.55,'Батарея в шеде','36 кВт·ч · 51,8–56,1 В\nДиапазон подтверждён владельцем')
box(6.9,.3,4,1.15,'Orion 5 В → Pi 3','Модель и ток уточняются')
ax.plot([2.3,2.3],[2.3,4.65],c=ORANGE,lw=2);ax.text(2.5,3.45,'F1 · локальная ветвь',color=ORANGE,fontsize=10)
ax.plot([4.4,8.9,8.9],[2,2,4.65],c=ORANGE,lw=2);ax.text(7.2,2.35,'F2 · 30 м AWG12',color=ORANGE,fontsize=10)
ax.plot([4.4,15,15],[1.65,1.65,4.65],c=ORANGE,lw=2);ax.text(12.2,2.05,'F3 · 35 м AWG12',color=ORANGE,fontsize=10)
link(4.4,.95,6.9,.95,'F4',ORANGE,dy=.15)
ax.text(.2,.05,'F1–F4: отдельная DC-защита у батареи. Номиналы и отключающая способность — после проверки кабеля и токов КЗ.',fontsize=10,color=MUT)
ax.text(12.1,.7,'Отказ V2 или его оптики\nотсоединяет V3 от шеда.\nЭто цепочка, не резервный путь.',fontsize=11,color=INK,ha='center',linespacing=1.45)

ax=fig.add_subplot(gs[1,0])
for sid,color in [('V2',TEAL),('V3',BLUE)]:
    for cam,style in [(5,':'),(10,'--'),(15.4,'-')]:
        rows=sorted([q for q in p['scenarios'] if q['plan_id']=='V2_V3' and q['switch_id']==sid and q['temperature_c']==60 and q['camera_pse_scenario_w']==cam],key=lambda q:q['source_voltage_v'])
        ax.plot([q['source_voltage_v'] for q in rows],[max(t['known_current_a'] for t in q['groups']) for q in rows],c=color,ls=style,marker='o',markersize=3,label=f'{sid} · камера {cam:g} Вт')
ax.axhline(1.4,c=ORANGE,lw=1.7,label='Предел группы 1,4 A');ax.set_xlabel('Напряжение у батареи, В');ax.set_ylabel('Ток наиболее нагруженной группы, A')
ax.set_title('PoE: важен бюджет каждой группы из 8 портов',weight='bold',fontsize=13,color=INK);ax.grid(alpha=.18);ax.legend(ncol=2,fontsize=8,loc='upper left')
ax=fig.add_subplot(gs[1,1]);ax.axis('off')
ax.text(0,1,'Сценарий: батарея 51,8 В · провод 60 °C',fontsize=16,va='top',weight='bold',color=INK)
y=.90
for cam in [5,10,15.4]:
    rows=[q for q in p['scenarios'] if q['plan_id']=='V2_V3' and q['temperature_c']==60 and q['source_voltage_v']==51.8 and q['camera_pse_scenario_w']==cam]
    energy=next(q for q in p['energy_combined'] if q['plan_id']=='V2_V3' and q['temperature_c']==60 and q['source_voltage_v']==51.8 and q['camera_pse_scenario_w']==cam)
    suffix=' · PoE не проходит' if not energy['known_scope_valid'] else ''
    ax.text(0,y,f"Камеры по {cam:g} Вт PSE → {energy['daily_kwh']:.2f} кВт·ч/сутки"+suffix,weight='bold',fontsize=11.5,color=ORANGE if suffix else INK)
    ax.text(0,y-.045,'; '.join(f"{q['switch_id']}: {q['switch_voltage_v']:.2f} В / {q['loss_w']:.2f} Вт потерь" for q in rows),fontsize=10.5,color=MUT)
    y-=.145
ax.text(0,.435,'Это расчётный резерв, не измеренное потребление.',fontsize=12,weight='bold',color=ORANGE)
ax.text(0,.38,'Каждый AP принят как 30 Вт на стороне PSE; свитч — 21 Вт.\n10 прочих линий не имеют подтверждённого PoE-бюджета.\nШедовый свитч, NAS, роутеры и Pi в суточные числа не входят.\n\nПри 15,4 Вт на камеру у V3 почти нет запаса уже на 56,1 В.\nПри 51,8 В этот сценарий нарушает ограничения PoE.\nПри 10 Вт/камеру: группы по 60 Вт; у свитчей 50,71 / 50,54 В.\nМодельный предел камеры — около 13,49 Вт PSE;\nэто без неизвестных нагрузок и внутренних потерь PSE.\n\nНужны модели/пики камер и прочие PoE-нагрузки.\nПрямое питание всех потребителей ещё не подтверждено.',fontsize=11,va='top',linespacing=1.5,color=INK)
fig.suptitle('Три свитча · два независимых фидера в дом · одна оптика из шеда',fontsize=22,weight='bold',color=INK)
fig.supxlabel('AWG12 — настоящая медь; две рабочие жилы на каждый фидер. Длина кабеля 65 м, сумма рабочих проводников 130 м.\nСечение, внешнее исполнение, оконцевания и защита проверяются отдельно. '+caption,fontsize=9)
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
print('Rendered dual figures14–16 and28 original +3 alternate assignments as XYZ DXF.')
