from build_loader import *
from render_models import render,glb
for fn,sh,angle in [('01_full_assembly.png',READY,(1,-1,.75)),('02_internal_assembly.png',{k:READY[k] for k in INSIDE},(1,-1,.65)),('03_overall_exploded.png',ALL_EXP,(1,-1,.75)),('12_loader_module.png',{k:P[k] for k in L},(1,-1,.75)),('13_loader_exploded.png',EXP,(1,-1,.7)),('14_substrate_loading.png',{k:SUBLOAD[k] for k in INSIDE},(.8,-1,.65)),('15_die_handoff.png',{k:DIELOAD[k] for k in INSIDE},(.9,-1,.65)),('16_loaded_assembly.png',LOADED,(1,-1,.75))]:
 render(sh,fn,angle,size=(1600,1200));print(fn,flush=True)
glb(READY,'TC_Bonder_RevE_full.glb');glb(LOADED,'TC_Bonder_RevE_loaded.glb');glb(EXP,'L_exploded.glb')
