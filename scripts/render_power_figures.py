"""Render reproducible DC architecture and performance from checked power results."""
raise SystemExit('Historical private power-figure inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.')
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
R=Path(__file__).resolve().parents[1]
r=json.loads((R/'data/power-results.json').read_text())
p=r['parameters']
ACC='#007c83'; BLUE='#416caa'; INK='#1e3540'; MUT='#637980'; ORANGE='#b56527'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.facecolor':'white'})
def save(fig,name):
    fig.text(.5,-.025,'COMPARISON SCENARIO: one house switch. The four power branches are shown in figure 16.',ha='center',fontsize=10,weight='bold',color=ORANGE)
    fig.savefig(R/'figures'/f'{name}.svg',bbox_inches='tight')
    f=R/'figures'/f'{name}.svg'; f.write_text('\n'.join(s.rstrip() for s in f.read_text().splitlines())+'\n')
    fig.savefig(R/'figures'/f'{name}.png',dpi=170,bbox_inches='tight'); plt.close(fig)
fig,ax=plt.subplots(figsize=(18,11));ax.set_xlim(0,18);ax.set_ylim(0,11);ax.axis('off')
def box(x,y,w,h,title,body,color=ACC):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08,rounding_size=0.12',facecolor='#f0f5f4',edgecolor=color,lw=1.4))
    ax.text(x+.18,y+h-.2,title,ha='left',va='top',fontsize=12.5,weight='bold',color=color)
    ax.text(x+.18,y+h-.68,body,ha='left',va='top',fontsize=11,linespacing=1.55,color=INK)
def arrow(a,b,label=None):
    ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':ACC,'lw':2})
    if label:ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.14,label,ha='center',va='bottom',fontsize=10,color=INK)
ax.text(0,10.7,'Two switches and controller: three separate DC branches',fontsize=24,weight='bold',color=INK)
ax.text(0,10.1,'Proposed layout • shared battery, separate protection and servicing • 2026-10-14',fontsize=12,color=MUT)
box(.1,4.7,3.05,3.2,'LiFePO₄ · private capacity omitted','Private charge limits and solar observations omitted')
arrow((3.23,6.3),(4.05,6.3));ax.plot([4.05,4.05],[2.7,8.5],c=ACC,lw=2)
box(4.65,7.85,2.6,1.35,'F1 / DC disconnect','Protection at battery')
arrow((4.05,8.5),(4.57,8.5));arrow((7.33,8.5),(11.35,8.5),'Private feeder specification omitted')
box(11.45,7.35,6.35,2.5,'HOUSE · MikroTik netPower 16P',f"High-voltage input 48–57 V\n16×1GbE PoE + 2×10G SFP+\n{p['switch']['required_copper_lines']} lines need {p['switch']['copper_port_deficit']} more RJ45 ports\nPoE limit: 1.4 A per group of 8 ports")
box(4.65,5.15,2.6,1.35,'F2 / DC disconnect','Separate branch')
arrow((4.05,5.8),(4.57,5.8));arrow((7.33,5.8),(11.35,5.8),'Local length not measured')
box(11.45,4.8,6.35,2.1,'SHED · same netPower 16P','Same 48–57 V input and PoE limits\nLoad and short feeder calculated separately')
box(4.65,2.05,2.6,1.35,'F3 / DC protection','Controller supply')
arrow((4.05,2.7),(4.57,2.7));arrow((7.33,2.7),(8.25,2.7))
box(8.35,1.85,4.0,1.95,'Victron Orion → 5 V','Verify SKU, input range\nand current rating',BLUE)
arrow((12.43,2.7),(13.75,2.7),'5 V DC')
box(13.85,1.85,3.95,1.95,'Pi 3 · Venus OS','Via POWER IN\nCerbo / GX role\nIndependent of PoE',BLUE)
ax.text(.1,3.7,'Lines show branches.\nEach has supply and return.\nShared BMS remains a common\npoint of disconnection.',fontsize=11,color=MUT,linespacing=1.5,va='top')
ax.text(.1,.95,'AWG12 does not fit the stock AWG14–20 adapter: use a rated transition. NM-B is for dry locations only.',fontsize=11,color=INK)
ax.text(.1,.52,'Outdoor sections require suitable wet-location cable. DC protection ratings and grounding need site verification.',fontsize=11,color=INK)
ax.text(.1,.05,'References: MikroTik netPower 16P; Raspberry Pi power supply. Not an installation wiring diagram.',fontsize=10,color=MUT)
fig.subplots_adjust(left=.025,right=.99,bottom=.03,top=.97);save(fig,'11-dc-power')

fig,axs=plt.subplots(2,2,figsize=(15,11),layout='constrained')
colors=[MUT,ACC,BLUE,ORANGE]
ax=axs[0,0]
for load,c in zip(p['scenarios']['switch_loads_w'],colors):
    rows=[s for s in r['curve'] if s['switch_load_w']==load]
    ax.plot([s['source_voltage_v'] for s in rows],[s['switch_voltage_v'] for s in rows],label=f'{load} W',c=c,lw=2)
ax.axhspan(48,57,color=ACC,alpha=.08);ax.axhline(48,c=INK,lw=.8,ls='--');ax.axhline(57,c=INK,lw=.8,ls='--');ax.axvline('REQUIRES_PRIVATE_CHARGE_UPPER_V',c=INK,lw=1,ls=':')
ax.text('REQUIRES_PRIVATE_CHARGE_LABEL_X',45,'Private charge upper limit',fontsize=9,rotation=90,va='bottom',color=INK)
ax.set(xlim=(46,59),ylim=(44,59),xlabel='Battery-branch voltage, V',ylabel='Switch input voltage, V',title='Reference feeder · conductor 60°C')
ax.legend(title='Switch load including PoE',ncol=2,fontsize=9,title_fontsize=9,loc='upper left');ax.grid(alpha=.15)
ax=axs[0,1]
for temp,c in [(25,BLUE),(60,ORANGE)]:
    rows=[s for s in r['scenarios'] if s['candidate']=='REQUIRES_PRIVATE_REFERENCE_CANDIDATE' and s['temperature_c']==temp and s['source_voltage_v']=='REQUIRES_PRIVATE_CHARGE_UPPER_V']
    ax.plot([s['switch_load_w'] for s in rows],[s['loss_w'] for s in rows],'-o',label=f'Conductor {temp} °C',c=c,lw=2)
ax.set(xlabel='House switch input load, W',ylabel='Wire-pair and connection losses, W',title='Losses at private charge upper limit');ax.set_xticks([40,80,120,160]);ax.legend(fontsize=10);ax.grid(alpha=.15)
s=next(s for s in r['scenarios'] if s['candidate']=='REQUIRES_PRIVATE_REFERENCE_CANDIDATE' and s['temperature_c']==60 and s['source_voltage_v']=='REQUIRES_PRIVATE_CHARGE_UPPER_V' and s['switch_load_w']==160)
ax.text(.04,.95,f"160 W → {s['switch_voltage_v']:.2f} V at switch\nLoss {s['loss_w']:.2f} W; current {s['current_a']:.2f} A",transform=ax.transAxes,va='top',fontsize=11,color=INK)
ax=axs[1,0]; vals=[60,90,57*1.4];labels=['2 APs × 30 W','3 APs × 30 W','8-port limit\nat 57 V']
bars=ax.bar(labels,vals,color=[ACC,ORANGE,MUT],width=.6)
for b,v in zip(bars,vals):ax.text(b.get_x()+b.get_width()/2,v+2,f'{v:g} W',ha='center')
ax.set(ylim=(0,120),ylabel='PSE output budget, W',title='The battery does not remove PoE limits')
ax.text(.5,.98,'Five APs require at least a 3 + 2 split.\n90 W > 79.8 W. This is reserved power, not measured use.',transform=ax.transAxes,ha='center',va='top',fontsize=10,color=INK);ax.grid(axis='y',alpha=.15)
ax=axs[1,1];rows=[s for s in r['energy_examples'] if s['candidate']=='REQUIRES_PRIVATE_REFERENCE_CANDIDATE'];x=range(len(rows));base=[s['switch_daily_kwh'] for s in rows];loss=[s['cable_and_connectors_daily_loss_kwh'] for s in rows]
ax.bar(x,base,color=ACC,label='Switch including PoE');ax.bar(x,loss,bottom=base,color=ORANGE,label='Feeder losses')
for i,s in enumerate(rows):ax.text(i,s['battery_daily_kwh']+.08,f"{s['battery_daily_kwh']:.2f}",ha='center')
ax.set_xticks(list(x),[str(s['switch_load_w'])+' W' for s in rows]);ax.set(ylim=(0,4.8),ylabel='Daily battery use, kWh',title='House branch only · 54 V · 60°C');ax.legend(loc='upper left',fontsize=10);ax.grid(axis='y',alpha=.15)
fig.suptitle('Direct DC: low losses, but voltage range and PoE limits matter',fontsize=20,color=INK)
fig.supxlabel('Constant power is a calculation scenario, not a measurement. A 160 W load does not imply any PoE allocation is permissible.\nShed switch, Pi/Orion, routers, NAS and other house loads are excluded from daily bars.\nAll 144 scenarios, resistance and assumptions: data/power-results.json; checks: exports/power-verification.json.',fontsize=10,color=MUT)
save(fig,'12-dc-performance')
with (R/'exports/power-route-vertices.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['candidate','vertex','x_m','y_m','z_m','status'])
    for b in r['baselines']:
        for i,xyz in enumerate(b['route_xyz']):w.writerow([b['candidate'],i,*xyz,'Provisional battery anchor and power corridor; not an approved shared conduit'])
print('Rendered DC architecture, performance and 3D feeder vertex export.')
