import os,json,math,base64,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
ROOT=Path(__file__).parent
MESH=Path(os.getenv('TCB_MESH','/mnt/data/TC_Bonder_RevD_Final_HMI/source/mesh.js'))
STATES=Path(os.getenv('TCB_STATES',str(ROOT/'hmi_states.json')))
HMI=Path(os.getenv('TCB_HMI_IMAGE','/tmp/tcb_video/hmi/overview.png'))
Q=json.loads(STATES.read_text()); times=np.array([q['time'] for q in Q]); raw=MESH.read_text();mesh=json.loads(raw[raw.index('['):raw.rindex(']')+1])
W,H=1280,720; RW,RH=640,360; FPS=12; VW,VH=940,523; VY=77
# video timeline: duration, phase, camera ending (target xyz, ortho half-height, azimuth, elevation), label, caption
scenes=[
(6,'READY',(250,225,275,330,-65,20),'장비 및 공정 조건','기준 레시피를 설정합니다. 상부 300°C, 하부 150°C, 30 N, 5초.'),
(5,'LOAD_SUB_PICK',(240,35,170,240,-58,25),'기판 공급 · 픽업','저온·정지 상태에서 외부 트레이의 기판을 가장자리 그리퍼로 픽업합니다.'),
(7,'LOAD_SUB_PLACE',(250,172,193,165,-66,23),'기판 안착','기판을 하부 진공 척에 안착·흡착한 뒤 그리퍼를 후퇴시킵니다.'),
(5,'LOAD_DIE_PICK',(250,25,190,225,-57,25),'다이 공급 · 픽업','별도 다이 트레이에서 다이 한 개를 픽업합니다.'),
(7,'LOAD_DIE_PLACE',(250,170,263,150,-70,16),'다이 인계','상부 툴의 진공으로 다이를 인계하고 이송기를 장비 밖으로 복귀시킵니다.'),
(5,'CHECK+VACUUM',(250,260,235,142,-75,15),'안전 확인 · 진공 고정','이송기 후퇴, 도어 닫힘 및 진공 상태를 확인하고 공정을 시작합니다.'),
(8,'PREHEAT',(250,260,235,115,-69,18),'상·하부 예열','상부 300°C, 하부 150°C까지 독립적으로 예열합니다.'),
(5,'VISION_IN',(210,260,236,118,-78,15),'비전 진입','듀얼 비전 모듈이 접합 중심을 향해 105 mm 이동합니다.'),
(5,'ALIGN',(250,260,236,92,-83,14),'정밀 정렬','피듀셜 마크를 검출하고 XYθ 스테이지로 위치와 회전을 보정합니다.'),
(4,'VISION_OUT',(220,260,236,120,-67,17),'비전 후퇴','카메라가 대기 위치로 복귀한 뒤에만 Z축 하강을 허용합니다.'),
(5,'APPROACH',(250,260,208,70,-76,10),'Z축 하강','동축 액추에이터가 본딩 헤드를 80 mm 내려 접촉시킵니다.'),
(7,'FORCE+DWELL',(250,260,199,42,-84,9),'열압착 접합','로드셀 피드백으로 30 N에 도달하고 설정 온도에서 5초간 유지합니다.'),
(7,'COOL',(250,260,205,76,-62,20),'하중 유지 냉각','가열을 중단하고 하중을 유지한 채 해제 온도까지 냉각합니다.'),
(5,'RELEASE+RETURN',(250,260,239,132,-73,15),'하중 해제 · 복귀','하중과 상부 진공을 해제하면 다이는 기판에 남고 헤드는 복귀합니다.'),
(5,'COMPLETE',(250,245,280,260,-50,22),'가상 공정 완료','HMI에서 온도·하중 이력, 정렬 오차 및 가상 접합 품질을 확인합니다.')]
# GPU-style 3D view, dark studio grid with overhead and rim lighting.
r=vtk.vtkRenderer();r.SetBackground(.028,.049,.082);r.SetBackground2(.105,.165,.218);r.GradientBackgroundOn()
w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(RW,RH);w.SetMultiSamples(0);w.AddRenderer(r);r.AutomaticLightCreationOff()
for pos,col,intensity in [((650,-650,1050),(.91,.96,1),1.0),((-600,-150,500),(.38,.66,1),.68),((350,900,850),(.58,.87,1),.9)]:
 l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*pos);l.SetFocalPoint(250,250,230);l.SetColor(*col);l.SetIntensity(intensity);r.AddLight(l)
# grid floor
plane=vtk.vtkPlaneSource();plane.SetOrigin(-1400,-1400,-2);plane.SetPoint1(1900,-1400,-2);plane.SetPoint2(-1400,1900,-2);mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(plane.GetOutputPort());floor=vtk.vtkActor();floor.SetMapper(mp);floor.GetProperty().SetColor(.045,.078,.115);floor.GetProperty().SetAmbient(.8);floor.GetProperty().SetDiffuse(.2);r.AddActor(floor)
pts=vtk.vtkPoints();lines=vtk.vtkCellArray()
for v in range(-1400,1901,50):
 for a,b in [((v,-1400,-1),(v,1900,-1)),((-1400,v,-1),(1900,v,-1))]:
  n=pts.InsertNextPoint(*a);pts.InsertNextPoint(*b);lines.InsertNextCell(2);lines.InsertCellPoint(n);lines.InsertCellPoint(n+1)
pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetLines(lines);mp=vtk.vtkPolyDataMapper();mp.SetInputData(pd);grid=vtk.vtkActor();grid.SetMapper(mp);grid.GetProperty().SetColor(.15,.27,.36);grid.GetProperty().SetOpacity(.42);grid.GetProperty().SetAmbient(1);r.AddActor(grid)
actors={};centers={};colors={}
for p in mesh:
 a=np.frombuffer(base64.b64decode(p['data']),np.float32).reshape(-1,6);xyz=a[:,:3].copy();pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(xyz,deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts);c=vtk.vtkCellArray();c.SetData(numpy_to_vtkIdTypeArray(np.arange(0,len(a)+1,3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(np.arange(len(a),dtype=np.int64),deep=True));poly.SetPolys(c);poly.GetPointData().SetNormals(numpy_to_vtk(a[:,3:].copy(),deep=True));mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(poly);act=vtk.vtkActor();act.SetMapper(mapper);pr=act.GetProperty();col=np.array(p['rgba'][:3]);g=p['id'][0]
 if g=='F':col=.5*col+.5*np.array([.30,.48,.53])
 if max(col)<.19:col=.6*col+.4*np.array([.34,.4,.48])
 pr.SetColor(*col);pr.SetOpacity(p['rgba'][3]);pr.SetAmbient(.24);pr.SetDiffuse(.72);pr.SetSpecular(.58);pr.SetSpecularPower(42);r.AddActor(act);actors[p['id']]=act;centers[p['id']]=(xyz.min(0)+xyz.max(0))/2;colors[p['id']]=col
# Conceptual front Cartesian loader, not part of validated CAD.
robot={}
def cube(name,col):
 src=vtk.vtkCubeSource();src.SetXLength(1);src.SetYLength(1);src.SetZLength(1);mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(src.GetOutputPort());a=vtk.vtkActor();a.SetMapper(mp);a.GetProperty().SetColor(*col);a.GetProperty().SetAmbient(.27);a.GetProperty().SetDiffuse(.73);a.GetProperty().SetSpecular(.45);a.GetProperty().SetSpecularPower(32);r.AddActor(a);robot[name]=a;return a
def put(name,center,size,visible=True):
 a=robot[name];a.SetPosition(*center);a.SetScale(*size);a.SetVisibility(visible)
for n,c in [('rail',(.20,.38,.47)),('slide',(.48,.65,.72)),('mast',(.32,.53,.64)),('lift',(.48,.65,.72)),('arm',(.44,.67,.76)),('bridge',(.24,.68,.76)),('jawL',(.84,.73,.35)),('jawR',(.84,.73,.35)),('substand',(.19,.28,.36)),('diestand',(.19,.28,.36)),('subtray',(.20,.48,.57)),('dietray',(.20,.48,.57))]:cube(n,c)
for n,x,sz in [('sub',120,74),('die',380,54)]:
 put(n+'stand',(x,-68,48),(sz,64,96));put(n+'tray',(x,-68,97.5),(sz,64,3))
put('rail',(250,-134,12),(390,35,20))
# grip center positions: substrate at z=100, die z=99.5. Piece at same center while carried.
subhome=np.array([120.,-68.,100.]); diehome=np.array([380.,-68.,99.5]); subtarget=np.array([250.,260.,190.]); dietarget=np.array([250.,260.,271.5]); park=np.array([250.,-112.,210.])
def keypos(u,keys):
 for (t,a),(t2,b) in zip(keys,keys[1:]):
  if u<=t2:
   f=max(0,min(1,(u-t)/(t2-t)));f=f*f*(3-2*f);return np.array(a)*(1-f)+np.array(b)*f
 return np.array(keys[-1][1])
def load_motion(si,u):
 # approach at a safe height; retract in Y before crossing between trays.
 if si==1:
  g=keypos(u,[(0,park),(.28,[120,-112,155]),(.50,[120,-68,155]),(.72,subhome),(.85,subhome),(1,[120,-68,200])]); grabbed=u>=.82; sub=g if grabbed else subhome;die=diehome;op=0 if grabbed else 5
 elif si==2:
  g=keypos(u,[(0,[120,-68,200]),(.15,[250,-68,200]),(.60,[250,260,200]),(.72,subtarget),(.84,subtarget),(1,[250,-112,190])]);grabbed=u<.79;sub=g if grabbed else subtarget;die=diehome;op=0 if grabbed else 5
 elif si==3:
  g=keypos(u,[(0,[250,-112,190]),(.30,[380,-112,155]),(.52,[380,-68,155]),(.73,diehome),(.85,diehome),(1,[380,-68,265])]);grabbed=u>=.82;die=g if grabbed else diehome;sub=subtarget;op=0 if grabbed else 4
 else:
  g=keypos(u,[(0,[380,-68,265]),(.17,[250,-68,265]),(.62,[250,260,265]),(.72,dietarget),(.84,dietarget),(1,[250,-112,271.5])]);grabbed=u<.79;die=g if grabbed else dietarget;sub=subtarget;op=0 if grabbed else 4
 return g,sub,die,op,38 if si<3 else 10

def update_loader(si,u):
 visible=1<=si<=4
 for a in robot.values():a.SetVisibility(visible)
 if not visible:return None
 g,sub,die,op,width=load_motion(si,u);x,y,z=g;half=width/2;by=y-half-4
 put('slide',(x,-134,30),(34,30,20));put('mast',(x,-134,165),(18,18,270));put('lift',(x,-134,z),(28,25,21));put('arm',(x,(-120+by)/2,z+(.5 if si<3 else 0)),(9,max(1,by+120),1.5));put('bridge',(x,by,z),(width+14+2*op,4,1.4))
 for sign,n in [(-1,'jawL'),(1,'jawR')]:put(n,(x+sign*(half+op+1.5),y-2,z),(3,half*2+4,.8 if si>=3 else 1.6))
 return sub,die
cam=r.GetActiveCamera();cam.ParallelProjectionOn();cam.SetViewUp(0,0,1);flt=vtk.vtkWindowToImageFilter();flt.SetInput(w);flt.ReadFrontBufferOff()
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; fonts={}
def font(s,b=False):
 key=(s,b)
 if key not in fonts:fonts[key]=ImageFont.truetype(BOLD if b else FONT,s,index=1)
 return fonts[key]
def txt(d,xy,s,size=20,col='#eaf5ff',b=False,anchor=None):d.text(xy,s,font=font(size,b),fill=col,anchor=anchor,stroke_width=0)
def box(d,xy,fill=(8,19,33,225),line=(61,103,132,220),rad=8):d.rounded_rectangle(xy,radius=rad,fill=fill,outline=line,width=1)
CY='#71e2f0'; MUTE='#9db6c8'; GREEN='#7be6b2'; ORANGE='#ffb578'
def sample(ph,u):
 p=ph.split('+');sub=[q for q in Q if q['phase'] in p] if not ph.startswith('LOAD') else [Q[0]];idx=u*(len(sub)-1);i=int(idx);j=min(i+1,len(sub)-1);a,b=sub[i],sub[j];f=idx-i;q=a.copy()
 for k in ['time','top','bottom','cold','force','z','v','stageX','stageY','stageTheta','edge']:q[k]=a[k]*(1-f)+b[k]*f
 return q
def ease(u):return u*u*(3-2*u)
def label(d,pid,text,side='right'):
 key=next((k for k in actors if k[:3]==pid and actors[k].GetVisibility()),None)
 if not key:return
 pt=actors[key].GetMatrix().MultiplyPoint((*centers[key],1));r.SetWorldPoint(*pt);r.WorldToDisplay();x,y,_=r.GetDisplayPoint();x=x*VW/RW;y=VY+VH-y*VH/RH
 if not (140<x<850 and 155<y<550):return
 tw=d.textlength(text,font=font(17,True));lx=min(900-tw-22,x+85) if side=='right' else max(100+tw,x-90);ly=min(550,max(170,y-25));d.line((x,y,lx,ly),fill=CY,width=2);d.ellipse((x-3,y-3,x+3,y+3),fill=CY);box(d,(lx if side=='right' else lx-tw-20,ly-16,lx+tw+20 if side=='right' else lx,ly+16));txt(d,(lx+10 if side=='right' else lx-10,ly),text,17,CY,True,'lm' if side=='right' else 'rm')
labels={5:[('H08','진공 본딩 툴','right'),('S08','진공 척','right')],6:[('H05','상부 히터','right'),('S05','하부 히터','right')],7:[('V06','듀얼 비전','right')],8:[('S03','XYθ 보정','right')],9:[('V06','비전 후퇴','right')],10:[('H08','Z축 접근','right')],11:[('H10','접합 계면','right')],12:[('H02','수랭 냉각판','right')],13:[('H10','접합 다이','right')]}
series={k:np.array([a[k] for a in Q]) for k in ['top','bottom','force']}
# Actual HMI simulated seconds, cumulative traces only through current sample; same timestamp as HUD.
def plot(d,xy,q,keys,cols,ymax,ticks,targets):
 x0,y0,x1,y1=xy; end=350.; t=q['time']; xx=lambda t:x0+(x1-x0)*t/end; yy=lambda v:y1-(y1-y0)*min(ymax,max(0,v))/ymax
 for v in ticks:
  y=yy(v);d.line((x0,y,x1,y),fill='#263b50');txt(d,(x0-7,y),str(v),11,MUTE,False,'rm')
 for v in [0,100,200,300,350]:
  x=xx(v);d.line((x,y0,x,y1),fill='#203448');txt(d,(x,y1+6),str(v),10,MUTE,False,'mt')
 for target,col in zip(targets,cols):
  y=yy(target)
  for x in range(x0,x1,9):d.line((x,y,min(x+4,x1),y),fill=col,width=1)
 idx=np.searchsorted(times,t,side='right');indices=np.unique(np.r_[np.arange(0,idx,5,dtype=int),max(0,idx-1)])
 for key,col in zip(keys,cols):
  points=[(xx(times[i]),yy(series[key][i])) for i in indices if times[i]<=t+1e-8];points.append((xx(t),yy(q[key])))
  if len(points)>1:d.line(points,fill=col,width=3)
  x,y=points[-1];d.ellipse((x-3,y-3,x+3,y+3),fill=col)
 x=xx(t);d.line((x,y0,x,y1),fill='#e6f4ff',width=1)
# continuous camera, cut from enclosed to cutaway at start of phase 2
initial=np.array([250,225,275,470,-79,16.]); total=sum(x[0] for x in scenes);passed=0;previous=initial;start_scene=int(os.getenv('START_SCENE','0')); end_scene=int(os.getenv('END_SCENE',str(len(scenes)))); out=ROOT/f'part{start_scene}.mp4'
args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-vf','fps=24','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','-threads','1',str(out)]
proc=subprocess.Popen(args,stdin=subprocess.PIPE)
preview='--preview' in sys.argv
for si,(dur,phase,end,title,caption) in enumerate(scenes):
 start=previous; end=np.array(end,float)
 if si<start_scene:previous=end;passed+=dur;continue
 if si>=end_scene:break
 if si==1:start=np.array([250,80,210,275,-65,23.])
 if si==5:start=np.array([250,210,252,195,-69,18.])
 for k in range(dur*FPS):
  if preview and k!=dur*FPS//2:continue
  u=k/max(1,dur*FPS-1);cu=ease(u);q=sample(phase,u);cx,cy,cz,sc,az,el=start*(1-cu)+end*cu;ar,er=math.radians(az),math.radians(el);center=np.array([cx,cy,cz]);direction=np.array([math.cos(er)*math.cos(ar),math.cos(er)*math.sin(ar),math.sin(er)]);cam.SetFocalPoint(*center);cam.SetPosition(*(center+1200*direction));cam.SetParallelScale(sc);cam.SetClippingRange(300,2400)
  loaded=update_loader(si,u)
  for p in mesh:
   id=p['id'];pid=id[:3];g=pid[0];i=int(pid[1:]);a=actors[id];visible=si==0 or g in 'FZHSV';visible=visible and not (g=='V' and si in [11,12]);
   if 1<=si<=4 and pid in ['E01','E02','E05']:visible=True
   if si==0 and pid in ['H10','S10']:visible=False
   a.SetVisibility(visible)
   if not visible:continue
   # ghost frame only if close to bonding zone; retain base context when in view
   opacity=p['rgba'][3];opacity=opacity if si==0 or g!='F' or si==14 else .27
   if g=='V' and si==10:opacity*=1-ease(min(1,u*3))
   if g=='V' and si==13:opacity*=ease(min(1,u*3))
   a.GetProperty().SetOpacity(opacity)
   mv=np.zeros(3);rot=0;rod=0
   if g=='H' or pid in ['Z04','Z05']:mv[2]=-q['z']
   if pid=='Z02':rod=q['z']
   if g=='V' and i in [4,5,6,7]:mv[0]=q['v']
   if g=='S':
    if i>=2:mv[0]=q['stageX']
    if i>=3:mv[1]=q['stageY']
    if i>=4:rot=q['stageTheta']
   if loaded is not None and pid in ['H10','S10']:
    mv[:]=(loaded[1] if pid=='H10' else loaded[0])-centers[id]
   if pid=='H10' and q['dieBonded']:mv[:]=[q['stageX'],q['stageY'],-80];rot=q['stageTheta']
   a.SetOrigin(250,260,455 if rod else 0);a.SetPosition(*mv);a.SetOrientation(0,0,rot);a.SetScale(1,1,(105+rod)/105 if rod else 1)
   col=colors[id]
   if pid in ['H05','S05']:
    t=q['top'] if pid=='H05' else q['bottom'];h=max(0,min(1,(t-25)/375));col=np.array([.72+.27*h,.41-.22*h,.22-.13*h]);a.GetProperty().SetAmbient(.24+.23*h)
   a.GetProperty().SetColor(*col)
  w.Render();flt.Modified();flt.Update();img=flt.GetOutput();pix=vtk_to_numpy(img.GetPointData().GetScalars()).reshape(RH,RW,3)[::-1];im=Image.new('RGBA',(W,H),(6,14,24,255));im.paste(Image.fromarray(pix).resize((VW,VH),Image.Resampling.BILINEAR),(0,VY));o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o)
  d.rectangle((0,0,W,77),fill='#080f1b');d.line((0,77,W,77),fill='#365b73');txt(d,(24,12),'TC BONDER   /   REV. D',25,'#f2f9ff',True);txt(d,(26,43),'VIRTUAL PROCESS  •  CAD SIMULATION',13,MUTE)
  txt(d,(W-24,12),f'SIM TIME  {q["time"]:06.1f} s',23,CY,True,'ra');txt(d,(W-24,43),'로딩 개념 단계 · HMI 시계 정지' if 1<=si<=4 else 'HMI 모델 시간 / 영상 시간 압축',14,MUTE,False,'ra')
  box(d,(16,90,275,158));txt(d,(29,99),f'OBJECTIVE  {si+1:02} / {len(scenes):02}',13,CY,True);txt(d,(29,120),title,23,'#f3fbff',True)
  if 1<=si<=4:
   box(d,(16,168,249,218));txt(d,(29,177),'외부 로딩 모듈  /  설계 제안',15,'#ffcf80',True);txt(d,(29,199),'기존 CAD·HMI에는 미포함',13,MUTE)
   # 3D label positions for trays and gripper (no visual exaggeration of actual die).
   for point,name in [(subhome,'기판 트레이'),(diehome,'다이 트레이')]:
    r.SetWorldPoint(*point,1);r.WorldToDisplay();px,py,_=r.GetDisplayPoint();px=px*VW/RW;py=VY+VH-py*VH/RH
    if 30<px<860 and 240<py<555:
     d.line((px,py,px+16,py-18),fill=CY,width=2);box(d,(px+15,py-34,px+110,py-7),fill='#102232',line='#34566d');txt(d,(px+20,py-21),name,15,CY,True,'lm')
   box(d,(16,525,275,580));txt(d,(29,533),'EDGE GRIPPER  /  XYZ 이송',14,CY,True);txt(d,(29,554),'냉간 로딩 · 개방 도어 · 안전 후퇴',13,MUTE)
  if si in labels:
   for pid,n,side in labels[si]:label(d,pid,n,side)
  if si==0:
   box(d,(18,178,292,386));txt(d,(33,189),'BASELINE RECIPE',16,CY,True)
   for j,(n,v) in enumerate([('다이 / 기판','10×10 / 38×38 mm'),('상부 / 하부','300 / 150 °C'),('접합 하중 / 유지','30 N / 5 s'),('초기 XY 오차','+25 / −15 μm'),('초기 회전 오차','0.08°'),('냉각 해제 조건','상부 ≤120 / 하부 ≤110°C')]):
    y=220+j*25;txt(d,(33,y),n,12,MUTE);txt(d,(279,y),v,13,'#eef8ff',True,'ra')
  if si==8:
   box(d,(18,475,270,580));txt(d,(32,485),'VISION ALIGNMENT',14,CY,True);txt(d,(32,510),f'잔여 오차  {q["edge"]:.3f} μm',21,'#eaf5ff',True);txt(d,(32,550),'시뮬레이션 기준 · 실측 아님',12,MUTE)
  # right telemetry dedicated pane; never overlaps 3D scene
  d.rectangle((940,77,W,600),fill='#091727');d.line((940,77,940,600),fill='#34566d',width=2)
  txt(d,(955,88),'HMI  /  LIVE TREND',20,CY,True);txt(d,(1265,116),'동기화된 가상 센서',12,MUTE,False,'ra')
  box(d,(951,137,1269,330),fill='#101f30',line='#29465b');txt(d,(963,144),'온도  (°C)',15,'#eff6ff',True);txt(d,(963,169),f'상부 {q["top"]:5.1f}',17,ORANGE,True);txt(d,(1257,169),f'하부 {q["bottom"]:5.1f}',17,CY,True,'ra')
  plot(d,(983,205,1252,301),q,['top','bottom'],[ORANGE,CY],350,[0,100,200,300],[300,150]);txt(d,(1255,317),'HMI 시간 (s) · 점선: 설정값',10,MUTE,False,'ra')
  box(d,(951,338,1269,518),fill='#101f30',line='#29465b');txt(d,(963,345),'접합 하중  (N)',15,'#eff6ff',True);txt(d,(1257,345),f'{q["force"]:5.2f} N',19,GREEN,True,'ra')
  plot(d,(983,386,1252,489),q,['force'],[GREEN],40,[0,10,20,30,40],[30]);txt(d,(1255,505),'HMI 시간 (s) · 점선: 30 N',10,MUTE,False,'ra')
  txt(d,(959,530),f'Z축  {q["z"]:.1f} mm',15,'#ecf7ff',True);txt(d,(1263,530),f'비전  {q["v"]:.1f} mm',15,'#ecf7ff',True,'ra');txt(d,(959,555),f'냉각판  {q["cold"]:.1f} °C',14,MUTE);txt(d,(1263,555),'로딩 제안' if 1<=si<=4 else ('COMPLETE' if si==14 else q['phase']),13,GREEN if si==14 else CY,True,'ra')
  if si==14:
   box(d,(18,172,300,276));txt(d,(32,182),'MISSION COMPLETE',19,GREEN,True);txt(d,(32,212),'잔여 정렬 오차  0.103 μm',17);txt(d,(32,239),'접합 노출 지수  1.019 (가상)',16)
  d.rectangle((0,600,W,H),fill='#080f1b');txt(d,(W//2,628),caption,24,'#f2f7ff',True,'mm')
  bx,by=28,668;bw=(W-56)/len(scenes)
  for j in range(len(scenes)):
   x=bx+j*bw;d.rounded_rectangle((x,by,x+bw-5,by+5),radius=2,fill='#2f4353');progress=1 if j<si else u if j==si else 0
   if progress>0:d.rounded_rectangle((x,by,x+(bw-5)*progress,by+5),radius=2,fill='#5fdddf')
  txt(d,(28,683),'PROCESS SEQUENCE',13,MUTE);txt(d,(W-28,683),'로딩: 개념 애니메이션  /  센서: HMI 모델 계산값',13,MUTE,False,'ra')
  im=Image.alpha_composite(im,o).convert('RGB')
  if k==dur*FPS//2:im.save(ROOT/f'preview_{si+1:02}.jpg',quality=93)
  if not preview:proc.stdin.write(im.tobytes())
 previous=end;passed+=dur;print('scene',si+1,title,flush=True)
proc.stdin.close();proc.wait();w.Finalize()
if preview:out.unlink(missing_ok=True)
else:
 assert proc.returncode==0
 # readable subtitle file, timing matches video
 def stamp(t):return f'{int(t//3600):02}:{int(t%3600//60):02}:{int(t%60):02},000'
 t=0;subs=[]
 for i,(dur,_,__,title,cap) in enumerate(scenes,1):subs.append(f'{i}\n{stamp(t)} --> {stamp(t+dur)}\n{cap}\n');t+=dur
 (ROOT/'Korean_Captions.srt').write_text('\n'.join(subs),encoding='utf-8-sig')
