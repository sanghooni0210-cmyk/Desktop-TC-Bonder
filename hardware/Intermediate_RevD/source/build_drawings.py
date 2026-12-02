"""Vector A3 drawings projected from the same B-reps as the STEP files.
DXF modelspaces carry 1:1 projection geometry (mm); exploded views are NTS layouts.
"""
from build_cad import *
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
DRAW=ROOT/'drawings'; IMG=ROOT/'images'; N=12
c=canvas.Canvas(str(DRAW/'TC_Bonder_RevD_Drawing_Pack_A3.pdf'),pagesize=(420*mm,297*mm));c.setTitle('Desktop TC Bonder Rev D | Assembly and exploded drawings')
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
 rect(9,9,402,279,stroke=LIGHT);rect(9,272,402,16,INK,INK);txt(15,279,'DESKTOP TC BONDER  /  REV D',4.1,WHITE,True);txt(405,279,f'ENGINEERING DRAWING   {n:02d} / {N:02d}',3.3,WHITE,align='right');txt(15,263,title,5,INK,True);txt(15,256,subtitle,2.8,GRAY);line([(9,251),(411,251)],LIGHT,.2)
 line([(9,27),(411,27)],LIGHT);line([(272,9),(272,27)],LIGHT);line([(329,9),(329,27)],LIGHT);line([(370,9),(370,27)],LIGHT)
 txt(15,19,'EDUCATIONAL VIRTUAL PROTOTYPE  /  NOT FOR FABRICATION',3.1,INK,True);txt(15,12,'All dimensions in mm. R = retained; P = proposed. COTS envelopes are not supplier drawings.',2.6,GRAY)
 txt(277,20,'DRAWING NUMBER',2.2,GRAY);txt(277,13,f'TCB-D-{n:02d}',3.6,INK,True);txt(334,20,'SCALE / UNIT',2.2,GRAY);txt(334,13,scale+' / mm',3.1,INK,True);txt(375,20,'REV / SIZE',2.2,GRAY);txt(375,13,'D / A3',3.4,INK,True)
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
# 01: envelope (guards omitted in projected internal view to reveal architecture)
header(1,'General arrangement / orthographic views','Third-angle-style separately labelled views. Guard panels omitted in front/right/top for internal readability; all nominal limits retained.','1:6 / NTS')
vis=[k for k in ALL if M[k]['id'] not in ('E09','E10','E11','E12')];ss=shapes_for(vis)
for view,area,label,dimspec in [('front',(22,139,92,99),'FRONT (X-Z)',('500','550')),('right',(128,139,88,99),'RIGHT (Y-Z)',('450','550')),('top',(22,39,92,83),'TOP (X-Y)',('500','450'))]:
 tr,s,bb=fit_view(ss,view,area,scale=1/6);dims(bb,*dimspec);txt(area[0],area[1]+area[3]+3,label,3.1,TEAL,True)
tr,s,bb=fit_view(shapes_for(INTERNAL),'iso',(126,40,98,83));txt(126,126,'INTERNAL ISOMETRIC / NTS',3.0,TEAL,True)
rect(239,39,165,202,'#F7FAFA','#D6E1E5');txt(245,233,'DESIGN BASIS / DATUMS',3.6,TEAL,True)
notes=[('Overall size','500 W x 450 D x 550 H'),('Bond axis','X250 / Y260, Z upward'),('Footprint','225,000 mm2; 25.6% below Rev C'),('Z travel','80; die bottom 271 -> substrate top 191'),('XY / theta travel','+/-25 mm each / +/-5 deg (targets)'),('Vision slide','X145 park -> X250 align; 105 travel'),('Head temperature','Upper 400 C / lower 200 C (targets)'),('Bonding force','1-50 N; 0-100 N load cell'),('Origin','Front-left support plane; X right, Y rear'),('Readiness','Nominal design; no fabrication release')]
for i,(a,b) in enumerate(notes):yy=223-i*17;txt(245,yy,a,3.1,INK,True);txt(245,yy-5,b,2.9,GRAY)
scale_bar(145,34,1/6,100);finish();dxf_file('TCB-D-01_GA',ss)
# 02: overall module exploded
header(2,'Overall exploded assembly / module map','Seven independently named subassemblies. Separation distances are illustrative; refer to sheet 01 for installed positions.','NTS')
all_ex=shapes_for(ALL,{k:OFF_ALL[M[k]['group']] for k in ALL});tr,s,bb=fit_view(all_ex,'iso',(32,42,187,195));balloons(centers_for(all_ex,'iso',tr,['E','F','Z','H','S','V','C']),left=19,right=231)
rect(242,41,163,200,'#F7FAFA','#D6E1E5');txt(248,233,'MODULE INDEX / ASSEMBLY ORDER',3.6,TEAL,True)
module_notes={'E':'Outer frame, guards, HMI and safety hardware.','F':'Datum base, symmetric uprights and gantry.','Z':'Direct axial actuator, guide shafts and carriage.','H':'Load cell, cooling, isolation, heater and tool.','S':'X/Y/theta stack, preheater and vacuum chuck.','V':'Retractable dual vision and side camera.','C':'Power, controller, vacuum and coolant envelopes.'}
for i,g in enumerate(['E','C','F','Z','H','S','V']):yy=221-i*22;txt(248,yy,g+'  '+GROUPS[g],3.3,INK,True);txt(248,yy-5,module_notes[g],2.9,GRAY);txt(248,yy-10,f'{len(names(g))} modeled solids | see module drawing',2.5,GRAY)
finish();dxf_file('TCB-D-02_Exploded_NTS',all_ex,('iso',),False,True)
# 03-08 + 12 module sheets (one per assembly)
mod_config={3:('E','Enclosure / safety assembly','Remove power and isolate services before any access. Guard material and hinge model TBD.'),4:('F','Precision frame / load path','Symmetric uprights and coaxial beam; FEA and fastener sizing remain open.'),5:('Z','Coaxial Z drive / guide system','Guide axes spaced 120; 80 stroke. Actuator envelope does not imply supplier availability.'),6:('H','Upper head / thermal and force stack','Stack height 64 including dummy die. Upper heater 2 x 100 W candidates; coolant ports external.'),7:('S','Heated XY-theta stage / substrate chuck','Stage stack height 91; two lower heaters and vacuum grooves. Drive internals simplified.'),8:('V','Retractable dual vision / side observation','105 slide travel. Alignment optics enter only at Z home; side camera observes bonding zone.'),12:('C','Service bay / equipment packaging','Nominal installation envelopes only. Real wiring, tube routing, heat shielding and safety rating TBD.')}
for n in (3,4,5,6,7,8):
 g,title,sub=mod_config[n];header(n,title,sub,'NTS');sh=shapes_for(names(g),offsets_for(g));tr,s,bb=fit_view(sh,'iso',(31,46,188,192));ids=list(dict.fromkeys(M[k]['id'] for k in names(g)));balloons(centers_for(sh,'iso',tr,ids),left=19,right=231,lo=47,hi=238);yy=table(g)
 if yy>49:note(244,yy-7,'ASSEMBLY NOTE',[{'F':'Load axis lies at X250, Y260.','Z':'Output rod telescopes along force axis.','H':'Coolant lines and tool vacuum are separate.','S':'Substrate top Z191; upper die home Z271.','V':'Opposed camera lens elevations: Z209 / Z251.'}.get(g,'See overall assembly and BOM.')])
 txt(19,33,'EXPLODED ISOMETRIC  /  NOT TO SCALE',2.7,GRAY,True);finish();dxf_file(f'TCB-D-{n:02d}_{g}_module',shapes_for(names(g)));dxf_file(f'TCB-D-{n:02d}_{g}_exploded_NTS',sh,('iso',),False,True)
# 09-11: part details. 3 rows, true scale. Overall dimensions + explicit hole sizes & coordinates in notes.
def detail_row(k,y,s,notes):
 m=M[k];b=P[k].BoundingBox();txt(16,y+51,m['id']+'  '+m['name'].upper(),3.3,TEAL,True);txt(404,y+51,m['material']+'  |  '+('1:1' if s==1 else '1:'+str(round(1/s))),2.8,GRAY,align='right')
 for view,area,wh in [('front',(24,y+8,103,37),(b.xlen,b.zlen)),('top',(144,y+8,103,37),(b.xlen,b.ylen)),('right',(264,y+8,66,37),(b.ylen,b.zlen))]:
  tr,sc,bb=fit_view({k:P[k]},view,area,True,s);dims(bb,*[f'{a:g}' for a in wh],space=4.5);txt(area[0],y+1,view.upper(),2.5,GRAY)
 # notes on right; keep line width constrained
 for i,t in enumerate(notes):
  for j,ln in enumerate(wrap(t,66,2.6)[:2]):txt(337,y+40-i*10-j*3.2,ln,2.6,INK)
 line([(14,y-4),(406,y-4)],LIGHT,.15)
for n,title,rows in [(9,'Upper thermal stack / component machining geometry', [('H05',1,['2 x D4.1 through Y; X=7,23; Z=6.','TC D1.6 blind 9 from front; X15 Z3.','4 x D2.5 blind 2 from top; X/Y=5,25.']),('H04',1,['4 x D3.4 thru Z; X/Y=5,25.','MACOR nominal block; edge treatment TBD.']),('H02',.5,['2 x D5 thru Y; X=9,39; Z6.','4 x D3.4 thru Z; X/Y=14,34.','External manifold; seal/pressure rating TBD.'])]),(10,'Lower stage and vacuum tool / component details',[('S05',.5,['2 x D6.1 thru Y; X=14.5,50.5; Z7.','TC D2 blind 20; X32.5 Z3.']),('S08',.5,['D2 lateral port at X34 Z4; depth34.','D2 vertical feed to groove; groove 1.2 x 0.6.','Grooves centered at X22,46; Y center34.']),('H08',1,['D1.5 axial bore depth4 from bottom.','D2 side bore depth12 at X12 Z4.','Tool retention and high-temp seal TBD.'])]),(11,'Load path and reference structure / component details',[('F01',.08333333333,['4 x D8.5 thru Z at X15,395; Y15,325.','Base reference surface flatness target TBD.']),('F03',.25,['D30 thru Z centered X180 Y45.','2 x D16.2 blind18 from underside; X120,240 Y45.','Guide mount retention TBD.']),('Z05',.25,['2 x D16.2 thru Z; X22,142; Y32.','Guide centers 120; central rod contact.'])])]:
 header(n,title,'True-size orthographic projections from B-rep; local X/Y/Z coordinates measured from each part minimum corner.','SEE VIEWS')
 for i,(k,s,ns) in enumerate(rows):detail_row(k,191-i*69,s,ns);dxf_file(k+'_Detail', {k:P[k]})
 finish()
# 12 service bay incl system packaging and schematic flow
n=12;g,title,sub=mod_config[n];header(n,title,sub,'NTS')
sh=shapes_for(names(g));tr,s,bb=fit_view(sh,'iso',(31,130,188,106));balloons(centers_for(sh,'iso',tr,[M[k]['id'] for k in sh]),left=19,right=231,lo=132,hi=237);yy=table(g)
note(244,yy-8,'CONTROL / SAFETY CONCEPT',['Independent hardwired safety chain required.','Door, E-stop, flow and overtemperature cutout.','Z descent permitted only with vision parked.','Service bay is not a certified wiring layout.'])
# functional chain diagram
for x,w,t in [(20,57,'Recipe / HMI'),(87,57,'Controller'),(154,70,'Actuators / PID')]:rect(x,94,w,16,PALE);txt(x+w/2,100,t,3,INK,True,'center')
for a,b in [(77,87),(144,154)]:line([(a,102),(b,102)],BLUE);arrow((b,102),(a,102))
rect(20,56,204,24,'#F7FAFA');txt(25,72,'FEEDBACK: load cell / thermocouples / vision / position',2.9,INK,True);txt(25,62,'SAFETY: independent interlocks and validated power isolation',2.8,GRAY);line([(189,94),(189,80)],BLUE);arrow((189,80),(189,94));line([(110,80),(110,94)],BLUE);arrow((110,94),(110,80));finish();dxf_file('TCB-D-12_Service_bay',sh)
c.save();print('PDF and DXF drawings generated')
