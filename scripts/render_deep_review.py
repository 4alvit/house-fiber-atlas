"""Export five readable, source-driven figures for the independent review."""
raise SystemExit('Historical private review-figure inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

R = Path(__file__).resolve().parents[1]
OUT = R / 'review-figures'
OUT.mkdir(exist_ok=True)
def read(name): return json.loads((R / name).read_text())
D = read('data/final-decision.json'); Q = D['selected']
A = read('source/architecture.json'); G = read('data/deep-route-analysis.json')
P = read('data/deep-power-analysis.json'); N = read('data/deep-network-review.json')
INK='#203d43'; TEAL='#077e86'; MUT='#65797c'; ORANGE='#ab592d'; LIGHT='#eef3f1'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
    'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
def save(fig,name):
    for ext in ['png','svg']: fig.savefig(OUT/f'{name}.{ext}',dpi=170,bbox_inches='tight')
    path=OUT/f'{name}.svg'
    path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
    plt.close(fig)
def floor(ax):
    for room in A['rooms']:
        ax.add_patch(Polygon(room['polygon'],facecolor=LIGHT,edgecolor='#a6b5b5',lw=.8))
        ax.text(*room['label'],room['id'],ha='center',color=MUT,fontsize=9)
    ax.set(xlim=(-.5,'REQUIRES_PRIVATE_FLOOR_X_EXTENT'),ylim=('REQUIRES_PRIVATE_FLOOR_Z_EXTENT',-1),xlabel='X, м',ylabel='Z, м → передний фасад')
    ax.set_aspect('equal');ax.grid(alpha=.15)

# Recommendation: the actual chosen root and three distinct cable roles.
fig=plt.figure(figsize=(16,12),layout='constrained');gs=fig.add_gridspec(1,2,width_ratios=[.9,1.5])
ax=fig.add_subplot(gs[0]);floor(ax)
for c in Q['cables']:
    ax.plot(*zip(*c['path_xz']),color=TEAL if c['switch_id']=='REQUIRES_PRIVATE_SWITCH_A' else INK,alpha=.55,lw=.9)
for sw in Q['switches']:
    ax.scatter(sw['x'],sw['z'],s=90,marker='s',color=TEAL if sw['id']=='REQUIRES_PRIVATE_SWITCH_A' else INK,zorder=8)
    ax.annotate(sw['id'],(sw['x'],sw['z']),xytext=(10,-8),textcoords='offset points',fontsize=12,weight='bold')
ax.plot(*zip(*Q['shed_uplink']['path_xz']),color=ORANGE,lw=2.7,ls=':',label='Частное назначение ввода исключено')
ax.plot(*zip(*Q['inter_switch_fiber']['path_xz']),color=ORANGE,lw=2,ls='--',label='Отдельная оптика между свитчами')
ax.scatter('REQUIRES_PRIVATE_PENETRATION_X','REQUIRES_PRIVATE_PENETRATION_Z',color=ORANGE,marker='v',s=60,zorder=9)
ax.annotate('Частная конфигурация проходки исключена',('REQUIRES_PRIVATE_PENETRATION_X','REQUIRES_PRIVATE_PENETRATION_Z'),xytext=(15,20),textcoords='offset points',fontsize=9)
ax.legend(loc='lower left',fontsize=9);ax.set_title('Комнатные ниши; кабели через чердак',weight='bold')
ax=fig.add_subplot(gs[1]);ax.axis('off')
ax.text(0,1,'Частный выбор корня и пары свитчей исключён',weight='bold',fontsize=19,color=INK,va='top')
ax.text(0,.93,'Модель на 24 линии; частный метраж и распределение исключены',fontsize=14,linespacing=1.7,va='top',color=INK)
for x,label in [(.02,'ШЕД'),(.39,'Частное размещение свитча'),(.76,'Частное размещение свитча')]:
    ax.add_patch(Rectangle((x,.67),.22,.075,facecolor=LIGHT,edgecolor=MUT))
    ax.text(x+.11,.708,label,ha='center',va='center',weight='bold',fontsize=10)
for x in [.24,.61]: ax.annotate('',(x+.15,.706),(x,.706),arrowprops={'arrowstyle':'<->','color':TEAL,'lw':2})
ax.text(.31,.756,'Частный метраж',ha='center',color=TEAL);ax.text(.685,.756,'Частный метраж',ha='center',color=TEAL)
ax.text(0,.61,'Почему меняется ввод',weight='bold',fontsize=13,color=INK)
ax.text(0,.575,'Частные количества доступных точек и разница трасс исключены. Резервного пути нет.',fontsize=12,va='top',linespacing=1.5,color=INK)
ax.text(0,.455,'Места — ориентиры для обследования',weight='bold',fontsize=13,color=INK)
ax.text(0,.42,'Частные координаты свитчей и привязка к комнатам исключены.\nНужен доступ из комнаты и теплоотвод. Глубина корпуса 78 мм\nне включает разъёмы, кабельные изгибы и монтаж.',fontsize=11.5,va='top',linespacing=1.55,color=INK)
ax.text(0,.265,'Электрический допуск ещё не закрыт',weight='bold',fontsize=13,color=ORANGE)
ax.text(0,.23,'Частный выбор и рассчитанные запасы исключены.\nПри условном падении 0,5 В, 60°C и 10 Вт на камеру:\nДвойная медь рассчитана отдельно; монтаж остаётся неподтверждённым.',fontsize=11.5,va='top',linespacing=1.55,color=INK)
ax.text(0,.065,'Источник: финальное решение и расчёт AWG10, 15.10.2026.\nВсе метры включают проектные запасы; реальные трассы не обмерены.',fontsize=9,color=MUT,va='top')
fig.suptitle('House Fiber Atlas · решение после независимой проверки',fontsize=22,weight='bold',color=INK)
save(fig,'17-final-layout-and-topology')

# Geometry: acknowledge both the computed optimum and the real furniture issue.
fig,axs=plt.subplots(2,2,figsize=(15,11),layout='constrained')
ax=axs[0,0];floor(ax)
for s in G['wall_segments']: ax.plot(*zip(s['start_xz'],s['end_xz']),lw=3,color=TEAL)
for s in Q['switches']: ax.scatter(s['x'],s['z'],s=65,color=INK,marker='s');ax.text(s['x']+.2,s['z'],s['id'])
for s in D['refined_comparison']['sites']: ax.scatter(s['x'],s['z'],s=75,color=ORANGE,marker='x')
ax.set_title('Частные простенки и результат перебора исключены; шаг ≤1 см.\nКвадрат: выбор; крест: альтернатива',fontsize=11)
ax=axs[0,1];names=['Частная конфигурация','Частная конфигурация','Частная конфигурация','Частная конфигурация'];vals=['REQUIRES_PRIVATE_CUT_LENGTH','REQUIRES_PRIVATE_CUT_LENGTH','REQUIRES_PRIVATE_CUT_LENGTH','REQUIRES_PRIVATE_CUT_LENGTH']
bars=ax.bar(names,vals,color=[MUT,TEAL,ORANGE,MUT]);ax.bar_label(bars,padding=4)
ax.set(ylabel='Сумма отрезков Ethernet, м',ylim=(0,'REQUIRES_PRIVATE_CUT_CHART_LIMIT'),xlabel='Рассчитанная схема')
ax.set_title('Частный геометрический выигрыш исключён',weight='bold');ax.grid(axis='y',alpha=.15)
ax=axs[1,0];h=G['height_sensitivity'];ax.plot([v['height_m'] for v in h],[v['main_cut_m'] for v in h],marker='o',color=TEAL)
ax.set(xlabel='Высота обоих свитчей от пола, м',ylabel='Сумма отрезков Ethernet, м',title='Чувствительность высоты до 1,8 м; частная база и результат исключены')
ax.grid(alpha=.2)
ax=axs[1,1];ax.axis('off')
ax.text(0,1,'Почему не выбираю точечный минимум',weight='bold',fontsize=14,va='top',color=INK)
ax.text(0,.88,'Частная геометрия, мебельные конфликты и итоги исключены.\nИсходное отклонение общей трассы +1 м остаётся сценарием.\nМинимум относится только к выбранным отрезкам стен и принятой высоте в модели.\nПригодность полостей и препятствия не доказаны.',fontsize=12,va='top',linespacing=1.7,color=INK)
fig.suptitle('Геометрия: длина — важна, доступ и питание — тоже',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Источник: deep-route-analysis; полная геометрия × 1,15 + 2 м на каждый Ethernet-кабель, ceil. Проект, не обмер.',fontsize=10)
save(fig,'18-geometry-and-sensitivity')

# Power: all values are scenario outputs, never a promised operating voltage.
fig,axs=plt.subplots(2,2,figsize=(15,10),layout='constrained')
for sw,color in [('REQUIRES_PRIVATE_SWITCH_A',TEAL),('REQUIRES_PRIVATE_SWITCH_B',INK)]:
    rows=sorted([x for x in P['scenarios'] if x['switch_id']==sw and x['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10],key=lambda x:x['pse_drop_scenario_v'])
    axs[0,0].plot([x['pse_drop_scenario_v'] for x in rows],[x['pse_voltage_v'] for x in rows],marker='o',label=sw,color=color)
ax=axs[0,0];ax.axhline(50,color=ORANGE,ls='--',label='Граница Type 2: 50 В');ax.legend()
ax.set(xlabel='Предполагаемое внутреннее падение PSE, В',ylabel='Напряжение на выходе PSE, В',title='AWG12: внутренние потери меняют вывод');ax.grid(alpha=.2)
ax=axs[0,1];rows=[]
for x in P['conductor_comparison']:
    if x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['pse_drop_scenario_v']==.5 and x.get('each_corridor_pse_scenario_w',0)==0 and x['camera_pse_scenario_w']==10:
        rows.append(x)

# Field names are exported explicitly by the independent calculation.
rows=[x for x in rows if x['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and x['conductor_temperature_c']==60 and x['contact_loop_ohm']==.02]
assert len(rows)==3
by={str(x['gauge_awg_scenario']):x for x in rows}
assert set(by)=={'12','10','8'}
keys=sorted(by,key=lambda s:-int(s));vals=[by[k]['pse_voltage_v'] for k in keys]
bars=ax.bar(['AWG'+k for k in keys],vals,color=[MUT,TEAL,INK]);ax.bar_label(bars,fmt='%.3f В',padding=4)
ax.axhline(50,color=ORANGE,ls='--');ax.set(ylim=(49.8,51.1),ylabel='Напряжение PSE, В',xlabel='Сечение медного проводника',title='Та же частная трасса: эффект большего сечения')
ax=axs[1,0]
ss=[x for x in P['sensitivity'] if x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['pse_drop_scenario_v']==.5 and x['case'] in ['reference','hot_75C','contacts_0.05','length_plus10pct']]
lab={'reference':'База: 60°C','hot_75C':'Жила 75°C','contacts_0.05':'Контакты 0,05 Ω','length_plus10pct':'Длина +10%'}
bars=ax.barh([lab[x['case']] for x in ss],[x['pse_voltage_v'] for x in ss],color=[TEAL if x['conditional_pass'] else ORANGE for x in ss]);ax.bar_label(bars,fmt='%.3f',padding=5)
ax.axvline(50,color=INK,ls='--');ax.set(xlim=(49.75,50.15),xlabel='Напряжение PSE, В',ylabel='Отдельный сценарий отклонения',title='AWG12: модельный запас чувствителен к отклонениям');ax.invert_yaxis()
ax=axs[1,1];ax.axis('off');ax.text(0,1,'Условия всех графиков',weight='bold',fontsize=14,va='top',color=INK)
ax.text(0,.88,'30 Вт PSE на AP; 10 Вт на камеру.\nсобственные 21 Вт на свитч.\nКроме верхнего левого: падение PSE 0,5 В.\nКонтакты 0,02 Ω и жила 60°C, кроме подписанных.\n\nПрочие нагрузки ещё не закрыты.\nРеальное внутреннее падение не измерено.\nНовые камеры — native Ethernet/PoE, модели неизвестны.\n\nAWG10 / AWG8, ΔPSE=1 В: частные результаты исключены.\nЭто расчёт, а не готовое разрешение на монтаж.',va='top',fontsize=11.5,linespacing=1.6,color=INK)
fig.suptitle('Прямой DC: учитывать всю цепь до PSE',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Источник: deep-power-analysis. Тепло внутреннего PSE-тракта включено в ток фидера; Ethernet-потери не посчитаны дважды.',fontsize=9)
save(fig,'19-power-margins')

# Physical reachability, distinct from application availability.
cases=['house_interconnect_break','REQUIRES_PRIVATE_SWITCH_A_FAILURE','REQUIRES_PRIVATE_SWITCH_B_FAILURE','shed_LAN_fiber_or_shed_switch_failure','PON_strand_only_failure','common_battery_or_BMS_failure']
labels=['Внутренняя оптика оборвана','Частный свитч / его DC-ветка','Частный свитч / его DC-ветка','Шедовый LAN / свитч шеда','Только PON-жила','Общая батарея / BMS']
fig,axs=plt.subplots(1,2,figsize=(16,6),layout='constrained')
for ax,root in zip(axs,['REQUIRES_PRIVATE_SWITCH_A','REQUIRES_PRIVATE_SWITCH_B']):
    rows=[next(x for x in N['failure_domains'] if x['root']==root and x['failure']==c) for c in cases]
    ys=list(range(len(rows)));ax.barh(ys,[x['shed_reachable_count'] for x in rows],color=LIGHT,edgecolor=MUT,label='Все доступные точки')
    ax.barh(ys,[x['shed_reachable_garage_count'] for x in rows],color=TEAL,label='Из них гаражные')
    for y,x in zip(ys,rows): ax.text(x['shed_reachable_count']+.3,y,f"{x['shed_reachable_count']}/24 · гараж {x['shed_reachable_garage_count']}",va='center',fontsize=9)
    ax.set(yticks=ys,yticklabels=labels,xlim=(0,32),xlabel='Точки с физическим путём до шеда, шт.',ylabel='Отказавший элемент',title=f'Ввод в {root}'+(' — выбран' if root=='REQUIRES_PRIVATE_SWITCH_B' else ' — сравнение'))
    ax.invert_yaxis();ax.legend(loc='lower right',fontsize=9)
fig.suptitle('Выбор корня меняет доступность при отказах',fontsize=19,weight='bold',color=INK)
fig.supxlabel('Источник: deep-network-review. Считается физический путь при исправных остальных элементах; DHCP/VLAN/HA/запись требуют отдельной проверки.',fontsize=9)
save(fig,'20-failure-domains')
# Current AWG10 revision: separate the selected conductor from hypothetical parallel.
F=json.loads((R/'data/feeder-options.json').read_text())
fig,axs=plt.subplots(2,2,figsize=(15,10),layout='constrained')
options=['awg12','awg10','awg8','parallel_awg10']; labels=['AWG12','AWG10\nсравнение','AWG8','2×AWG10\nидеальная параллель']
ax=axs[0,0]
for drop,color,offset in [(.5,TEAL,-.18),(1,ORANGE,.18)]:
    vals=[next(x['pse_voltage_v'] for x in F['reference'] if x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['option_id']==o and x['pse_drop_scenario_v']==drop) for o in options]
    bars=ax.bar([i+offset for i in range(4)],vals,.36,label=f'Падение PSE {drop:g} В',color=color)
    ax.bar_label(bars,fmt='%.3f',padding=3,fontsize=9)
ax.axhline(50,color=INK,ls='--',lw=1)
ax.set(xticks=range(4),xticklabels=labels,ylim=(49.3,51.3),xlabel='Медные жилы на полярность',ylabel='Напряжение PSE, В',title='Частная трасса: запас до границы 50 В');ax.legend(fontsize=9)
ax=axs[0,1]
for o,color in [('awg10',TEAL),('parallel_awg10',INK)]:
    rows=sorted([x for x in F['scenarios'] if x['option_id']==o and x['switch_id']=='REQUIRES_PRIVATE_SWITCH_B' and x['source_voltage_v']=='REQUIRES_PRIVATE_BATTERY_LOWER_V' and x['conductor_temperature_c']==60 and x['camera_pse_scenario_w']==10],key=lambda x:x['pse_drop_scenario_v'])
    ax.plot([x['pse_drop_scenario_v'] for x in rows],[x['pse_voltage_v'] for x in rows],marker='o',color=color,label='AWG10' if o=='awg10' else '2×AWG10, идеальная модель')
ax.axhline(50,color=ORANGE,ls='--');ax.set(xlabel='Предполагаемое падение внутри PSE, В',ylabel='Напряжение PSE, В',title='Неизмеренное падение меняет результат');ax.legend(fontsize=9);ax.grid(alpha=.2)
ax=axs[1,0];vals=[sum(x['feeder_loss_w'] for x in F['reference'] if x['option_id']==o and x['pse_drop_scenario_v']==.5) for o in options]
bars=ax.bar(labels,vals,color=[MUT,TEAL,MUT,INK]);ax.bar_label(bars,fmt='%.2f Вт',padding=4)
ax.set(xlabel='Вариант для каждого из двух фидеров',ylabel='Суммарные потери фидеров, Вт',ylim=(0,8),title='Две ветки: потери меди и контактов')
ax=axs[1,1];ax.axis('off')
ax.text(0,1,'Сравнение: две отдельные пары AWG10',weight='bold',fontsize=14,va='top',color=INK)
ax.text(0,.9,'жила 60°C; AP 30 Вт; камера 10 Вт.\n21 Вт на свитч; контакты каждой петли 0,02 Ом.\nСлева внизу: падение PSE 0,5 В. Все числа — модель.\n\nИдеальные 2×AWG10 делят сопротивление меди,\nно НЕ общих контактов.\nГрупповой предел 1,4 А PoE остаётся.\n\nКонцы резервного кабеля требуют изоляции; монтаж параллели не подтверждён.\nОбрыв целой параллельной ветви вернёт AWG10-режим.\nРеальные нагрузки, защита и окончания ещё проверяются.',fontsize=11.5,va='top',linespacing=1.55,color=INK)
fig.suptitle('AWG10 и двойная медь · расчёт 15.10.2026',fontsize=21,weight='bold',color=INK)
fig.supxlabel('Источник: feeder-options.json, Southwire SPEC10028 и модель netPower. Нагрузка неполная; монтаж параллели не подтверждён.',fontsize=10)
save(fig,'21-awg10-feeders')
print('Rendered five independent-review figures (PNG/SVG).')
