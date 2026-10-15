"""Freeze architecture only; deliberately omit HA entities, inventory and addresses."""
import json, hashlib, shutil, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT.parent/'home-floorplan-3d'
d=json.loads((SRC/'model-data.json').read_text())
cal=d['calibration']
def interp(v, aa):
 a,b=aa[0:2]
 for a,b in zip(aa,aa[1:]):
  if v<=b[0]:break
 return a[1]+(v-a[0])*(b[1]-a[1])/(b[0]-a[0])
def xy(p):return [interp(p[0],cal['x_anchors']),interp(p[1],cal['z_anchors'])]
names={'B1':'Rear bedroom','B2':'Middle bedroom','B3':'Studio','K':'Kitchen','BA1':'Small bathroom','BA2':'Bathroom','H':'Corridor','D':'Dining room','E':'Entrance','L':'Living room','DK':'Rear porch','P':'Front porch'}
rooms=[{'id':r['id'],'name':names[r['id']],'polygon':[xy(p) for p in r['polygon']],'label':xy(r['label'])} for r in d['rooms']]
outline_px=[(247,160),(538,160),(538,604),(795,604),(795,1534),(694,1534),(694,1955),(646,1955),(646,1999),(307,1999),(307,1955),(258,1955),(258,1406),(123,1406),(123,499),(247,499)]
openings=[{**o,'rect_m':xy(o['rect'][:2])+xy(o['rect'][2:])} for o in d['openings']]
snapshot={'frame':'X right, Z down original plan, Y up; metres; not geographic north','ceiling_m':2.7,'rooms':rooms,'openings':openings,'attic_footprint':[xy(p) for p in outline_px],'attic_footprint_status':'Assumed connected attic above traced exterior outline; roof and obstacles unmeasured','yard':d['site_context']['yard'],'calibration':cal}
(ROOT/'source/architecture.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')
shutil.copy2(SRC/'source-plan.png',ROOT/'source/source-plan.png')
provenance={'source_project':'home-floorplan-3d','source_chat':'HA 3d','source_chat_id':'01a0bb5e-e60e-7b52-9069-27ddfb66c2d8','source_commit':subprocess.check_output(['git','-C',str(SRC),'rev-parse','HEAD'],text=True).strip(),'source_model_sha256':hashlib.sha256((SRC/'model-data.json').read_bytes()).hexdigest(),'study_date_local':'2026-10-14','study_timezone':'America/Los_Angeles','status':'Design study; not measured construction/as-built survey','extracted_fields':'Architecture, calibration and yard only; no HA entities or runtime data'}
(ROOT/'source/provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
