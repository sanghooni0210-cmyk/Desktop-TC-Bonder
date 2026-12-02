from pathlib import Path
import cadquery as cq,json
D=Path(__file__).resolve().parents[1]/'data';r={}
for f in ['F_module.step','Z05_Moving_crosshead.step']:
 a=cq.importers.importStep(str(D/f)).val();r[f]={'volume_mm3':a.Volume(),'solids':len(a.Solids()),'individual_mm3':[s.Volume() for s in a.Solids()]}
(D/'cad_volume_check.json').write_text(json.dumps(r,indent=2))
