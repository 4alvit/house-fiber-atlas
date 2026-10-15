"""Direct potable preheat concept, deliberately not a valve/installation detail."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle


ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/'data/thermal-layout.json').read_text())
assert DATA['circuit_type'] == 'direct_potable_mains_preheat'
INK, MUTED, COLD, WARM = '#233d45', '#657780', '#167aab', '#b56c29'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none',
                     'svg.hashsalt':'direct-potable-preheat-30'})
fig, ax = plt.subplots(figsize=(20,11), facecolor='#fafaf6')
ax.set(xlim=(0,22), ylim=(0,11));ax.axis('off')
fig.subplots_adjust(left=.025,right=.985,top=.96,bottom=.025)


def box(x, y, w, h, title, body, color=INK, face='#ffffff', fontsize=10.8):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=0.08',
                               facecolor=face,edgecolor=color,lw=1.4,zorder=3))
    ax.text(x+w/2,y+h-.22,title,ha='center',va='top',fontsize=12,weight='bold',color=color,zorder=4)
    ax.text(x+w/2,y+h-.66,body,ha='center',va='top',fontsize=fontsize,linespacing=1.5,color=INK,zorder=4)


def pipe(points, color, dashed=False, arrow=True):
    xs, ys=zip(*points)
    ax.plot(xs,ys,c=color,lw=2,ls='--' if dashed else '-',zorder=2)
    if arrow:
        ax.annotate('',xy=points[-1],xytext=points[-2],
                    arrowprops=dict(arrowstyle='-|>',lw=2,color=color,mutation_scale=14),zorder=2)


ax.text(.2,10.6,'30 · Direct potable-water preheat',fontsize=25,weight='bold',color=INK,va='top')
ax.text(.2,10.07,'MAINS PRESSURE · WATER FLOWS ON DEMAND · CONCEPT ONLY, NOT A VALVE OR INSTALLATION DRAWING',
        fontsize=11.5,color=MUTED,va='top')

# Distinct inlet/outlet headers prevent the schematic from suggesting a short
# circuit merely because both headers share the same plan reference M.
ax.add_patch(Rectangle((5.8,4.35),4.4,4.4,facecolor='#f0f3e9',edgecolor='#b7c1b5',lw=1))
ax.text(8,8.48,'ATTIC · TWO PARALLEL BRANCHES',ha='center',fontsize=11,weight='bold',color=INK)
box(.25,5.85,2.25,1.55,'POTABLE MAINS','Existing cold service\nTakeoff location unverified',COLD,fontsize=10.4)
box(3.1,5.85,2.0,1.55,'UP-RISER',f"Cold potable water\n≈ {DATA['common_one_way_geometry_m']:.2f} m",COLD)
box(6.3,6.9,3.35,1.13,'BRANCH A · 50 m','Potable-rated attic PEX',WARM,fontsize=10.6)
box(6.3,4.82,3.35,1.13,'BRANCH B · 50 m','Potable-rated attic PEX',WARM,fontsize=10.6)
box(10.85,5.85,2.2,1.55,'DOWN-RISER',f"Preheated potable water\n≈ {DATA['common_one_way_geometry_m']:.2f} m",WARM,fontsize=10.4)
box(13.65,5.6,3.5,2.05,'UNRESOLVED DETAIL',
    'Preheat / cold-bypass selection\nInlet temperature protection\nRheem connection requirements\nNo valve arrangement or setpoint',WARM,face='#fff5e8',fontsize=10.2)
box(17.85,5.65,3.65,2.05,'ORIGINAL RHEEM',
    'ORIGINAL COLD INLET\nSame inlet also supplies the\nexisting HydroBoost mixer',INK,face='#edf3f4',fontsize=11)

pipe([(2.5,6.6),(3.1,6.6)],COLD)
pipe([(5.1,6.6),(5.95,6.6),(5.95,7.47),(6.3,7.47)],COLD)
pipe([(5.95,6.6),(5.95,5.38),(6.3,5.38)],COLD)
pipe([(9.65,7.47),(10.45,7.47),(10.45,6.6)],WARM,arrow=False)
pipe([(9.65,5.38),(10.45,5.38),(10.45,6.6)],WARM,arrow=False)
pipe([(10.45,6.6),(10.85,6.6)],WARM)
pipe([(13.05,6.6),(13.65,6.6)],WARM)
pipe([(17.15,6.6),(17.85,6.6)],WARM)
ax.text(5.86,4.51,'Inlet header',fontsize=9,color=COLD,ha='left')
ax.text(10.35,4.51,'Outlet header',fontsize=9,color=WARM,ha='right')

# The bypass only enters an explicitly unresolved functional selection box.
# There are deliberately no valve symbols, trapped volumes or check-valve claims.
pipe([(1.4,5.85),(1.4,3.58),(15.4,3.58),(15.4,5.6)],COLD,dashed=True)
ax.text(7.9,3.85,'COLD SERVICE-BYPASS · FUNCTIONAL PATH ONLY',ha='center',fontsize=11,weight='bold',color=COLD)
ax.text(7.9,3.13,'Bypassed wet attic pipe cannot remain an abandoned warm dead leg.\n'
        'A complete operating, stagnation and pressure-protection detail is still required.',
        ha='center',va='top',fontsize=11,color=WARM,linespacing=1.5)

# The T&P path is shown separately, never connected to either attic header.
pipe([(19.65,5.65),(19.65,4.45),(21.55,4.45)],MUTED)
ax.text(19.65,4.05,'EXISTING T&P\nSeparate relief discharge\nNot a collector connection',
        ha='center',va='top',fontsize=10.8,color=MUTED,linespacing=1.5)

ax.text(.4,2.0,'GEOMETRY ONLY',fontsize=12,weight='bold',color=INK)
ax.text(.4,1.6,'100 m across two branches + 19.75 m common up/down pipe.\n'
        'Candidate partition riser near the clock; cavity unverified.\n'
        'Pipe diameter, pressure loss and final connection lengths remain to be designed.',
        fontsize=10.8,va='top',color=MUTED,linespacing=1.5)
ax.text(12.0,2.0,'NOT AN INSTALLATION RELEASE',fontsize=12,weight='bold',color=WARM)
ax.text(12.0,1.6,'Resolve permitted Rheem inlet conditions, potable-water hygiene,\n'
        'stagnation, thermal expansion, freeze/leak protection and bypass operation.\n'
        'Do not infer a safe temperature limit from this schematic.',
        fontsize=10.8,va='top',color=MUTED,linespacing=1.5)
ax.text(.4,.32,'The drawing conveys flow intent only. Neither tee positions nor symbols specify buildable fittings, isolation valves or safety controls.',
        fontsize=10.4,color=MUTED)

out=ROOT/'thermal-figures';out.mkdir(exist_ok=True)
for extension in ['svg','png']:
    fig.savefig(out/f'30-direct-potable-preheat.{extension}',dpi=165,
                facecolor=fig.get_facecolor(),metadata={'Date':None} if extension=='svg' else None)
plt.close(fig)
p=out/'30-direct-potable-preheat.svg'
p.write_text('\n'.join(line.rstrip() for line in p.read_text().splitlines())+'\n')
print('Figure 30 generated: direct potable preheat, conceptual cold bypass, separate existing T&P.')
