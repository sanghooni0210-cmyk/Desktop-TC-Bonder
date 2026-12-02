from pathlib import Path
import json,math,subprocess, tempfile
from PIL import Image,ImageDraw,ImageFont
import numpy as np
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'RevD_Game_Demo_v2'
Q=[q for q in json.loads((SRC/'hmi_states.json').read_text()) if q['phase']=='ALIGN']
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
S=2; CY='#71e2f0'; OR='#ffb578'; GREEN='#7be6b2'; WHITE='#eef6ff'; MUTE='#9db6c8'; BG='#0b1928'; GRID='#233a4c'
fonts={}
def font(n,b=False):
 if (n,b) not in fonts: fonts[n,b]=ImageFont.truetype(BOLD if b else FONT,n*S,index=1)
 return fonts[n,b]
def overlay(frame):
 # Same sampled time and interpolation as the original 12fps animation, duplicated at 24fps.
 k=frame//2; u=k/59; ix=u*(len(Q)-1); i=int(ix); j=min(i+1,len(Q)-1); a=ix-i
 q={key:Q[i][key]*(1-a)+Q[j][key]*a for key in ['stageX','stageY','stageTheta','edge','time']}
 dx=25-1000*q['stageX'];dy=-15-1000*q['stageY'];theta=.08-q['stageTheta']
 im=Image.new('RGBA',(340*S,430*S)); d=ImageDraw.Draw(im)
 def rect(xy,fill,outline=None,r=0,w=1):
  xy=tuple(round(v*S) for v in xy);d.rounded_rectangle(xy,radius=r*S,fill=fill,outline=outline,width=w*S)
 def text(x,y,t,n=14,c=WHITE,b=False,anchor='la'): d.text((x*S,y*S),t,font=font(n,b),fill=c,anchor=anchor)
 def line(points,c,w=1):d.line([(round(x*S),round(y*S)) for x,y in points],fill=c,width=w*S,joint='curve')
 def ring(x,y,r,c,w=2):d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),outline=c,width=w*S)
 def dot(x,y,r,c):d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
 def arrow(a,b,col,w=2):
  length=math.hypot(b[0]-a[0],b[1]-a[1]);
  if length<3:return
  line([a,b],col,w); ang=math.atan2(b[1]-a[1],b[0]-a[0]); L=min(10,length*.55)
  line([(b[0]-L*math.cos(ang-.5),b[1]-L*math.sin(ang-.5)),b,(b[0]-L*math.cos(ang+.5),b[1]-L*math.sin(ang+.5))],col,w)
 rect((0,0,339,429),BG,'#426b84',10)
 text(15,12,'TOP VIEW  /  XYθ ALIGNMENT',17,CY,True)
 text(15,39,'듀얼 비전 좌표 중첩 · 모식도',13,MUTE)
 # two outlines and two fiducials, with independently magnified translation and rotation.
 rect((14,68,325,284),'#081420','#263d50',5)
 for x in range(30,326,20):line([(x,69),(x,283)],GRID)
 for y in range(83,284,20):line([(15,y),(324,y)],GRID)
 cx,cy=170,179
 line([(25,cy),(312,cy)],'#496879');line([(cx,77),(cx,277)],'#496879')
 # target reference, fixed upper die. Lower coordinate frame shifted opposite to required correction.
 tx,ty=-dx*2.0,dy*2.0; angle=math.radians(theta*125) # screen rotation = minus physical rotation of lower pattern
 def tr(pt):
  x,y=pt;return (cx+tx+x*math.cos(angle)-y*math.sin(angle),cy+ty+x*math.sin(angle)+y*math.cos(angle))
 corners=[(-72,-61),(72,-61),(72,61),(-72,61),(-72,-61)]
 moving=[tr(p) for p in corners]; line(moving,OR,2)
 line([(cx+x,cy+y) for x,y in corners],GREEN,2)
 # Two fiducials: target rings and moving rings, connected to show θ.
 for px in [-48,48]:
  fx,fy=cx+px,cy
  mx,my=tr((px,0));ring(fx,fy,11,GREEN,2);ring(mx,my,8,OR,2)
  line([(fx-4,fy),(fx+4,fy)],GREEN);line([(fx,fy-4),(fx,fy+4)],GREEN)
  dot(mx,my,2,OR)
 line([tr((-48,0)),tr((48,0))],OR,1)
 arrow((cx+tx,cy+ty),(cx,cy),CY,2)
 dot(cx,cy,3,GREEN);dot(cx+tx,cy+ty,3,OR)
 # coordinate axes in lower right of diagram
 arrow((287,262),(309,262),MUTE,1);arrow((287,262),(287,240),MUTE,1)
 text(313,262,'X',11,MUTE,anchor='lm');text(287,235,'Y',11,MUTE,anchor='mb')
 # display legend and independent residual components
 ring(23,300,5,GREEN);text(35,300,'상부 기준',12,GREEN,anchor='lm');ring(177,300,5,OR);text(188,300,'하부 이동',12,OR,anchor='lm')
 text(15,318,'잔여 X',12,MUTE);text(119,318,'잔여 Y',12,MUTE);text(222,318,'잔여 θ',12,MUTE)
 text(15,339,f'{dx:+.3f} μm',15,WHITE,True);text(119,339,f'{dy:+.3f} μm',15,WHITE,True);text(222,339,f'{theta:+.5f}°',14,WHITE,True)
 line([(15,367),(325,367)],'#34566d')
 text(15,380,'EDGE ERROR',13,CY,True)
 text(324,378,f'{q["edge"]:.3f} μm',22,GREEN if q['edge']<=1 else WHITE,True,'ra')
 text(15,410,'이동·회전 확대 표시 / 실제 영상 아님',11,MUTE)
 return im.resize((340,430),Image.Resampling.LANCZOS)
if __name__=='__main__':
 overlay(0).save(ROOT/'alignment_initial.png');overlay(63).save(ROOT/'alignment_mid.png');overlay(119).save(ROOT/'alignment_final.png')
 with tempfile.TemporaryDirectory() as td:
  td=Path(td)
  for f in range(120):overlay(f).save(td/f'{f:03}.png')
  base=SRC/'TC_Bonder_RevD_Game_Simulation_v2.mp4';out=ROOT/'TC_Bonder_Version2_Game_Simulation_XYTheta.mp4'
  # retain the entire original sequence and both trend panels; replace only the old alignment card.
  cmd=['ffmpeg','-y','-v','error','-i',str(base),'-framerate','24','-i',str(td/'%03d.png'),'-filter_complex',"[1:v]setpts=PTS+48/TB[ins];[0:v][ins]overlay=x=16:y=165:eof_action=pass:enable='gte(t,48)*lt(t,53)'[v]",'-map','[v]','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','-threads','4',str(out)]
  subprocess.run(cmd,check=True)
