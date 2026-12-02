"""Rev D educational TC bonder. All dimensions mm; independent B-rep components.
COTS internals, threaded features and flexible services are simplified/omitted.
"""
from pathlib import Path
import cadquery as cq
import csv,json,math
ROOT=Path(__file__).resolve().parents[1]; CAD=ROOT/'cad'; DOC=ROOT/'documentation'
for d in (CAD,DOC):d.mkdir(exist_ok=True)
P={}; M={}; X,Y=250,260
COL={'al':(.68,.73,.78),'frame':(.23,.43,.49),'steel':(.70,.74,.79),'dark':(.18,.22,.28),'cu':(.85,.43,.20),'ceramic':(.94,.88,.70),'blue':(.17,.46,.70),'vision':(.39,.32,.58),'green':(.20,.55,.36),'glass':(.60,.82,.92,.19),'red':(.83,.15,.13),'black':(.08,.10,.12)}
def box(x,y,z,w,d,h):return cq.Solid.makeBox(w,d,h,cq.Vector(x,y,z))
def cb(x,y,z,w,d,h):return box(x-w/2,y-d/2,z,w,d,h)
def cyl(x,y,z,d,h,axis=(0,0,1)):return cq.Solid.makeCylinder(d/2,h,cq.Vector(x,y,z),cq.Vector(*axis))
def cut(s,*holes):
 for h in holes:s=s.cut(h)
 return s
def add(id,name,g,s,mat,spec,col='steel',basis='P',suffix=''):
 k=id+suffix;assert s.isValid() and len(s.Solids())==1,k
 P[k]=s;M[k]=dict(id=id,name=name,group=g,material=mat,spec=spec,color=col,basis=basis);return k
# Outer base and safety enclosure. Footprint includes controls and guards.
for i,(x,y) in enumerate([(25,25),(475,25),(25,425),(475,425)],1):add('E01','Leveling foot','E',cyl(x,y,0,32,12),'Rubber/steel','D32 x 12','black',suffix=f'_{i}')
# hollow equipment bay, panel boundaries separated
add('E02','Bay floor','E',box(0,0,12,500,450,4),'Al 6061','500 x 450 x 4','al')
for i,x in enumerate((0,496)):add('E03','Bay side panel','E',box(x,0,16,4,450,60),'Al sheet','4 x 450 x 60','al',suffix=f'_{i}')
for i,y in enumerate((0,446)):add('E04','Bay end panel','E',box(4,y,16,492,4,60),'Al sheet','492 x 4 x 60','al',suffix=f'_{i}')
add('E05','Bay top deck','E',box(0,0,76,500,450,4),'Al 6061','500 x 450 x 4','al')
for i,(x,y) in enumerate([(0,0),(470,0),(0,420),(470,420)]):add('E06','Enclosure upright','E',box(x,y,80,30,30,440),'Al profile','30 x 30 x 440 envelope','al',suffix=f'_{i}')
for i,y in enumerate((0,420)):add('E07','Roof crossbar X','E',box(0,y,520,500,30,20),'Al profile','500 x 30 x 20 envelope','al',suffix=f'_{i}')
for i,x in enumerate((0,470)):add('E08','Roof crossbar Y','E',box(x,30,520,30,390,20),'Al profile','30 x 390 x 20 envelope','al',suffix=f'_{i}')
# transparent walls and door, roof
for i,x in enumerate((5,490)):add('E09','Side guard','E',box(x,30,80,5,390,440),'Clear guard TBD','5 x 390 x 440; rated material TBD','glass',suffix=f'_{i}')
add('E10','Rear guard','E',box(30,440,80,440,5,440),'Clear guard TBD','440 x 5 x 440','glass')
add('E11','Roof guard','E',box(30,30,535,440,390,5),'Clear guard TBD','440 x 390 x 5','glass')
add('E12','Front access door','E',box(32,5,83,436,5,434),'Clear guard TBD','436 x 5 x 434; 2-3 edge gap','glass')
for z in (145,455):P['E06_0']=cut(P['E06_0'],box(22,0,z,8,5,30))
for i,z in enumerate((145,455)):add('E13','Door hinge envelope','E',box(22,0,z,24,5,30),'COTS','24 x 5 x 30','dark',suffix=f'_{i}')
add('E14','Door handle','E',box(441,0,270,18,5,66),'COTS','18 x 5 x 66','dark')
add('E15','Door interlock','E',box(450,12,480,16,16,25),'COTS','16 x 16 x 25','red')
# panel-mounted envelopes inside outer dimensions; base panel is cut for these
for k in ['E04_0']: P[k]=cut(P[k],box(150,0,28,170,4,34),cyl(405,0,46,22,4,(0,1,0)))
add('E16','HMI panel','E',box(150,0,28,170,8,34),'COTS','170 x 8 x 34','dark')
add('E17','E-stop','E',cyl(405,0,46,22,12,(0,1,0)),'COTS','D22 mounting envelope','red')
add('E18','Status lamp','E',cyl(455,15,540,26,10),'COTS','D26 x 10; top Z550','green')
# independent precision frame. Beam centered on force axis in X and Y.
base=box(45,80,80,410,340,20)
for x in (60,440):
 for y in (95,405):base=cut(base,cyl(x,y,80,8.5,20))
add('F01','Datum base','F',base,'Invar 36','410 x 340 x 20; 4 x D8.5','frame')
for i,x in enumerate((70,390)):
 s=box(x,230,100,40,60,310)
 add('F02','Symmetric upright','F',s,'Invar 36','40 x 60 x 310','frame',suffix=f'_{i}')
beam=box(70,215,410,360,90,45)
beam=cut(beam,cyl(X,Y,410,30,45),*[cyl(x,Y,410,16.2,18) for x in (190,310)])
add('F03','Coaxial gantry','F',beam,'Invar 36','360 x 90 x 45; D30 through, 2 x D16.2 blind x18','frame')
# Z axis: purchased linear actuator with smooth telescopic output rod, not a screw through the head.
add('Z01','Servo linear actuator','Z',cb(X,Y,455,70,70,75),'COTS','70 x 70 x 75; stroke >=80; force spec TBD','dark')
# output rod separate from body; when down it is represented by longer exposed length
add('Z02','Actuator output rod','Z',cyl(X,Y,350,20,105),'Steel/COTS','D20; exposed 105 home / 185 bond','steel')
for i,x in enumerate((190,310)):
 add('Z03','Guide shaft','Z',cyl(x,Y,254,16,174),'Hardened steel','D16 x 174; centers 120','steel',suffix=f'_{i}')
 # ring-shaped bushing housing. Clear guide with bore D16.2
 add('Z04','Linear bushing','Z',cut(cyl(x,Y,350,30,20),cyl(x,Y,350,16.2,20)),'COTS','D30 x 20; D16.2 envelope','dark',suffix=f'_{i}')
car=cut(cb(X,Y,335,164,64,15),*[cyl(x,Y,335,16.2,15) for x in (190,310)])
add('Z05','Moving crosshead','Z',car,'Steel','164 x 64 x 15; 2 x D16.2 @120','steel')
for i,z in enumerate((384,255)):add('Z06','Travel limit sensor','Z',box(338,280,z,12,14,16),'COTS','12 x 14 x 16; mount TBD','red',suffix=f'_{i}')
# upper head stack, from carriage underside Z335 to die bottom Z271
add('H01','Load cell','H',cyl(X,Y,319,42,16),'COTS','D42 x 16; 0-100 N','blue','R')
cp=cb(X,Y,307,48,48,12)
for x in (235,265):cp=cut(cp,cyl(x,236,313,5,48,(0,1,0)))
for a in (-10,10):
 for b in (-10,10):cp=cut(cp,cyl(X+a,Y+b,307,3.4,12))
add('H02','Cold plate','H',cp,'Al 6061','48 x 48 x 12; 2 x D5 passages, 4 x D3.4','blue')
for i,x in enumerate((235,265)):
 for j,(y,d) in enumerate(((236,-1),(284,1))):add('H03','Coolant port','H',cut(cyl(x,y,313,8,9,(0,d,0)),cyl(x,y,313,5,9,(0,d,0))),'COTS','D8 x 9; D5 bore; manifold external','steel',suffix=f'_{i}{j}')
mac=cb(X,Y,292,30,30,15)
for a in (-10,10):
 for b in (-10,10):mac=cut(mac,cyl(X+a,Y+b,292,3.4,15))
add('H04','Thermal break','H',mac,'MACOR','30 x 30 x 15; 4 x D3.4','ceramic')
h=cb(X,Y,280,30,30,12)
for x in (242,258):h=cut(h,cyl(x,245,286,4.1,30,(0,1,0)))
h=cut(h,cyl(250,245,283,1.6,9,(0,1,0)))
for a in (-10,10):
 for b in (-10,10):h=cut(h,cyl(X+a,Y+b,290,2.5,2))
add('H05','Low-mass heater','H',h,'Cu C110','30 x 30 x 12; 2 x D4.1 @16; TC D1.6 x9','cu')
for i,x in enumerate((242,258)):add('H06','Upper cartridge','H',cyl(x,245,286,4,30,(0,1,0)),'COTS','D4 x 30; 100 W each candidate','steel',suffix=f'_{i}')
add('H07','Upper thermocouple','H',cyl(X,241,283,1.5,13,(0,1,0)),'COTS','D1.5 probe envelope','dark')
tool=cb(X,Y,272,24,24,8);tool=cut(tool,cyl(X,Y,272,1.5,4),cyl(X,248,276,2,12,(0,1,0)))
add('H08','Vacuum bond tool','H',tool,'Tool steel TBD','24 x 24 x 8; D1.5 vacuum + D2 lateral port','dark')
add('H09','Vacuum fitting','H',cut(cyl(X,248,276,4,7,(0,-1,0)),cyl(X,248,276,2,7,(0,-1,0))),'COTS','D4 x 7; D2 bore','steel')
add('H10','Dummy die','H',cb(X,Y,271,10,10,1),'Si dummy','10 x 10 x 1','green')
# lower heated stage. 80 mm stroke from die bottom to sample top.
sx=cut(cb(X,Y,100,180,165,20),*[cyl(X+a,Y+b,100,5.5,20) for a in (-75,75) for b in (-65,65)])
add('S01','X translation module','S',sx,'COTS','180 x 165 x 20; travel target +/-25','dark','R/P')
add('S02','Y translation module','S',cb(X,Y,120,168,154,20),'COTS','168 x 154 x 20; travel target +/-25','dark','R/P')
add('S03','Theta rotary module','S',cyl(X,Y,140,126,15),'COTS','D126 x 15; target +/-5 deg','frame','R/P')
add('S04','Stage thermal break','S',cb(X,Y,155,72,72,12),'MACOR','72 x 72 x 12','ceramic')
bh=cb(X,Y,167,65,65,14)
for x in (232,268):bh=cut(bh,cyl(x,227.5,174,6.1,65,(0,1,0)))
bh=cut(bh,cyl(X,227.5,170,2,20,(0,1,0)))
add('S05','Lower preheater','S',bh,'Al 6061','65 x 65 x 14; 2 x D6.1 @36; TC D2 x20','cu')
for i,x in enumerate((232,268)):add('S06','Lower cartridge','S',cyl(x,227.5,174,6,65,(0,1,0)),'COTS','D6 x 65; 100 W each candidate','steel',suffix=f'_{i}')
add('S07','Lower thermocouple','S',cyl(X,222.5,170,1.8,25,(0,1,0)),'COTS','D1.8 probe','dark')
ch=cb(X,Y,181,68,68,8);ch=cut(ch,cyl(X,Y,185,2,4),cyl(X,226,185,2,34,(0,1,0)))
# shallow vacuum channels (within dummy substrate footprint)
for a in (-12,12):ch=cut(ch,cb(X+a,Y,188.4,1.2,26,.6))
ch=cut(ch,cb(X,Y,188.4,26,1.2,.6))
add('S08','Vacuum chuck','S',ch,'Al 6061','68 x 68 x 8; 1.2 x 0.6 grooves, D2 feed','steel')
add('S09','Chuck vacuum port','S',cut(cyl(X,226,185,4,7,(0,-1,0)),cyl(X,226,185,2,7,(0,-1,0))),'COTS','D4 x 7; D2 bore','steel')
add('S10','Dummy substrate','S',cb(X,Y,189,38,38,2),'Dummy substrate','38 x 38 x 2','green')
# vision support, rail, dual opposing camera envelope, side camera
add('V01','Vision pedestal','V',box(112,170,100,18,28,113),'Steel','18 x 28 x 113','frame')
add('V02','Vision support beam','V',box(112,170,213,184,28,12),'Steel','184 x 28 x 12','frame')
add('V03','Linear rail','V',box(120,175,225,170,20,12),'Steel/COTS','170 x 20 x 12; travel 105','steel')
add('V04','Vision slider','V',cb(145,185,237,36,20,10),'COTS','36 x 20 x 10','vision')
add('V05','Optical cantilever','V',box(127,195,237,36,46,10),'Steel','36 x 46 x 10','steel')
add('V06','Dual optical housing','V',cb(145,Y,212,44,38,36),'COTS','44 x 38 x 36; two opposed views','vision')
for i,z in enumerate((209,248)):add('V07','Optical lens envelope','V',cyl(145,Y,z,18,3),'COTS','D18 x 3; working distance TBD','blue',suffix=f'_{i}')
# right side observer; support attaches to right upright at x390
add('V08','Side camera bracket','V',box(355,244,193,35,32,8),'Steel','35 x 32 x 8','steel')
add('V09','Side observation camera','V',box(355,247,201,35,26,26),'COTS','35 x 26 x 26; views toward -X','vision')
add('V10','Side lens','V',cyl(355,Y,214,16,7,(-1,0,0)),'COTS','D16 x 7','blue')
add('V11','Park sensor','V',box(120,158,226,12,12,12),'COTS','12 x 12 x 12; park confirmation','red')
# nominal service packaging inside hollow bay; no electrical connection implied.
for id,name,x,y,w,d,h in [('C01','Power supply',35,55,145,85,48),('C02','Motion controller',205,55,110,85,44),('C03','Safety relay',350,55,65,75,45),('C04','Vacuum unit',45,220,100,85,48),('C05','Coolant manifold',200,220,100,70,35),('C06','Heater driver',350,220,95,85,45)]:add(id,name,'C',box(x,y,16,w,d,h),'COTS',f'{w} x {d} x {h} packaging envelope','dark')
# group and exploded configurations
GROUPS={'E':'Safety enclosure','F':'Precision frame','Z':'Coaxial Z axis','H':'Upper thermal head','S':'Heated XYtheta stage','V':'Vision system','C':'Service bay'}
def names(g):return [k for k in P if M[k]['group'] in g]
ALL=list(P); INTERNAL=names('FZHSV'); MOVING=[k for k in ALL if M[k]['group']=='H' or M[k]['id'] in ('Z04','Z05')]; V_MOV=[k for k in ALL if M[k]['id'] in ('V04','V05','V06','V07')]
def pose(z=0,v=0,dx=0,dy=0,theta=0):
 out={k:s for k,s in P.items()}
 for k in MOVING:out[k]=P[k].translate((0,0,-z))
 out['Z02']=cyl(X,Y,350-z,20,105+z)
 for k in V_MOV:out[k]=P[k].translate((v,0,0))
 for k in names('S'):
  i=int(M[k]['id'][1:]);s=P[k]
  if i>=4:s=s.rotate((X,Y,0),(X,Y,1),theta)
  if i>=2:s=s.translate((dx,dy if i>=3 else 0,0))
  out[k]=s
 return out
# Overall exploded assembly separates seven functional modules in coherent axes.
# Exploded layout: enclosure left, coaxial Z/head/stage chain middle, frame and vision right.
OFF_ALL={'E':(-520,-520,0),'F':(318,318,0),'Z':(0,0,400),'H':(0,0,175),'S':(0,0,80),'V':(330,330,-410),'C':(-493,-493,-410)}
def offsets_for(g):
 o={}
 for k in names(g):
  id=M[k]['id'];i=int(id[1:]);s=P[k];b=s.BoundingBox();cx=(b.xmin+b.xmax)/2;cy=(b.ymin+b.ymax)/2
  if g=='H':
   z={1:70,2:50,3:50,4:28,5:6,6:6,7:6,8:-20,9:-20,10:-38}[i]; off=(0,0,z)
   if i==3:off=(0,(-20 if cy<Y else 20),z)
   if i in (6,7):off=(0,-42,z)
   if i==9:off=(0,-25,z)
  elif g=='S':
   z={1:0,2:22,3:44,4:68,5:92,6:92,7:92,8:120,9:120,10:145}[i];off=(0,-65 if i in (6,7,9) else 0,z)
  elif g=='Z':
   off={1:(0,0,65),2:(0,0,30),3:((-35 if cx<X else 35),0,0),4:((-35 if cx<X else 35),0,-32),5:(0,0,-62),6:(55,0,0)}[i]
  elif g=='F':off={1:(0,0,0),2:((-30 if cx<X else 30),0,40),3:(0,0,110)}[i]
  elif g=='V':off={1:(0,0,-25),2:(0,0,0),3:(0,0,20),4:(0,0,42),5:(0,0,65),6:(0,50,80),7:(0,50,110 if b.zmin>230 else 55),8:(35,0,-15),9:(70,0,22),10:(35,0,22),11:(-30,-20,20)}[i]
  elif g=='E':
   if i<=5:off=(0,0,(-55 if i==1 else (-30 if i==2 else 0 if i in (3,4) else 25)))
   elif i==6:off=((-30 if cx<250 else 30),(-30 if cy<225 else 30),30)
   elif i in (7,8):off=(0,0,100)
   elif i==11:off=(0,0,175)
   elif i==18:off=(0,0,215)
   elif i==9:off=((-135 if cx<250 else 135),0,0)
   elif i==10:off=(0,150,0)
   elif i in (12,13,14,15):off=(0,-150,0)
   elif i in (16,17):off=(0,-45,0)
   else:off=(0,0,0)
  else:off=(0,0,0)
  o[k]=off
 return o
def shapes_for(ns,offsets=None,base=None):
 base=base or P;offsets=offsets or {};return {k:base[k].translate(offsets[k]) if k in offsets else base[k] for k in ns}
def export(ns,path,offsets=None,base=None):
 a=cq.Assembly(name=path.stem)
 for k,s in shapes_for(ns,offsets,base).items():a.add(s,name=k+'_'+M[k]['name'].replace(' ','_'),color=cq.Color(*COL[M[k]['color']]))
 a.export(str(path),'STEP')
def overlaps(shapes):
 keys=list(shapes);bb={k:s.BoundingBox() for k,s in shapes.items()};out=[]
 for i,k in enumerate(keys):
  a=bb[k]
  for l in keys[i+1:]:
   b=bb[l]
   if min(a.xmax,b.xmax)-max(a.xmin,b.xmin)<1e-5 or min(a.ymax,b.ymax)-max(a.ymin,b.ymin)<1e-5 or min(a.zmax,b.zmax)-max(a.zmin,b.zmin)<1e-5:continue
   v=shapes[k].intersect(shapes[l]).Volume()
   if v>0.001:out.append([k,l,round(v,4)])
 return out
if __name__=='__main__':
 for ns,fn,off,b in [(ALL,'TC_Bonder_RevD_full',None,None),(INTERNAL,'TC_Bonder_RevD_internal',None,None),(ALL,'TC_Bonder_RevD_exploded',{k:OFF_ALL[M[k]['group']] for k in ALL},None),(INTERNAL,'TC_Bonder_RevD_alignment',None,pose(v=105)),(INTERNAL,'TC_Bonder_RevD_bonding',None,pose(z=80))]:export(ns,CAD/(fn+'.step'),off,b)
 for g in GROUPS:
  export(names(g),CAD/(g+'_module.step'));export(names(g),CAD/(g+'_exploded.step'),offsets_for(g))
 for k in ('H02','H04','H05','H08','S05','S08','Z05','F03','F01'):cq.exporters.export(P[k],str(CAD/(k+'_'+M[k]['name'].replace(' ','_')+'.step')))
 with open(DOC/'BOM.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['ID','Module','Part','Quantity','Material','Nominal specification (mm)','Basis (R retained/P proposed)']);seen=set()
  for k,m in M.items():
   if m['id'] in seen:continue
   seen.add(m['id']);w.writerow([m['id'],GROUPS[m['group']],m['name'],sum(v['id']==m['id'] for v in M.values()),m['material'],m['spec'],m['basis']])
 b=cq.Compound.makeCompound(list(P.values())).BoundingBox();tests={}
 for n,s in [('home',P),('alignment',pose(v=105)),('bonding',pose(z=80))]:tests[n]=overlaps(s)
 for v in range(0,106,15):tests[f'vision_{v}']=overlaps(pose(v=v))
 for z in range(0,81,10):tests[f'z_{z}']=overlaps(pose(z=z))
 for dx,dy,th in [(-25,-25,-5),(-25,25,5),(25,-25,5),(25,25,-5)]:tests[f'stage_{dx}_{dy}_{th}']=overlaps(pose(dx=dx,dy=dy,theta=th))
 # STEP round-trip shape count, dimensions
 imp=cq.importers.importStep(str(CAD/'TC_Bonder_RevD_full.step')).val();ib=imp.BoundingBox()
 chk={'units':'mm','solids':len(P),'valid':all(s.isValid() for s in P.values()),'bbox_mm':[b.xlen,b.ylen,b.zlen],'step_import_solids':len(imp.Solids()),'step_import_bbox_mm':[ib.xlen,ib.ylen,ib.zlen],'bond_center_mm':[X,Y],'die_home_bottom_z':271,'substrate_top_z':191,'z_stroke':80,'vision_travel':105,'positive_volume_overlaps_mm3':tests,'scope':'Rigid nominal envelopes, discrete poses only; does not verify tolerances, flex services or physical performance.'}
 (DOC/'geometry_check.json').write_text(json.dumps(chk,indent=2));print(json.dumps(chk,indent=1))
