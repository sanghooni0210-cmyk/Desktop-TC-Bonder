"""Vector A3 drawings projected from the same B-reps as the STEP files.
DXF modelspaces carry 1:1 projection geometry (mm); exploded views are NTS layouts.
"""
from build_loader import *
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepLib import BRepLib
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
import ezdxf,numpy as np
from ezdxf.enums import TextEntityAlignment
from PIL import Image
DRAW=ROOT/'drawings'; IMG=ROOT/'images'; N=3
c=canvas.Canvas(str(DRAW/'TC_Bonder_RevE_Loader_Supplement_A3.pdf'),pagesize=(420*mm,297*mm));c.setTitle('Desktop TC Bonder Rev E | Loader and integrated assembly')
INK='#142D3A'; GRAY='#576B77'; LIGHT='#B5C3C9'; BLUE='#1E7897'; TEAL='#117A78'; PALE='#E9F1F3'; WHITE='#FFFFFF'
DIRECTIONS={'front':((0,-1,0),(1,0,0)),'right':((1,0,0),(0,1,0)),'top':((0,0,1),(1,0,0)),'iso':((1,-1,.8),(1,1,0))}
# projection paths from true geometry (hidden edges optional)
def project(shapes,view,hidden=False):
 dr,xd=DIRECTIONS[view];a=HLRBRep_Algo();a.Add(cq.Compound.makeCompound(list(shapes.values())).wrapped);a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*dr),gp_Dir(*xd))));a.Update();a.Hide();r=HLRBRep_HLRToShape(a);out=[]
 for func,h in [(r.VCompound,False),(r.Rg1LineVCompound,False),(r.OutLineVCompound,False),(r.HCompound,True),(r.OutLineHCompound,True)]:
  if h and not hidden:continue
  sp=func()
  if sp.IsNull():continue
  BRepLib.BuildCurves3d_s(sp,1e-6)
  for e in cq.Shape.cast(sp).Edges():
   if e.Length()<1e-5:continue
   vs=e.sample(2 if e.geomType()=='LINE' else max(12,min(160,int(e.Length()/1.0)+2)))[0];ps=[(v.x,v.y) for v in vs]
   if e.IsClosed() and ps[-1]!=ps[0]:ps.append(ps[0])
   out.append((ps,h))
 return sorted(out,key=lambda x:not x[1])
def point_project(v,view):
 d,x=DIRECTIONS[view];d=np.array(d)/np.linalg.norm(d);x=np.array(x)/np.linalg.norm(x);y=np.cross(d,x);return np.dot(v,x),np.dot(v,y)
def bounds(paths):
 pts=[p for pp,h in paths for p in pp];return min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)
def txt(x,y,t,size=3,col=INK,bold=False,align='left',rot=0):
 c.saveState();c.translate(x*mm,y*mm);c.rotate(rot);c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size*mm);{'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](0,0,str(t));c.restoreState()
def line(pts,col=INK,width=.22,dash=False):
 c.setStrokeColor(HexColor(col));c.setLineWidth(width*mm);c.setDash([1.5*mm,1*mm] if dash else []);p=c.beginPath();p.moveTo(pts[0][0]*mm,pts[0][1]*mm)
 for x,y in pts[1:]:p.lineTo(x*mm,y*mm)
 c.drawPath(p);c.setDash([])
def rect(x,y,w,h,fill=None,stroke=LIGHT):
 c.setStrokeColor(HexColor(stroke));c.setLineWidth(.18*mm)
 if fill:c.setFillColor(HexColor(fill))
 c.rect(x*mm,y*mm,w*mm,h*mm,fill=int(bool(fill)),stroke=1)
def arrow(tip,other):
 x,y=tip;v=np.array(other)-np.array(tip);v=v/np.linalg.norm(v);p=np.array([-v[1],v[0]]);line([tuple(np.array(tip)+2.5*v+.65*p),tip,tuple(np.array(tip)+2.5*v-.65*p)],BLUE,.22)
def dh(x1,x2,y,yd,label):
 for x in (x1,x2):line([(x,y),(x,yd+(1 if yd>y else -1))],BLUE,.16)
 line([(x1,yd),(x2,yd)],BLUE,.16);arrow((x1,yd),(x2,yd));arrow((x2,yd),(x1,yd));txt((x1+x2)/2,yd+1.4,label,2.8,BLUE,align='center')
def dv(y1,y2,x,xd,label):
 for y in (y1,y2):line([(x,y),(xd+(1 if xd>x else -1),y)],BLUE,.16)
 line([(xd,y1),(xd,y2)],BLUE,.16);arrow((xd,y1),(xd,y2));arrow((xd,y2),(xd,y1));txt(xd-1.6,(y1+y2)/2,label,2.8,BLUE,align='center',rot=90)
def leader(tip,end,label):
 line([tip,end],BLUE,.18);arrow(tip,end);txt(end[0]+1,end[1]+1,label,2.8,BLUE)
def header(n,title,subtitle,scale):
 rect(9,9,402,279,stroke=LIGHT);rect(9,272,402,16,INK,INK);txt(15,279,'DESKTOP TC BONDER  /  REV E',4.1,WHITE,True);txt(405,279,f'ENGINEERING DRAWING   {n:02d} / {N:02d}',3.3,WHITE,align='right');txt(15,263,title,5,INK,True);txt(15,256,subtitle,2.8,GRAY);line([(9,251),(411,251)],LIGHT,.2)
 line([(9,27),(411,27)],LIGHT);line([(272,9),(272,27)],LIGHT);line([(329,9),(329,27)],LIGHT);line([(370,9),(370,27)],LIGHT)
 txt(15,19,'EDUCATIONAL VIRTUAL PROTOTYPE  /  NOT FOR FABRICATION',3.1,INK,True);txt(15,12,'All dimensions in mm. R = retained; P = proposed. COTS envelopes are not supplier drawings.',2.6,GRAY)
 txt(277,20,'DRAWING NUMBER',2.2,GRAY);txt(277,13,f'TCB-E-{n:02d}',3.6,INK,True);txt(334,20,'SCALE / UNIT',2.2,GRAY);txt(334,13,scale+' / mm',3.1,INK,True);txt(375,20,'REV / SIZE',2.2,GRAY);txt(375,13,'E / A3',3.4,INK,True)
def note(x,y,title,ls):
 txt(x,y,title,3.3,TEAL,True)
 for i,s in enumerate(ls):txt(x,y-5-i*4.5,s,2.8,GRAY)
def scale_bar(x,y,s,n):
 line([(x,y),(x+n*s,y)],BLUE,.45)
 for a in (x,x+n*s):line([(a,y-1.5),(a,y+1.5)],BLUE,.35)
 txt(x+n*s/2,y+2.1,f'{n:g} mm',2.5,BLUE,align='center')
def fit_view(shapes,view,area,hidden=False,scale=None,paths=None):
 paths=paths or project(shapes,view,hidden);a,b,d,e=bounds(paths);x,y,w,h=area;s=scale or min(w/(d-a),h/(e-b));ox=x+(w-(d-a)*s)/2-a*s;oy=y+(h-(e-b)*s)/2-b*s
 for pts,hi in paths:line([(ox+u*s,oy+v*s) for u,v in pts],LIGHT if hi else INK,.15 if hi else .23,hi)
 return (lambda u,v:(ox+u*s,oy+v*s)),s,(ox+a*s,oy+b*s,ox+d*s,oy+e*s)
def dims(bb,wx,hy,space=6):
 a,b,d,e=bb;dh(a,d,b,b-space,wx);dv(b,e,a,a-space,hy)
def centers_for(shapes,view,transform,ids):
 out=[]
 for id in ids:
  keys=[k for k in shapes if M[k]['id']==id or M[k]['group']==id]
  k=keys[0];s=shapes[k];b=s.BoundingBox();p=((b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,(b.zmin+b.zmax)/2);out.append((id,*transform(*point_project(p,view))))
 return out
def balloons(items,left=19,right=222,lo=43,hi=236):
 # split on X, arrange vertically with non-overlapping labels on both sides
 for side in [0,1]:
  ls=sorted([a for a in items if (a[1]<(left+right)/2)==(side==0)],key=lambda a:a[2]);n=len(ls)
  if not n:continue
  ys=[max(lo,min(hi,a[2])) for a in ls]; gap=9
  for i in range(1,n):ys[i]=max(ys[i],ys[i-1]+gap)
  if ys[-1]>hi:
   ys[-1]=hi
   for i in range(n-2,-1,-1):ys[i]=min(ys[i],ys[i+1]-gap)
  if ys[0]<lo:ys=list(np.linspace(lo,hi,n))
  x=left if side==0 else right
  for (id,ax,ay),yy in zip(ls,ys):
   elbow=x+(8 if side==0 else -8);line([(ax,ay),(elbow,yy),(x,yy)],BLUE,.16);c.setFillColor(HexColor(BLUE));c.circle(ax*mm,ay*mm,.55*mm,stroke=0,fill=1)
   rect(x-6,yy-2.7,12,5.4,WHITE,BLUE);txt(x,yy-1.05,id,2.7,BLUE,True,'center')
def wrap(text,maxmm,size=2.65):
 out=[];cur=''
 for word in text.split():
  new=(cur+' '+word).strip()
  if cur and stringWidth(new,'Helvetica',size*mm)>maxmm*mm:out.append(cur);cur=word
  else:cur=new
 return out+[cur]
def table(g,x=242,y=241,w=163):
 ids=list(dict.fromkeys(M[k]['id'] for k in names(g)));rh=10.0 if len(ids)<=12 else 9.5
 rect(x,y-7,w,7,PALE);txt(x+2,y-4.9,'ID / QTY',2.7,TEAL,True);txt(x+24,y-4.9,'PART / MATERIAL / NOMINAL SIZE',2.7,TEAL,True);yy=y-7
 for i,id in enumerate(ids):
  k=next(k for k in P if M[k]['id']==id);m=M[k];q=sum(v['id']==id for v in M.values());
  if i%2==0:rect(x,yy-rh,w,rh,'#F5F8F9','#E3EBED')
  else:line([(x,yy-rh),(x+w,yy-rh)],'#E3EBED',.15)
  txt(x+2,yy-3.8,id,2.8,INK,True);txt(x+14,yy-3.8,f'{q}',2.65,GRAY);txt(x+24,yy-3.5,m['name']+'  |  '+m['material'],2.8,INK,True)
  for j,s in enumerate(wrap(m['spec'],w-27,2.45)[:2]):txt(x+24,yy-6.6-j*2.6,s,2.45,GRAY)
  yy-=rh
 return yy
def finish():c.showPage()
# DXF with 1:1 actual projections, no misleading paper scale. Individual view bounding dimensions.
def dxf_file(fn,shapes,views=('front','right','top'),hidden=True,nts=False):
 d=ezdxf.new('R2010');d.units=4;d.header['$INSUNITS']=4;m=d.modelspace()
 for l,col in [('OUTLINE',7),('HIDDEN',8),('LABEL',3),('DIM',4)]:d.layers.new(l,dxfattribs={'color':col})
 ox=0
 for v in views:
  pp=project(shapes,v,hidden);a,b,e,f=bounds(pp);w=e-a;h=f-b;oy=-b
  for ps,hi in pp:
   q=[(u-a+ox,t+oy) for u,t in ps]
   if len(q)>1:m.add_lwpolyline(q,dxfattribs={'layer':'HIDDEN' if hi else 'OUTLINE'})
  ts=max(2,min(6,max(w,h)/70));m.add_text(v.upper()+(' | exploded geometry, display NTS' if nts else ' | 1:1 mm'),dxfattribs={'height':ts,'layer':'LABEL'}).set_placement((ox,h+3*ts))
  if not nts:
   for (p1,p2,base,ang) in [((ox,0),(ox+w,0),(ox,-3*ts),0),((ox,0),(ox,h),(ox-3*ts,0),90)]:
    dim=m.add_linear_dim(base=base,p1=p1,p2=p2,angle=ang,dimstyle='Standard',override={'dimtxt':ts,'dimasz':ts*.8,'dimdec':2},dxfattribs={'layer':'DIM'});dim.render()
  ox+=w+max(30,10*ts)
 audit=d.audit();assert not audit.errors,fn;d.saveas(str(DRAW/(fn+'.dxf')))

header(1,'Integrated equipment / automatic loader general arrangement','Rev D bonding equipment retained; front XYZ loader and two feed trays added. Closed guard and parked robot, nominal dimensions.','SEE VIEWS')
for view,area,wh in [('front',(24,132,160,103),(500,550)),('right',(224,132,160,103),(600,550)),('top',(24,47,160,69),(500,600))]:
 tr,sc,bb=fit_view(READY,view,area,False);dims(bb,*[str(a) for a in wh]);txt(area[0],area[1]+area[3]+5,view.upper(),3,TEAL,True)
# Use actual CAD render for integrated assembly (ISO)
c.drawImage(str(IMG/'01_full_assembly.png'),236*mm,33*mm,157*mm,87*mm,preserveAspectRatio=True,anchor='c',mask='auto');txt(237,119,'ISOMETRIC / NTS',3,TEAL,True)
txt(15,35,'500 x 600 x 550 parked envelope; original bonder 500 x 450 x 550. Access and service clearance not included.',2.6,GRAY)
finish();dxf_file('TCB-E-01_Integrated_GA',READY,hidden=False)
header(2,'Automatic loading module / exploded assembly','L01-L19: X travel, Z lift, 5 translating Y members, edge gripper, die and substrate supply trays. Nominal envelopes.','NTS')
tr,s,bb=fit_view(EXP,'iso',(31,48,189,190));balloons(centers_for(EXP,'iso',tr,[f'L{i:02d}' for i in range(1,20)]),left=19,right=231,lo=46,hi=238);yy=table('L');txt(244,yy-6,'19 part types / 20 solids. Jaw is modeled twice.',2.65,TEAL,True)
txt(19,33,'EXPLODED ISOMETRIC / NOT TO SCALE',2.7,GRAY,True);finish();dxf_file('TCB-E-02_L_module',shapes_for(L));dxf_file('TCB-E-02_L_exploded_NTS',EXP,('iso',),False,True)
header(3,'Loader working positions / nominal travel','Concept poses only. Front door is hidden in cutaway, not redesigned. No collision/precision/loader safety or timing validation.','NTS')
for x,im,title,desc in [(16,'14_substrate_loading.png','A / SUBSTRATE PLACEMENT','Grip center X250 Y260 Z190; 38 mm sample.'),(210,'15_die_handoff.png','B / DIE HANDOFF','Grip center X250 Y260 Z271.5; 10 mm die.')]:
 txt(x,241,title,3.6,TEAL,True);c.drawImage(str(IMG/im),x*mm,109*mm,194*mm,125*mm,preserveAspectRatio=True,anchor='c');txt(x,102,desc,2.8,GRAY)
rect(16,38,388,56,'#F7FAFA','#D6E1E5');note(22,84,'XYZ NOMINAL WORKING RANGE',['X: 120 to 380; span 260.  Y: -30 to 260; travel 290.','Z: 99.5 to 271.5; span 172.  Park: (250, -30, 210).','Telescopic members: 78 length, 58 travel per stage, 20 overlap at max.','Supply tray top Z99; sample centers: substrate Z100, die Z99.5.'])
note(218,84,'DESIGN SCOPE',['Unchanged Rev D core geometry, thermal and control model.','Loader is a concept envelope, not a fabrication-ready actuator.','Jaw retention, door opening, guards, fastening and services remain TBD.','Loading is a visual pre-sequence; original bonding clock starts at CHECK.'])
finish();c.save();print('Rev E supplemental A3 and DXF generated')
