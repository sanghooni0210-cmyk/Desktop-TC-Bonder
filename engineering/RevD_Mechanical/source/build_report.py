from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor,white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; R=json.loads((ROOT/'data/structural_results.json').read_text());F=ROOT/'figures';W,H=A4;M=42;CW=W-2*M
pdfmetrics.registerFont(TTFont('KR','/usr/share/fonts/truetype/nanum/NanumBarunGothic.ttf'));pdfmetrics.registerFont(TTFont('KB','/usr/share/fonts/truetype/nanum/NanumBarunGothicBold.ttf'))
c=canvas.Canvas(str(ROOT/'TC_Bonder_RevD_Mechanical_Report.pdf'),pagesize=A4);c.setTitle('Desktop TC Bonder Rev. D | Structural and Precision Engineering');c.setAuthor('AI-assisted engineering analysis')
navy='#17384C';teal='#167B80';ink='#233743';muted='#526875';light='#EAF2F3';gray='#D8E2E5'; y=0

def color(s):return HexColor(s)
def para(s,size=10.6,bold=False,shade=ink,leading=None):
 global y
 style=ParagraphStyle('p',fontName='KB' if bold else 'KR',fontSize=size,leading=leading or size*1.5,textColor=color(shade),wordWrap='CJK',spaceAfter=0)
 p=Paragraph(s,style);_,h=p.wrap(CW,900);p.drawOn(c,M,y-h);y-=h+8

def section(s):
 global y
 y-=6;para(s,13.2,True,teal,17);y-=1

def table(rows,widths=None):
 global y
 widths=widths or [CW/len(rows[0])]*len(rows[0]);styles=[]
 for i in range(len(rows)):
  st=ParagraphStyle('cell',fontName='KB' if i==0 else 'KR',fontSize=9.1,leading=12.5,textColor=white if i==0 else color(ink),wordWrap='CJK');styles.append(st)
 data=[[Paragraph(str(v),styles[i]) for v in row] for i,row in enumerate(rows)]
 t=Table(data,colWidths=widths,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),color(navy)),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,color('#F0F5F6')]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,-1),(-1,-1),.6,color(gray))]));_,h=t.wrap(CW,900);t.drawOn(c,M,y-h);y-=h+12

def fig(name,maxh=None):
 global y
 p=F/name; im=Image.open(p);w=CW;h=w*im.height/im.width
 if maxh and h>maxh:h=maxh;w=h*im.width/im.height
 c.drawImage(str(p),M+(CW-w)/2,y-h,w,h,mask='auto');y-=h+5

def cap(s):para(s,8.7,False,muted,12)
def page(n,title,sub):
 global y
 c.setFillColor(color(navy));c.rect(0,H-15,W,15,fill=1,stroke=0);c.setFillColor(color(teal));c.setFont('KB',9);c.drawString(M,H-37,'DESKTOP TC BONDER  /  REV. D  /  ENGINEERING VALIDATION');y=H-54
 para(title,23,True,navy,28);para(sub,10.5,False,muted,14);c.setStrokeColor(color(gray));c.line(M,y,W-M,y);y-=16
 c.setStrokeColor(color(gray));c.line(M,36,W-M,36);c.setFont('KR',8);c.setFillColor(color(muted));c.drawString(M,23,'교육용 가상 프로토타입  •  예비 구조·정밀도 해석 / 실측 아님');c.drawRightString(W-M,23,f'{n:02d} / 07')
def end():
 if y<47:raise RuntimeError(f'page overflow {y}')
 c.showPage()

A=R[1];B=R[2];MOT=json.loads((ROOT/'data/motion_precision_results.json').read_text());O=MOT['optics'];Q=MOT['motion'];S=MOT['summary']
page(1,'구조 및 정밀 구동 설계 검증','Structural FEA & precision sizing  |  2026-12-02  |  Rev. D')
para('해석 목적',15,True,teal);para('동축 압착 구조와 Invar 기준 프레임의 설계 효과를 3차원 유한요소법으로 검토하고, 액추에이터 추력·가이드 강성·진공 흡착·비전 정렬의 요구 사양을 계산했다. 기존 CAD 및 HMI는 변경하지 않았다.')
section('01  핵심 결과 및 판정')
table([['검토 항목','결과','판정 / 의미'],['동축 50 N 프레임','상·하부 상대 Z 변위 0.256 μm','이상적인 고정 구조'],['편심 52 mm 대조 조건','추가 모멘트 2.6 N·m, XY 0.693 μm','동축화의 이점'],['열적 좌우 비대칭 4 K','Invar 0.310 / Al 6.112 μm','Invar 94.9% 감소'],['1차 고유진동수','142.35 Hz (상부 질량 4 kg 가정)','실제 공진 검증 필요'],['액추에이터','요구 추력 171.55 N (안전율 2)','180 N 이상 후보'],['가이드 / 스트로크','1 N 측하중 → 0.965 μm; 여유 1 mm','구조 개선 필요'],['정렬 오차 예산','1.448 μm → 개선 목표 0.993 μm','현재 목표 미입증'],['Invar 프레임 CAD 질량','45.81 kg (프레임만)','벤치 허용하중 검토']],[142,197,CW-339])
section('02  해석 결과의 범위')
para('정적 구조 해석은 완전 고정된 베이스와 이상적인 결합 프레임을 가정한다. 온도장은 이전 열전달 해석으로부터 직접 전달된 값이 아니라 별도의 민감도 가정이다. 모터, 렌즈, 스테이지의 실제 제품 모델은 선정되지 않았다. 결과는 실물의 강도, 정밀도 또는 안전성 인증이 아니다.',10.5,True,navy)
end()
page(2,'3D 유한요소 모델과 경계조건','01 / Geometry, mesh, elastic properties and load cases')
table([['CAD 부품','치수 (mm)','모델링'],['F01 기준 베이스','410×340×20','4×Ø8.5 홀'],['F02 좌우 지주','40×60×310 (2개)','베이스 및 갠트리 완전 결합'],['F03 갠트리','360×90×45','Ø30 관통, Ø16.2 블라인드 2개'],['상부 / 하부 하중 면','70×70 / 180×165','실제 CAD 외형 기준 면하중']],[143,165,CW-308])
section('해석 물성 및 조건')
table([['재질','E (GPa)','ν','밀도 (kg/m³)','CTE (ppm/K)'],['Invar 36 [1,2]','141','0.29','8050','1.2'],['Al 6061-T6 [3]','68.9','0.33','2700','23.6']],[122,87,55,123,CW-387])
para('선형탄성 8절점 3D 육면체 요소(HEX8), 2×2×2 Gauss 적분. 하단 Z=80 mm 모든 자유도를 고정하고, 접합 반력은 상부 장착면 +50 N 및 하부 스테이지 장착면 -50 N으로 분포시킨다. 편심 비교는 동일 Rev. D 모델에 2.6 N·m의 추가 모멘트를 가한다(Rev. C 실제 형상 해석 아님).')
para('K u = f_mech + f_thermal;  ε_el = B u - αΔT[1,1,1,0,0,0];  σ = D ε_el. 응력은 요소 중심의 von Mises 값이다. 열팽창은 선형탄성 및 일정 물성으로 계산했다.')
section('격자 및 수치 검증')
table([['격자 목표','절점 / 요소','CAD 체적 대비','동축 상대 Z'],['15 mm','4,490 / 2,854','+0.152%','0.253 μm'],['9 mm','15,488 / 11,312','+0.097%','0.256 μm']],[118,152,124,CW-394])
para('정밀 격자에서 최대 상대 선형 잔차 4.7×10⁻¹² 미만. 동축 상대 Z 변화 1.16%, 편심 XY 변화 2.79%, 동축 요소 중심 최대 응력 변화 9.95%. 응력의 완전 수렴은 확인하지 못했으며 홀 주변 및 체결부에는 추가 국부 격자 검토가 필요하다.',9.7)
end()
page(3,'동축 구조의 정적 변형','02 / Internal 50 N bonding force; nominal frame only')
fig('coaxial.png',190);cap('Figure 1. Rev. D 동축 50 N 반력 해석. 왼쪽 변위 크기, 오른쪽 요소 중심 등가응력. 그림은 변형 전 형상에 실제 계산값을 표시.')
fig('eccentric_proxy.png',190);cap('Figure 2. 동일 프레임에 50 N 반력과 2.6 N·m 모멘트를 추가한 가상 편심 대조군. 각 그림 색상 범위는 다르다.')
table([['지표','동축','편심 대조군'],['최대 변위 (μm)','0.270','1.022'],['최대 요소 중심 응력 (MPa)','0.103','0.131'],['상·하부 상대 Z (μm)','0.256','0.256'],['상부 기울기 (μrad)','≈0 (대칭)','5.901'],['본딩 위치 추정 XY (μm)','≈0 (대칭)','0.693']],[205,155,CW-360])
para('M = F×e = 50×0.052 = 2.6 N·m. 동축 설계는 이상적 중심하중에서 해당 모멘트를 제거한다. 실제 조립 오차, 가이드 유격과 접합 편심은 남는다. 프레임 상부 장착면 변위 및 기울기를 Z=191 mm 본딩 위치까지 264 mm 강체 투영하여 XY를 추정했다.',9.3)
end()
page(4,'열팽창 및 진동 민감도','03 / Prescribed temperature field and eigenvalue analysis')
para('이전 열해석에서 냉각판 온도는 약 31–34°C로 예측됐지만 프레임 자체의 온도 분포는 계산되지 않았다. 본 해석은 Z=100에서 온도 상승 0 K, Z=455에서 평균 4 K로 선형 증가하며 X=90/410에서 좌우 온도차 0, 4, 0.5 K를 가정했다. 실측 또는 연성 해석이 아니다.',10.2)
fig('thermal_4K.png',170);cap('Figure 3. Invar, 4 K 좌우 비대칭 온도장. 응력은 열팽창 구속에서 발생.')
fig('frame_comparison.png',170);cap('Figure 4. 동일 기하에 재질만 변경한 비교. ±1 μm 전체 정렬 목표는 프레임 단독 허용치가 아니다.')
table([['조건','Invar XY / 상대 Z (μm)','Al XY / 상대 Z (μm)'],['대칭 4 K 평균','≈0 / 1.065','≈0 / 20.961'],['좌우 차이 4 K','0.310 / 1.065','6.112 / 20.961'],['좌우 차이 0.5 K','0.039 / 1.065','0.764 / 20.961']],[155,180,CW-335])
para('Invar의 낮은 열팽창률로 4 K 조건의 XY 변위가 94.9% 감소했다. 프레임 열적 오차 예산 0.10 μm를 고려하면 본 모델에서 좌우 차이 약 1.29 K 이하가 요구되며, 0.5 K를 관리 목표로 제안한다.',9.7)
end()
page(5,'모달 해석 및 기계 구동 설계','04 / Modal response, actuator, stroke and guide constraints')
fig('modal_comparison.png',185);cap('Figure 5. Kφ=ω²Mφ, 집중질량 행렬 및 상부 추가 질량 0/4 kg 가정. Invar 1차 165.37→142.35 Hz, Al 200.22→139.92 Hz. 고정 조건 및 전체 조립체 질량에 따라 달라짐.')
section('Z축 액추에이터 예비 선정')
para('2.5 kg 이동질량, 가속도 0.5 m/s², 마찰 10 N을 보수적으로 가정. 실제 CAD 캐리지 단독은 1.187 kg이다. 중력은 하강 압착에는 보조하지만 상승 시 저항이므로 양방향 추력 설계를 위해 절댓값을 합산한다.')
para('F_design = 2 × (50 + 2.5×9.81 + 10 + 2.5×0.5) = 171.55 N. 180 N 이상 추력 후보, 정전 시 브레이크 유지력 49.1 N 이상(중력×2). 내장 볼스크루 리드 2 mm, 효율 0.9 가정 시 T = Fp/(2πη) = 0.0637 N·m(180 N), 20 mm/s에서 600 rpm, 입력 기계출력 약 4 W. 실제 모터 열 정격·감속기·동적 토크 선정 필요.',10.2)
section('가이드 및 스트로크의 설계 한계')
para('Ø16 mm 강재 가이드 2개, 지지부부터 최하단까지 155 mm를 외팔보로 근사. I=πd⁴/64=3,217 mm⁴, δ=FL³/(3EI). 총 측하중 1 N에서 각 0.5 N을 받아 0.965 μm 변형. 가이드 오차 예산 0.19 μm 내에 두려면 측하중 약 0.197 N 이하(기울기 및 Abbe 제외).')
para('현재 접근 80 mm에서 캐리지 하단 Z255, 가이드 끝 Z254로 여유 1 mm. 90 mm 이상 액추에이터를 후보로 하되 그대로 90 mm 이동하면 안 된다. 가이드 지지/유효 길이와 접촉 높이를 수정하고 소프트 리밋 및 접촉 탐지 검증이 필요하다. CAD Ø16.2/Ø16은 공칭 외형이지 실제 베어링 유격이 아니다.',10,True,navy)
end()
page(6,'진공 픽업과 광학 정렬','05 / Contact pressure, vacuum force and two-camera accuracy')
section('접합 및 진공 흡착')
para('10×10 mm 다이 기준 P=F/A: 1 / 30 / 50 N에서 0.01 / 0.30 / 0.50 MPa. 범프의 실접촉 면적은 미확정이므로 국부 응력을 의미하지 않는다. 진공 차압 60 kPa, 흡착 구멍 면적만 적용하여 F=ΔP·πd²/4로 보수 계산했다.')
table([['항목','다이 / 상부 툴','기판 / 하부 척'],['질량','0.233 g (Si)','5.776 g (밀도 가정 2000 kg/m³)'],['흡착 홀','Ø1.5 mm','Ø2 mm'],['흡착력','0.106 N','0.188 N'],['중력+2 m/s² 부하','0.00275 N','0.0682 N'],['가상 안전율','38.53','2.76']],[155,178,CW-333])
para('누설, 실제 밀봉, 열화, 기판 휨은 미고려. 100 N 로드셀 및 16-bit 이상적 ADC의 0.00153 N/count는 분해능 계산일 뿐 측정 정확도는 아님.')
section('비전 설계 가정 및 회전 오차')
para('각 카메라 4096×4096 px, 픽셀 피치 2.74 μm, 1× 텔레센트릭 광학계 가정. 물체면 샘플링 2.74 μm/px, 시야 11.223×11.223 mm로 10 mm 다이 전체의 마크를 관찰하는 목표다. 하부 38 mm 기판 전체는 관찰하지 못하며 정렬 중심 주변 마크만 사용한다. NA=0.1, 550 nm에서 Rayleigh 분해능 3.355 μm로 픽셀 샘플링이나 서브픽셀 위치 추정 정밀도와 다르다.')
para('피듀셜 간격 L=8 mm, 다이 모서리 반경 r=7.071 mm. 카메라 한 대의 마크 위치 오차 e=2.74×s (μm), 두 카메라 상대 오차 ≤2e, 회전 오차 ≤4e/L, 모서리 오차 ≤r·4e/L. 단순 최악합을 사용한다.')
table([['마크 검출 오차 (px)','상대 위치 (μm)','회전 edge (μm)','합 (μm)'],['0.05','0.274','0.484','0.758'],['0.02 (개선 목표)','0.110','0.194','0.303']],[172,119,119,CW-410])
end()
page(7,'±1 μm 오차 예산과 후속 검증','06 / Worst-case budget and next design decisions')
fig('precision_budget.png',175);cap('Figure 6. 0.05 px 가정에서는 다른 오차를 예산 내로 제한해도 합 1.448 μm로 목표 초과. 0.02 px 목표에서는 0.993 μm로 조건부 충족. 실측값 아님.')
table([['항목','할당 (μm)','검증 요구'],['비전 검출 + 회전','0.31','마크당 카메라별 0.02 px 이하 목표'],['XY 스테이지','0.15','반경 기준 반복 위치 오차 측정'],['θ 스테이지','0.10','14.14 μrad (0.00081°) 이하'],['좌표 보정','0.15','두 카메라 등록 및 교정 잔차'],['열적 드리프트','0.10','가열 전후 상대 위치 측정'],['가이드 및 Abbe','0.19','예: 80 mm 오프셋에서 각도 2.375 μrad 이하(전량 배정 시)'],['합계','1.00','실물 검증 필요']],[142,78,CW-220])
para('열팽창 자유변위 민감도: 상부 Cu 12 mm×375 K≈76.05 μm, 툴강 8 mm×375 K≈36 μm, 하부 Al 22 mm×175 K≈90.86 μm. 실제 부품 온도와 결합 상태는 다르며 이 값들을 그대로 합산하지 않는다. 온도 안정화 이후 접촉 높이를 다시 탐지하고 Z축 힘 피드백을 사용해야 한다.',9.6)
para('추가 검증: 프레임 중량 45.81 kg에 대한 벤치 검토, 체결부/지지부 해석, 예압 가이드와 실제 액추에이터/스테이지 선정, 광학 성능 및 10 ms 제어 시험. 기존 HMI의 0.1 s 가상 모델은 실물의 정밀도 입증이 아니다.',9.6,True)
section('물성 및 광학 참고 자료')
para('[1] Carpenter Technology, INVAR 36 technical datasheet. [2] Sandmeyer Steel, SSC INVAR 36 specification. [3] ASM/MatWeb, Aluminum 6061-T6. [4] NI, Vision Image Acquisition System Concepts. URL 및 재현 방법은 README 참조. 적용 수치는 상온 대표값 및 설계 가정이다.',8.8)
end();c.save()
