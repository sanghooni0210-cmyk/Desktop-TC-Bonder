"""Rev E conceptual front Cartesian loader, mm. Retains all 86 Rev D solid shapes.
No new collision, accuracy, safety or timing validation. Loader poses are nominal.
"""
from build_cad import *
import numpy as np, base64, shutil
COL.update({'loader':(.18,.55,.64),'loader2':(.36,.66,.72),'jaw':(.85,.67,.24)})
GROUPS['L']='Automatic Cartesian loading module'
# X rail and carrier; independent bench support, x = grip x - 30.
add('L01','X axis base and rail','L',box(50,-150,0,400,34,18),'Al / COTS','400 x 34 x 18 envelope','loader')
add('L02','X carriage','L',cb(220,-133,18,40,32,18),'COTS','40 x 32 x 18','loader2')
add('L03','Z mast','L',cb(220,-133,36,20,20,268),'Al / COTS','20 x 20 x 268 envelope','loader')
add('L04','Z carriage','L',cut(cb(220,-133,192,28,28,24),cb(220,-133,192,20.4,20.4,24)),'COTS','28 x 28 x 24; 20.4 square opening','loader2')
add('L05','Y drive adapter','L',box(234,-145,196,4,24,14),'Al','4 x 24 x 14','steel')
# Five translating nested members, 78 length each. 290 total extension, 58/stage.
for i in range(6):
 w=34-5*i; h=28-5*i; s=cb(250,-111,205-h/2,w,78,h)
 if i<5:s=cut(s,cb(250,-111,205-(h-2)/2,w-2,78,h-2))
 add(f'L{6+i:02d}',('Y fixed housing' if i==0 else f'Y telescopic member {i}'),'L',s,'Al / COTS',f'{w} x 78 x {h}; '+('1 mm wall' if i<5 else 'solid envelope'),'loader' if i%2==0 else 'loader2')
# Wrist at Y=gripY-42, thin fingers reach sample edges, bridge behind chuck.
add('L12','Gripper cross-slide body','L',cb(250,-72,206,70,8,8),'Al / COTS','70 x 8 x 8; symmetric jaw motion','loader2')
for suffix,sgn in [('_L',-1),('_R',1)]:
 x=250+sgn*25.5
 finger=cb(x,-47,209.6,3,50,.8).fuse(cb(x,-72,206,6,8,4)).clean()
 add('L13','Edge gripper jaw','L',finger,'Steel / soft tip TBD','3 x 50 x 0.8 finger; 6 x 8 x 4 root','jaw',suffix=suffix)
# Two independent feed trays. Flat seats keep the edge accessible.
for k,x,w,d in [('sub',120,62,54),('die',380,44,48)]:
 add('L14' if k=='sub' else 'L16',('Substrate' if k=='sub' else 'Die')+' tray stand','L',cb(x,-30,0,w,d,96),'Al profile envelope',f'{w} x {d} x 96','dark')
 add('L15' if k=='sub' else 'L17',('Substrate' if k=='sub' else 'Die')+' supply tray','L',cb(x,-30,96,w,d,3),'ESD tray TBD',f'{w} x {d} x 3; flat seat Z99','loader')
# Mounts / actuators are COTS envelopes, not detailed drive internals.
add('L18','X motor envelope','L',box(450,-150,0,30,34,32),'COTS','30 x 34 x 32','dark')
add('L19','Z motor envelope','L',cb(220,-133,304,26,26,34),'COTS','26 x 26 x 34','dark')
L=names('L'); ALL_E=list(P); CORE=[k for k in ALL_E if k not in L];
PARK=[250,-30,210]; SUB=[120,-30,100]; DIE=[380,-30,99.5]; ST=[250,260,190]; DT=[250,260,271.5]
# Frame coordinates g=(X,Y,Z) at workpiece center. jaw span based on specimen width.
def moves(g=PARK,width=38,opening=5):
 x,y,z=g; dx=x-250; dz=z-210; ext=y+30; out={k:(0,0,0) for k in L}
 for k in ['L02','L03','L19']:out[k]=(dx,0,0)
 for k in ['L04','L05']:out[k]=(dx,0,dz)
 for i in range(6):out[f'L{6+i:02d}']=(dx,ext*i/5,dz)
 out['L12']=(dx,ext,dz)
 for suffix,s in [('_L',-1),('_R',1)]:out['L13'+suffix]=(dx+s*(width/2+1.5+opening-25.5),ext,dz)
 return out
# CAD home is pre-loading: samples in trays. For bonding use original H/S geometry.
def loader_pose(g=PARK,width=38,opening=5,sub=SUB,die=DIE,base=None):
 out=dict(P if base is None else base)
 for k,v in moves(g,width,opening).items():out[k]=P[k].translate(v)
 if sub is not None:out['S10']=P['S10'].translate(tuple(np.array(sub)-ST))
 if die is not None:out['H10']=P['H10'].translate(tuple(np.array(die)-DT))
 return out
READY=loader_pose(); LOADED=loader_pose(sub=ST,die=DT)
SUBLOAD=loader_pose(ST,38,0,ST,DIE); DIELOAD=loader_pose(DT,10,0,ST,DT)
# Access view hides front door/handle/hinge only as visual cutaway, not a validated door mechanism.
ACCESS=[k for k in ALL_E if M[k]['id'] not in ['E12','E13','E14']]
INSIDE=[k for k in ALL_E if k in L or k in INTERNAL or M[k]['id'] in ['E01','E02','E05']]
OFF={k:(0,0,0) for k in L}
for k in L:
 i=int(k[1:3]);
 if 6<=i<=11:OFF[k]=(0,42*(i-6),35*(i-6))
 elif i in (12,13):OFF[k]=(0,290,210) if i==12 else ((-22 if k.endswith('L') else 22),325,220)
 elif i==2:OFF[k]=(0,0,30)
 elif i==3:OFF[k]=(0,0,60)
 elif i==4:OFF[k]=(-55,0,30)
 elif i==5:OFF[k]=(-25,0,85)
 elif i==19:OFF[k]=(0,0,100)
 elif i in (15,17):OFF[k]=(0,0,25)
EXP=shapes_for(L,OFF)
ALL_EXP=shapes_for(CORE,{k:OFF_ALL[M[k]['group']] for k in CORE});ALL_EXP.update({k:s.translate((0,-700,0)) for k,s in EXP.items()})
def write_mesh():
 rows=[]
 for k in L:
  s=P[k];vs,fs=s.tessellate(.2,.15);a=np.array([(v.x,v.y,v.z) for v in vs]);tri=a[np.array(fs)];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n/=np.maximum(1e-12,np.linalg.norm(n,axis=1)[:,None]);ar=np.concatenate([tri.reshape(-1,3),np.repeat(n,3,axis=0)],axis=1).astype('<f4');col=list(COL[M[k]['color']]);rows.append(dict(id=k,count=len(ar),rgba=col+[1],data=base64.b64encode(ar.tobytes()).decode()))
 (ROOT/'HMI/source/loader_mesh.js').write_text('window.CAD_MESH.push(...'+json.dumps(rows,separators=(',',':'))+');\n')
if __name__=='__main__':
 for ns,fn,sh in [(ALL_E,'TC_Bonder_RevE_full',READY),(ALL_E,'TC_Bonder_RevE_loaded',LOADED),(INSIDE,'TC_Bonder_RevE_internal',READY),(ACCESS,'TC_Bonder_RevE_substrate_loading',SUBLOAD),(ACCESS,'TC_Bonder_RevE_die_handoff',DIELOAD),(INSIDE,'TC_Bonder_RevE_alignment',loader_pose(sub=None,die=None,base=pose(v=105))),(INSIDE,'TC_Bonder_RevE_bonding',loader_pose(sub=None,die=None,base=pose(z=80))),(ALL_E,'TC_Bonder_RevE_exploded',ALL_EXP),(L,'L_module',P),(L,'L_exploded',EXP)]:
  export(ns,CAD/(fn+'.step'),base=sh);print(fn,flush=True)
 for k in L:cq.exporters.export(P[k],str(CAD/(k+'_'+M[k]['name'].replace(' ','_')+'.step')))
 for filename,keys in [('BOM.csv',ALL_E),('Loader_BOM.csv',L)]:
  with open(DOC/filename,'w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(['ID','Module','Part','Quantity','Material','Nominal specification (mm)','Basis (R retained/P proposed)']);seen=set()
   for k in keys:
    m=M[k];i=m['id'];
    if i in seen:continue
    seen.add(i);w.writerow([i,GROUPS[m['group']],m['name'],sum(M[j]['id']==i for j in keys),m['material'],m['spec'],'P (loader)' if k in L else m['basis']+'; Rev D retained'])
 b=cq.Compound.makeCompound(list(READY.values())).BoundingBox();imp=cq.importers.importStep(str(CAD/'TC_Bonder_RevE_full.step')).val();ib=imp.BoundingBox()
 check={'units':'mm','core_solids':len(CORE),'loader_solids':len(L),'total_solids':len(ALL_E),'bom_types':len(set(m['id'] for m in M.values())),'valid_individual_solids':all(s.isValid() and len(s.Solids())==1 for s in P.values()),'step_roundtrip_solids':len(imp.Solids()),'bbox_mm':[b.xlen,b.ylen,b.zlen],'roundtrip_bbox_mm':[ib.xlen,ib.ylen,ib.zlen],'loader_nominal_travel_mm':{'X_working':260,'Y':290,'Z_working':172},'scope':'B-rep validity, count and bounding box only. No collision, precision, timing or new interlock validation.'}
 (DOC/'geometry_check.json').write_text(json.dumps(check,indent=2));print(check,flush=True);write_mesh()
