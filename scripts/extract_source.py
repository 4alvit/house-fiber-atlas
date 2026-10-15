"""Freeze architecture only; deliberately omit HA entities, inventory and addresses."""
raise SystemExit("Historical private inputs are unavailable in this sanitized source; use the preserved private archive for reproduction.")
import json, hashlib, shutil, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT.parent/'REQUIRES_PRIVATE_SOURCE_DIRECTORY'
d=json.loads((SRC/'model-data.json').read_text())
cal=d['calibration']
def interp(v, aa):
 a,b=aa[0:2]
 for a,b in zip(aa,aa[1:]):
  if v<=b[0]:break
 return a[1]+(v-a[0])*(b[1]-a[1])/(b[0]-a[0])
def xy(p):return [interp(p[0],cal['x_anchors']),interp(p[1],cal['z_anchors'])]
names='REQUIRES_PRIVATE_ROOM_LABELS'
rooms=[{'id':r['id'],'name':names[r['id']],'polygon':[xy(p) for p in r['polygon']],'label':xy(r['label'])} for r in d['rooms']]
outline_px='REQUIRES_PRIVATE_OUTLINE_COORDINATES'
openings=[{**o,'rect_m':xy(o['rect'][:2])+xy(o['rect'][2:])} for o in d['openings']]
snapshot={'frame':'X right, Z down original plan, Y up; metres; not geographic north','ceiling_m':'REQUIRES_PRIVATE_CEILING_HEIGHT','rooms':rooms,'openings':openings,'attic_footprint':[xy(p) for p in outline_px],'attic_footprint_status':'Assumed connected attic above traced exterior outline; roof and obstacles unmeasured','yard':d['site_context']['yard'],'calibration':cal}
(ROOT/'source/architecture.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')
shutil.copy2(SRC/'source-plan.png',ROOT/'source/source-plan.png')
provenance={'source_project':'REQUIRES_PRIVATE_SOURCE_PROJECT','source_chat':'REQUIRES_PRIVATE_SOURCE_CONVERSATION','source_chat_id':'REQUIRES_PRIVATE_SOURCE_CONVERSATION_ID','source_commit':subprocess.check_output(['git','-C',str(SRC),'rev-parse','HEAD'],text=True).strip(),'source_model_sha256':hashlib.sha256((SRC/'model-data.json').read_bytes()).hexdigest(),'study_date_local':'2026-10-14','study_timezone':'America/Los_Angeles','status':'Design study; not measured construction/as-built survey','extracted_fields':'Architecture, calibration and yard only; no HA entities or runtime data'}
(ROOT/'source/provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
