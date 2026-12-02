"""Vector A3 drawing pack and DXF sheet modelspaces; all projected geometry from STEP source solids.
DXF orthographic views use 1:1 model units; isometric views explicitly NTS.
"""
from build_cad import *
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepLib import BRepLib
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
import ezdxf, math
from ezdxf.enums import TextEntityAlignment
from functools import lru_cache
DRAW=ROOT/'drawings'; DRAW.mkdir(exist_ok=True)
PDF=DRAW/'TC_Bonder_RevC_Drawing_Pack_A3.pdf'
c=canvas.Canvas(str(PDF),pagesize=(420*mm,297*mm)); c.setTitle('Desktop TC Bonder | Rev C engineering drawings');c.setAuthor('UNIST PBL | AI-assisted design')
INK='#182A38'; DIM='#176C91'; HIDDEN='#8798A5'; TEAL='#087D80'; GREY='#566673'; PALE='#E9F0F3'; WHITE='#FFFFFF'
LAYER={'OUTLINE':7,'DIM':4,'CENTER':8,'HIDDEN':8,'TEXT':7,'BORDER':8,'NOTE':3,'ISO_NTS':8}
DIRECTIONS={'front':((0,-1,0),(1,0,0)),'right':((1,0,0),(0,1,0)),'top':((0,0,1),(1,0,0)),'iso':((1,-1,0.85),(1,1,0))}
@lru_cache(maxsize=80)
def projected(names,view,hidden=False):
 shape=compound(list(names));dr,xd=DIRECTIONS[view];alg=HLRBRep_Algo();alg.Add(shape.wrapped);alg.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*dr),gp_Dir(*xd))));alg.Update();alg.Hide();r=HLRBRep_HLRToShape(alg)
 out=[]
 for func,is_h in [(r.VCompound,False),(r.Rg1LineVCompound,False),(r.OutLineVCompound,False),(r.HCompound,True),(r.OutLineHCompound,True)]:
  if is_h and not hidden:continue
  shp=func()
  if shp.IsNull():continue
  BRepLib.BuildCurves3d_s(shp,1e-6)
  for edge in cq.Shape.cast(shp).Edges():
   if edge.Length()<0.0001:continue
   try:
    n=2 if edge.geomType()=='LINE' else max(12,min(160,int(edge.Length()/1.0)+2))
    vs=edge.sample(n)[0];pts=[(v.x,v.y) for v in vs]
    if edge.IsClosed() and math.hypot(pts[0][0]-pts[-1][0],pts[0][1]-pts[-1][1])>1e-7:pts.append(pts[0])
    out.append((pts,is_h))
   except Exception as e:print('edge skipped',e)
 return sorted(out,key=lambda item: not item[1])

class Sheet:
 def __init__(self,num,title,scale,desc):
  self.num=num;self.scale=scale;self.doc=ezdxf.new('R2010');self.doc.units=4;self.doc.header['$INSUNITS']=4;self.m=self.doc.modelspace()
  for l,col in LAYER.items():self.doc.layers.new(l,dxfattribs={'color':col})
  self.line(10,10,410,10,'BORDER');self.line(410,10,410,287,'BORDER');self.line(410,287,10,287,'BORDER');self.line(10,287,10,10,'BORDER')
  c.setFillColor(HexColor(INK));c.rect(10*mm,271*mm,400*mm,16*mm,stroke=0,fill=1)
  self.txt(15,280,'TC BONDER  /  REV C',4.1,WHITE,bold=True,dxf=False)
  self.txt(405,280,f'PBL  |  DRAWING {num:02d} / 10',3.2,WHITE,align='right',dxf=False)
  self.txt(15,264,title,5.0,INK,bold=True);self.txt(15,257,desc,2.9,GREY)
  self.line(10,251,410,251,'BORDER')
  self.line(10,28,410,28,'BORDER');self.line(278,10,278,28,'BORDER');self.line(330,10,330,28,'BORDER');self.line(367,10,367,28,'BORDER')
  self.txt(15,21,'EDUCATIONAL VIRTUAL PROTOTYPE  |  DESIGN REVIEW ONLY',3.1,INK,bold=True)
  self.txt(15,14,'R = retained explicit B2  /  S = scaled from B2 views  /  P = proposed; not released for manufacture.',2.65,GREY)
  self.txt(282,21,'DRAWING ID',2.3,GREY);self.txt(282,14,f'TCB-C-{num:02d}',3.4,INK,bold=True)
  self.txt(334,21,'SCALE / UNIT',2.3,GREY);self.txt(334,14,f'{self.scale_label} / mm',3.4,INK,bold=True)
  self.txt(371,21,'REV / SIZE',2.3,GREY);self.txt(371,14,'C / A3',3.4,INK,bold=True)
 @property
 def scale_label(self):return 'NTS' if self.scale==0 else (f'1:{round(1/self.scale)}' if self.scale<1 else f'{round(self.scale)}:1')
 @property
 def df(self):return 1/self.scale if self.scale else 1
 def line(self,x1,y1,x2,y2,layer='OUTLINE',dxf=True):self.poly([(x1,y1),(x2,y2)],layer,dxf)
 def poly(self,pts,layer='OUTLINE',dxf=True):
  col={'OUTLINE':INK,'DIM':DIM,'CENTER':HIDDEN,'HIDDEN':HIDDEN,'TEXT':INK,'BORDER':HIDDEN,'NOTE':TEAL,'ISO_NTS':INK}[layer];c.setStrokeColor(HexColor(col));c.setLineWidth((.26 if layer in ('OUTLINE','ISO_NTS') else .17)*mm);c.setDash([1.7*mm,1.1*mm] if layer in ('CENTER','HIDDEN') else [])
  path=c.beginPath();path.moveTo(pts[0][0]*mm,pts[0][1]*mm)
  for x,y in pts[1:]:path.lineTo(x*mm,y*mm)
  c.drawPath(path);c.setDash([])
  if dxf and len(pts)>=2:
   ps=[(x*self.df,y*self.df) for x,y in pts]
   if len(ps)==2:self.m.add_line(ps[0],ps[1],dxfattribs={'layer':layer})
   else:self.m.add_lwpolyline(ps,dxfattribs={'layer':layer})
 def txt(self,x,y,t,h=3,col=INK,bold=False,align='left',dxf=True,rotate=0):
  c.saveState();c.translate(x*mm,y*mm);c.rotate(rotate);c.setFont('Helvetica-Bold' if bold else 'Helvetica',h*mm);c.setFillColor(HexColor(col))
  {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](0,0,t);c.restoreState()
  if dxf:
   e=self.m.add_text(t,dxfattribs={'height':h*self.df,'layer':'TEXT','rotation':rotate});e.set_placement((x*self.df,y*self.df),align={'left':TextEntityAlignment.LEFT,'center':TextEntityAlignment.CENTER,'right':TextEntityAlignment.RIGHT}[align])
 def rect(self,x,y,w,h,l='OUTLINE'):self.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],l)
 def arrow(self,tip,other,layer='DIM'):
  x,y=tip;vx,vy=other[0]-x,other[1]-y;norm=math.hypot(vx,vy)
  if norm==0:return
  vx/=norm;vy/=norm;L=2.4;W=.65;self.poly([(x+L*vx-W*vy,y+L*vy+W*vx),(x,y),(x+L*vx+W*vy,y+L*vy-W*vx)],layer)
 def dh(self,x1,x2,y,yd,text):
  self.line(x1,y,x1,yd+(-1.5 if yd<y else 1.5),'DIM');self.line(x2,y,x2,yd+(-1.5 if yd<y else 1.5),'DIM');self.line(x1,yd,x2,yd,'DIM');self.arrow((x1,yd),(x2,yd));self.arrow((x2,yd),(x1,yd));self.txt((x1+x2)/2,yd+1.4,text,2.8,DIM,align='center')
 def dv(self,y1,y2,x,xd,text):
  self.line(x,y1,xd+(-1.5 if xd<x else 1.5),y1,'DIM');self.line(x,y2,xd+(-1.5 if xd<x else 1.5),y2,'DIM');self.line(xd,y1,xd,y2,'DIM');self.arrow((xd,y1),(xd,y2));self.arrow((xd,y2),(xd,y1));self.txt(xd-1.6,(y1+y2)/2,text,2.8,DIM,align='center',rotate=90)
 def leader(self,tip,elbow,end,text):
  self.poly([tip,elbow,end],'DIM');self.arrow(tip,elbow);self.txt(end[0]+1.4,end[1]+.6,text,2.7,DIM)
 def center(self,x,y,w=6,h=6):self.line(x-w/2,y,x+w/2,y,'CENTER');self.line(x,y-h/2,x,y+h/2,'CENTER')
 def view(self,names,view,ox,oy,s=None,hidden=False,nts=False):
  s=self.scale if s is None else s
  for ps,h in projected(tuple(names),view,hidden):self.poly([(ox+x*s,oy+y*s) for x,y in ps],'ISO_NTS' if nts else ('HIDDEN' if h else 'OUTLINE'))
  return lambda a,b:(ox+a*s,oy+b*s)
 def fit(self,names,view,x,y,w,h,nts=True):
  proj=projected(tuple(names),view,False);pts=[p for a,_ in proj for p in a];xmin=min(p[0] for p in pts);xmax=max(p[0] for p in pts);ymin=min(p[1] for p in pts);ymax=max(p[1] for p in pts);s=min(w/(xmax-xmin),h/(ymax-ymin));self.view(names,view,x-xmin*s,y-ymin*s,s,nts=nts)
 def note(self,x,y,title,lines):
  self.txt(x,y,title,3.2,TEAL,bold=True)
  for i,l in enumerate(lines):self.txt(x,y-5-i*4.6,l,2.85,GREY)
 def label(self,x,y,t):self.txt(x,y,t,3.2,INK,bold=True)
 def scale_bar(self,x,y,length):
  s=length*self.scale;self.line(x,y,x+s,y,'DIM');self.line(x,y-1.5,x,y+1.5,'DIM');self.line(x+s,y-1.5,x+s,y+1.5,'DIM');self.txt(x+s/2,y+2.5,f'{length} mm',2.5,DIM,align='center')
 def finish(self):
  self.doc.saveas(str(DRAW/f'TCB-C-{self.num:02d}.dxf'));c.showPage()

alln=list(P); bare=[n for n in P if meta[n]['group']!='Guard']; interior=[n for n in P if meta[n]['group'] not in ('Enclosure','Guard')]; frame=[n for n in P if meta[n]['group']=='Frame']; head=[n for n in P if meta[n]['group']=='Head']; zaxis=[n for n in P if meta[n]['group'] in ('Z drive','Z moving')]; stages=[n for n in P if meta[n]['group']=='Stage' or n=='S06_Substrate']; visions=[n for n in P if meta[n]['group'].startswith('Vision')]
# 01 general arrangement, coordinate system and scale
s=Sheet(1,'General arrangement | orthographic views',.2,'Nominal enclosure dimensions retained from midterm Rev B2. Guard panels omitted in projections for clarity.')
# lower baseline 129, max 244.6
for v,ox,oy,l in [('front',24,129,'FRONT  /  X-Z'),('right',157,129,'RIGHT  /  Y-Z'),('top',286,129,'TOP  /  X-Y')]:
 s.view(bare,v,ox,oy);s.label(ox,119,l)
s.dh(24,136,129,123,'560 [R]');s.dv(129,244.6,24,18,'578 [R]');s.dh(157,265,129,123,'540 [R]');s.dh(286,398,237,243,'560 [R]');s.dv(129,237,398,405,'540 [R]')
# labels below dimension line avoid overlap
s.fit(interior,'iso',23,34,102,77);s.label(24,113,'INTERNAL ISO  /  NTS')
s.note(140,107,'DESIGN DATUM & CONFIGURATION',['Origin: floor, front-left corner. +X right, +Y rear, +Z up.','Bond axis: X280 / Y337 [S]. Home tool underside Z253 [P].','Overall footprint 560 x 540 = 0.3024 m2; KPI limit 600 x 600.','3D STEP includes clear guards, door, HMI, and sensor envelopes.'])
s.note(140,76,'KEY PERFORMANCE TARGETS (NOT MEASURED)',['400 C heater ceiling; 1-50 N commanded bonding force; +/-1 um alignment.','R: retained values; S: dimension derived from scaled B2 views; P: new design assumption.','All PDF dimensions in mm; print A3 at 100% for stated scale.'])
s.scale_bar(140,39,100);s.finish()
# 02 frame: front and right at 1:4, top 1:4
s=Sheet(2,'Precision reference frame | Invar support structure',.25,'Separate precision frame from Al enclosure; revised drive mount and rear brace provide clearance for the ball screw.')
# frame projection bounding X65..495, Y164..494, Z90..502
F=s.view(frame,'front',30-65*.25,127-90*.25);R=s.view(frame,'right',166-164*.25,127-90*.25);T=s.view(frame,'top',285-65*.25,145-164*.25)
s.label(30,117,'FRONT');s.label(166,117,'RIGHT');s.label(285,136,'TOP')
x1,y1=F(65,108);x2,_=F(495,108);s.dh(x1,x2,y1,123,'430 [S]');s.dv(F(70,124)[1],F(70,432)[1],F(70,124)[0],22,'308 [S]');s.dh(F(70,502)[0],F(490,502)[0],F(70,502)[1],238,'420 [S]')
s.dh(T(65,494)[0],T(495,494)[0],T(65,494)[1],234,'430 [S]');s.dv(T(65,164)[1],T(65,494)[1],T(65,164)[0],277,'330 [S]')
s.leader(F(280,470), (100,233),(108,233),'F04 gantry')
s.note(22,105,'FRAME MEMBERS  /  NOMINAL SIZES',['F01 base: 430 x 330 x 16 [S], 4 x DIA8.5 mounting bores [P].','Hole centers from lower-left base corner: (20,20), (410,20),','(20,310), (410,310); pattern 390 x 290.','F03 columns: 40 x 46 x 308 (2 pcs) [S].','F04 gantry: 420 x 46 x 70; two DIA12.2 guide bores [S/P].'])
s.note(217,105,'REV C DESIGN CHANGES',['F05 brace: 420 x 22 x 25; Z405-430 [P].','F06 rear drive mount: 60 x 58 x 70; DIA28 bore [P].','F02 four support pads: 36 x 36 x 18 [P].','Bolted/dowel joints and stiffness validation remain TBD.','Frame envelope is not the earlier 380 x 352 2D FEA specimen.'])
s.scale_bar(22,39,100);s.finish()
# 03 head assembled and exploded representation
s=Sheet(3,'Heating head assembly | load and heat path',1,'Rev B2 stack dimensions preserved. Cold plate passages, MACOR and mounting interfaces are nominal Rev C geometry.')
# front origin and right origin mapping
F=s.view(head,'front',85-280,143-253,hidden=True);R=s.view(head,'right',208-337,143-253,hidden=True);T=s.view(head,'top',340-280,184-337,hidden=False)
s.label(50,134,'FRONT');s.label(173,134,'RIGHT');s.label(305,126,'TOP')
s.dv(143,220,51.5,44,'77 stack [R]');s.dh(85-33.5,85+33.5,192,232,'67 [R]');s.dh(85-25,85+25,152,138,'50 [R]')
s.center(85,181,80,0.01);s.line(85,138,85,224,'CENTER')
s.note(20,111,'ASSEMBLY STACK  /  BOTTOM TO TOP',['H08 bonding tool: 24 x 24 x 9 [R].','H05 Cu block: 50 x 50 x 20 [R].','H04 4 MACOR standoffs: DIA8 x 20; DIA3.4 holes [R/P].','H02 cold plate: 67 x 67 x 12; 2 x DIA5 coolant bores [R/P].','H01 load cell: DIA42 x 16; 0-100 N nominal [R].'])
s.note(217,111,'INTERFACES & THERMAL SAFETY',['4 x 200 W cartridge heaters (800 W installed target) [R].','DIA6 x 50 heater envelope; bore fit and power density TBD.','Cold plate: 4 ports, external manifold and leak test required.','MACOR mounting pattern 24 x 36; through-fastener design TBD.','Sensor mounting, head retention and vacuum pickup TBD.'])
s.scale_bar(20,38,50);s.finish()
# 04 heater block machining-oriented dimensional drawing
s=Sheet(4,'Cu heater block | detail drawing H05',2,'Modelled bores and provisional pilots; material Cu C110. Supplier fit, fastener threads and surface finish not released.')
H=['H05_Cu_heater'];F=s.view(H,'front',84-280*2,178-262*2,hidden=False);T=s.view(H,'top',84-280*2,46-(337-25)*2,hidden=True);R=s.view(H,'right',235-337*2,178-262*2,hidden=True)
s.label(34,169,'FRONT  /  Y-BORES');s.label(34,36,'TOP  /  PILOT PATTERN');s.label(185,169,'RIGHT')
s.dh(34,134,218,226,'50 [R]');s.dv(178,218,34,24,'20 [R]');s.dh(34,134,46,41,'50 [R]');s.dv(46,146,34,23,'50 [R]')
for x in (48,72,96,120):s.center(x,198,15,15)
s.dh(48,72,198,241,'12');s.dh(72,96,198,241,'12');s.dh(96,120,198,241,'12');s.leader((120,203),(140,212),(148,212),'4 x DIA6.1 [R]')
s.center(84,184,7,7);s.leader((84,184),(142,183),(151,183),'TC DIA2 x 20 [P]')
s.dh(185,285,218,226,'50 [R]');s.dv(178,218,285,296,'20 [R]')
s.dh(60,108,118,153,'24 [P]');s.dv(60,132,108,145,'36 [P]')
s.note(177,147,'HOLE COORDINATES  /  LOCAL DATUM',['Datum: front-left-bottom corner (0,0,0).','4 cartridge bores: X=7,19,31,43; Z=10; thru Y.','TC bore: X=25, Z=3; from Y=0 to 20.','Top pilots: X=13,37; Y=7,43; DIA2.5 depth 4.','Bottom pilots: X=17,33; Y=25; DIA2.5 depth 4.'])
s.note(177,108,'DFM DESIGN REVIEW',['Nominal heater envelope DIA6 x 50; bore DIA6.1 [R/P].','Do not infer cartridge fit from nominal bore diameter.','Proposed exterior linear tolerance +/-0.10 mm (review only).','Proposed contact face flatness 0.05 mm, Ra 1.6 um (TBD).','Pilot hole thread and thermal expansion allowance TBD.','Verify hole web, sensor insertion, tool fixing and 400 C materials.'])
s.scale_bar(177,40,20);s.finish()
# 05 Z mechanism; rear offset view explains correction
s=Sheet(5,'Z-axis actuation | screw, guide and moving carriage',.5,'Rear-offset screw removes interference with the load cell and hot head during full stroke. Guide bearings react the eccentric load.')
# include head for context, no other parts
zshow=zaxis+head;F=s.view(zshow,'front',90-280*.5,88-244*.5);R=s.view(zshow,'right',242-337*.5,88-244*.5)
s.label(48,79,'FRONT  /  HOME');s.label(207,79,'RIGHT  /  HOME')
s.dh(F(228,447)[0],F(332,447)[0],F(228,447)[1],245,'104 [R]');s.dh(R(337,545)[0],R(389,545)[0],R(337,545)[1],245,'52 [P]')
s.dv(F(228,244)[1],F(228,447)[1],F(228,244)[0],30,'203 guide [P]');s.dv(R(389,250)[1],R(389,478)[1],R(389,250)[0],316,'228 screw [P]')
s.leader(R(389,526),(278,229),(294,229),'Z01 servo / brake')
s.leader(R(389,357),(284,157),(300,157),'Z08 ball nut')
s.note(18,65,'MOTION & LOAD PATH',['0.2 N m candidate servo / 2 mm screw lead [R].','1-50 N target; load cell range 0-100 N [R].','Home: tool underside Z253; bonding pose Z196 [P].','Stroke 57 mm to dummy die contact; nominal reserve 3 mm.'])
s.note(216,65,'REV C OFFSET & LIMITS',['Drive axis Y389; bond axis Y337; offset 52 mm [P].','50 N x 52 mm = 2.60 N m eccentric moment on guides.','Guide moment rating, braking and dynamic sizing TBD.','Screw modeled smooth; COTS end machining and fits TBD.'])
s.finish()
# 06 stage views at 1:1? page width allows top 180 and front 180. 1:1 chosen.
s=Sheet(6,'XY-theta stage | alignment module',1,'Nominal commercial-stage envelopes; dimensions retained for X/Y/theta footprints and chuck, thicknesses estimated from B2.')
T=s.view(stages,'top',112-280,149-337);F=s.view(stages,'front',310-280,145-124);R=s.view(stages,'right',310-337,61-124)
s.label(22,56,'TOP  /  X-Y');s.label(220,135,'FRONT  /  X-Z');s.label(227,52,'RIGHT  /  Y-Z')
s.dh(22,202,231.5,240,'180 [R]');s.dv(66.5,231.5,22,15,'165 [R]');s.dh(28,196,226,234,'168 [R]');s.dv(72,226,196,207,'154 [R]')
s.center(112,149,187,174);s.leader((155,195),(170,211),(184,211),'DIA126 [R]')
s.leader((151,149),(162,158),(173,158),'78 x 78 chuck [R]')
s.dv(F(190,124)[1],F(190,193)[1],F(190,124)[0],213,'69 stack [P/S]')
s.dh(220,400,145,140,'180 [R]');s.note(222,244,'LAYER HEIGHTS  /  DATUM Z',['Riser 19 (Z124-143); X 16 (143-159).','Y 16 (159-175); theta 10 (175-185).','Chuck 8 (185-193); dummy substrate 2 (193-195).'])
s.note(22,48,'MOUNTING & ACCURACY',['4 x DIA5.5 trial mounting bores at +/-75 X, +/-65 Y.','Supplier repeatability, encoder resolution and backlash TBD.'])
s.scale_bar(225,38,50);s.finish()
# 07 vision motion and view pose geometry
s=Sheet(7,'Retractable dual vision | approach and park',.5,'Vision rail moved forward of bond axis; camera cantilever reaches bond axis. Z-axis descent is interlocked until vision park is confirmed.')
# include stage & head for meaningful context. top: scale .5, position x=83 at X83, y=150 at Y250
names=visions+stages+head
T=s.view(names,'top',25-83*.5,134-250*.5);F=s.view(names,'front',224-83*.5,130-124*.5)
s.label(25,124,'TOP  /  CAMERA PARK');s.label(224,120,'FRONT  /  CAMERA PARK')
# camera align position dashed, coordinate top rectangle bounds x258..302,y317..357
x1,y1=T(258,317);x2,y2=T(302,357);s.rect(x1,y1,x2-x1,y2-y1,'HIDDEN');s.txt(x1-3,y2+2,'ALIGN POS.',2.6,DIM)
s.dh(T(140,337)[0],T(280,337)[0],T(140,337)[1],220,'140 travel [P]');s.dv(T(140,295)[1],T(140,337)[1],T(140,295)[0],18,'42 offset [P]')
s.dh(T(102,285)[0],T(342,285)[0],T(102,285)[1],128,'240 rail [P]')
s.leader(F(140,239),(265,203),(286,203),'V07 dual camera')
s.leader(F(280,262),(346,223),(360,223),'Cu heater')
s.note(22,110,'POSITION DEFINITIONS  /  GLOBAL X-Y-Z',['Park X140; align X280; optical axis Y337 [P].','Rail envelope: 240 x 20 x 12; X102-342, Y285-305.','Rail support beam Z195-207; rail Z207-219.','Camera body 44 x 40 x 34; Z205-239; lenses Z202-242.'])
s.note(218,110,'CLEARANCE & SAFETY',['Home die underside Z252; substrate top Z195.','Nominal lens clearance: 10 mm above, 7 mm below.','Raised guide support underside Z244: 2 mm nominal gap.','Continuous motion, cable bend radius, optical working distance TBD.'])
s.scale_bar(22,39,100);s.finish()
# 08 interface drawing (schematic, not physical layout)
s=Sheet(8,'Control / electrical interface | system wiring concept',0,'Functional block diagram only. Supply voltages, connectors, wire sizes and safety-rated circuit require component selection.')
def block(x,y,w,h,title,sub):
 s.rect(x,y,w,h);s.txt(x+3,y+h-6,title,3.5,INK,bold=True)
 for i,t in enumerate(sub):s.txt(x+3,y+h-12-4.3*i,t,2.7,GREY)
def conn(a,b,label='',off=2):
 s.line(*a,*b,'DIM');s.arrow(b,a);s.txt((a[0]+b[0])/2,(a[1]+b[1])/2+off,label,2.4,DIM,align='center')
block(24,203,87,32,'HMI / simulator',['Recipe T, F, dwell; alarms','Start / stop / reset'])
block(156,195,97,40,'Motion & process controller',['Temperature PID / force loop','Vision alignment / sequence','Virtual sensor interface'])
block(305,203,88,32,'Data acquisition',['Thermocouple / load cell','Dual vision / limits'])
conn((111,219),(156,219),'commands');conn((305,219),(253,219),'feedback')
block(24,141,87,38,'Heater power stage',['4 x 200 W heaters','Isolated driver / contactor','Independent overtemp cutoff'])
block(156,141,97,38,'Z + XY-theta + vision drives',['Servo brake / motion drivers','Home & limit switches','Vision park confirmation'])
block(305,141,88,38,'Cooling subsystem',['Flow switch / temperature','Coolant supply & return','Manifold TBD'])
conn((180,195),(180,179),'drive',1);s.poly([(163,195),(163,187),(67,187),(67,179)],'DIM');s.arrow((67,179),(67,187));s.poly([(246,195),(246,187),(349,187),(349,179)],'DIM');s.arrow((349,179),(349,187))
block(24,73,369,42,'Independent hardwired safety chain  /  conceptual',['E-stop + door interlock + independent overtemperature + coolant flow + travel limits','Safety-rated logic / contactor / servo safe stop; inhibit energy and latch alarm. Reset requires safe conditions.','Software alone is not a substitute for a validated safety circuit. No mains wiring instructions or terminal allocation.'])
for xx in (67,204,349):conn((xx,115),(xx,141),'permit / cutoff')
s.note(24,60,'CONTROL SEQUENCE',['Initialize -> thermal stabilization -> vision align -> verify park -> Z approach -> force dwell -> unload/cool (recipe dependent).','A3 print: schematic NTS. Actual wiring harness, electrical component certifications and safety validation not completed.'])
s.finish()
# 09 cold plate detail, use real hidden bore lines
s=Sheet(9,'Cooling plate | detail drawing H02',2,'Parallel coolant passages and standoff mounting bores are modeled. Fluid fittings and pressure rating are not selected.')
H=['H02_Cold_plate'];F=s.view(H,'front',91-280*2,210-302*2,hidden=True);T=s.view(H,'top',91-280*2,100-337*2,hidden=True);R=s.view(H,'right',290-337*2,210-302*2,hidden=True)
s.label(24,200,'FRONT  /  COOLANT PORTS');s.label(24,29.4,'TOP  /  MOUNTING PATTERN');s.label(223,200,'RIGHT')
s.dh(24,158,234,242,'67 [R]');s.dv(210,234,24,15,'12 [R]');s.dh(45,137,222,246,'46 [P]')
s.center(45,222,12,12);s.center(137,222,12,12)
s.leader((137,227),(167,229),(179,229),'2 x DIA5 THRU [P]')
s.dh(24,158,167,175,'67 [R]');s.dv(33,167,24,15,'67 [R]')
s.dh(67,115,136,184,'24 [P]');s.dv(64,136,115,170,'36 [P]')
s.note(192,182,'MACHINING COORDINATES  /  LOCAL DATUM',['Datum: front-left-bottom corner (0,0,0).','Cooling bores DIA5: X=10.5 and 56.5; Z=6.','Both bores pass along full Y=0..67.','4 vertical mounting holes DIA3.4: X=21.5 and 45.5;','Y=15.5 and 51.5; through Z=0..12.','Two independent parallel channels; four ports.'])
s.note(192,136,'MATERIAL & INTERFACE',['Proposed Al 6061; cold plate 67 x 67 x 12.','H03 port envelope DIA9 x 12 (4 pcs).','External fittings, port threads and manifold TBD.','Pressure, leak, thermal and load-cell interface tests required.','MACOR standoffs mount to the 24 x 36 hole pattern.','Proposed plate tolerance +/-0.10 mm; verify mating faces.'])
s.scale_bar(192,40,20);s.finish()
# 10 carriage and screw arm detail, independent pieces touching at nominal interface
s=Sheet(10,'Z moving carriage | rear nut arm interface',1,'Carriage and arm are separate solids for design review. Rear screw offset prevents collision with the heater stack.')
A=['Z07_Carriage','Z07B_Nut_arm'];T=s.view(A,'top',108-280,165-337,hidden=False);F=s.view(A,'front',108-280,79-330,hidden=True);R=s.view(A,'right',291-337,79-330,hidden=True)
s.label(35,120,'TOP  /  CARRIAGE + REAR ARM');s.label(35,70,'FRONT');s.label(259,70,'RIGHT')
s.dh(35,181,133,125,'146 [S]');s.dv(133,197,35,26,'64 [S]');s.dh(56,160,165,245,'104 [R]');s.dh(86,130,235,239,'44 [P]');s.dv(197,235,130,142,'38 [P]')
s.center(56,165,16,16);s.center(160,165,16,16);s.center(108,217,16,16)
s.leader((160,171),(181,151),(188,151),'2 x DIA12.2 [P]');s.leader((108,223),(154,228),(165,228),'DIA12.2 [P]')
s.dv(165,217,108,199,'52 offset [P]');s.dv(79,94,35,26,'15 [P]');s.dh(259,361,94,103,'102 total depth [P]')
s.note(222,242,'CARRIAGE DATUM / GUIDE INTERFACES',['Carriage nominal 146 x 64 x 15.','Local guide centers: X=21 and 125, Y=32.','Arm 44 x 38 x 15; centered in X at 73.','Screw center at carriage local X=73, Y=84.','Guide holes DIA12.2; screw clearance DIA12.2.'])
s.note(222,205,'DESIGN RELEASE HOLD',['Bearing block interfaces and arm joint TBD.','Nominal clearances are not bearing fits.','Guide parallelism and arm deflection require 3D FEA.','Proposed tolerances only after COTS selection.'])
s.note(35,58,'ASSEMBLY NOTE',['Carriage carries load cell below its center; screw and nut act 52 mm aft.','Rear arm fastening, guide preload, moments and fatigue are not validated.'])
s.scale_bar(259,38,50);s.finish();c.save();print(PDF)
