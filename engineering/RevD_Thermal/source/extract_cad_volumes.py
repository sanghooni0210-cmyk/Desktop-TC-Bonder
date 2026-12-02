"""Optional independent STEP volume extraction; requires CadQuery. Usage: python extract_cad_volumes.py <CAD_PACKAGE.zip>"""
import cadquery as cq,sys,zipfile,tempfile,json
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]);d={}
with tempfile.TemporaryDirectory() as p:
 for id in ['H02','H04','H05','H08','S05','S08']:
  f=next(n for n in z.namelist() if '/cad/'+id+'_' in n and n.endswith('.step'));s=cq.importers.importStep(z.extract(f,p)).val();d[id]={'volume_mm3':s.Volume(),'file':f.split('/')[-1]}
(Path(__file__).resolve().parents[1]/'data/cad_volumes.json').write_text(json.dumps(d,indent=2));print(d)
