"""B-rep boolean checks at discrete motion positions; not a continuous swept-volume analysis."""
from build_cad import *
from itertools import combinations
from math import ceil

def translated(n,axis,delta):
 m=meta[n]['group'];return P[n].translate((delta,0,0)) if axis=='vision' and m=='Vision moving' else P[n].translate((0,0,-delta)) if axis=='Z' and (m in ('Head','Z moving') or n=='H09_Die') else P[n]
def overlap(a,b):
 u,v=a.BoundingBox(),b.BoundingBox()
 if all(min(getattr(u,k+'max'),getattr(v,k+'max'))-max(getattr(u,k+'min'),getattr(v,k+'min'))>1e-5 for k in 'xyz'):
  return a.intersect(b).Volume()
 return 0

def check(axis,delta,only_moving=False):
 names=list(P);q={n:translated(n,axis,delta) for n in names};moving=[n for n in names if (axis=='vision' and meta[n]['group']=='Vision moving') or (axis=='Z' and (meta[n]['group'] in ('Head','Z moving') or n=='H09_Die'))];pairs=combinations(names,2) if not only_moving else ((a,b) for a in moving for b in names if b not in moving)
 out=[]
 for a,b in pairs:
  v=overlap(q[a],q[b]);
  if v>0.0001:out.append([a,b,round(v,6)])
 return out
if __name__=='__main__':
 samples=[]
 for axis,positions in [('vision',list(range(0,141,5))),('Z',list(range(0,56,5))+[57])]:
  for d in positions:samples.append({'axis':axis,'displacement_mm':d,'overlaps':check(axis,d,True)})
 checks={'threshold_mm3':0.0001,'method':'pairwise B-rep boolean intersections after AABB filtering; home, alignment and bonding poses plus 5 mm motion sampling. No tolerances, cables, deformation, moving XY/theta, or continuous path validation.','overlaps':{'home':check('vision',0),'align':check('vision',140),'bond':check('Z',57)},'sampled_motion':samples}
 sh=cq.importers.importStep(str(CAD/'TC_Bonder_RevC_full.step')).val();bb=sh.BoundingBox();checks['STEP_import']={'solid_count':len(sh.Solids()),'all_valid':all(x.isValid() for x in sh.Solids()),'bounding_box_mm':[round(bb.xlen,5),round(bb.ylen,5),round(bb.zlen,5)]}
 (DOC/'pose_interference_check.json').write_text(json.dumps(checks,indent=2));print('Imported',checks['STEP_import']);print('Pose intersections',checks['overlaps']);print('Sample positions',len(samples),'with overlaps',len([x for x in samples if x['overlaps']]))
