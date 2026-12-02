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
ROOT=Path(__file__).resolve().parents[1]; R=json.loads((ROOT/'data/thermal_results.json').read_text());F=ROOT/'figures';W,H=A4;M=42;CW=W-2*M
pdfmetrics.registerFont(TTFont('KR','/usr/share/fonts/truetype/nanum/NanumBarunGothic.ttf'));pdfmetrics.registerFont(TTFont('KB','/usr/share/fonts/truetype/nanum/NanumBarunGothicBold.ttf'))
c=canvas.Canvas(str(ROOT/'TC_Bonder_RevD_Thermal_Report.pdf'),pagesize=A4);c.setTitle('Desktop TC Bonder Rev. D | Thermal Engineering Analysis');c.setAuthor('AI-assisted engineering analysis')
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
 c.setStrokeColor(color(gray));c.line(M,36,W-M,36);c.setFont('KR',8);c.setFillColor(color(muted));c.drawString(M,23,'교육용 가상 프로토타입  •  예비 열해석 / 실측 아님');c.drawRightString(W-M,23,f'{n:02d} / 08')
def end():
 if y<47:raise RuntimeError(f'page overflow {y}')
 c.showPage()

def fine(name):return next(v for v in R['fvm'] if v['case']==name and v['grid']=='fine')
page(1,'열전달 설계 검증 보고서','Thermal engineering analysis  |  2026-12-02  |  Rev. D baseline')
para('해석 목적',15,True,teal);para('중간고사 설계의 대형 구리 히터를 Rev. D 저열용량 헤드로 변경하고 하부 예열 기능을 추가한 설계에 대해, CAD 치수 기반 열용량, 정상상태 3차원 온도 분포, PID 온도 응답 및 냉각 한계를 정량적으로 검토했다.')
section('01  핵심 결과')
table([['검토 항목','해석 결과','의미'],['상부 블록 부피(외접)','50,000  →  10,800 mm³','78.4% 감소'],['상부 블록 열용량(외접)','171.52  →  37.05 J/K','78.4% 감소'],['400/200°C HMI 레시피','예열 안정 221.9 s / 완료 526.4 s','기존 모델에서 완료'],['상부 400°C 접촉 시 FVM','398.74–400.88°C','블록 전체 ΔT 2.13 K'],['하부 200°C 접촉 시 FVM','197.83–203.09°C','블록 전체 ΔT 5.26 K'],['MACOR 냉각판 열유입','31.00 W (400°C 유지 가정)','냉각판 31.20°C 근사'],['300/100°C 레시피','E109 / 필요 하부 출력 -18.75 W','장기 온도 유지 불가 모델']],[150,181,CW-331])
section('02  해석 범위와 기준')
para('기존 Rev. D CAD ZIP의 H02/H04/H05/H08/S05/S08 STEP를 실제로 불러 순체적을 계산했다. CAD 치수와 홀 위치를 사용하여 유한체적법(FVM)으로 블록을 해석했으며 기존 HMI JavaScript 모델도 수정 없이 재실행했다. 두 모델은 서로 독립적이고 실험으로 보정되지 않았다.')
para('해석 결과는 설계의 가능성을 검토하는 예비 수치 결과다. 실제 장비의 승온 시간, 최대 허용 온도, 접합 품질이나 안전성을 보증하지 않으며, 열해석 이후 구조 및 열변형 FEA가 필요하다.',10,True,navy)
end()
page(2,'CAD 치수 및 열용량','01 / Design inputs and heater sizing')
table([['부품 / 재질','공칭 치수 (mm)','STEP 순체적 (mm³)','열용량 (J/K)'],*[[id+' '+name,dim,f"{R['cad_net_volumes'][id]['volume_mm3']:,.1f}",f"{R['cad_net_volumes'][id]['capacity_J_K']:.2f}"] for id,name,dim in [('H05','Cu C110','30×30×12'),('H08','Tool steel (가정)','24×24×8'),('H04','MACOR','30×30×15'),('H02','Al 6061','48×48×12'),('S05','Al 6061','65×65×14'),('S08','Al 6061','68×68×8')]]],[150,125,120,CW-395])
section('물성치 (상온 대표값을 고정 적용)')
table([['재질','밀도 kg/m³','비열 J/(kg·K)','열전도도 W/(m·K)'],['Cu C110 [1]','8,910','385','391'],['Al 6061 [2]','2,700','896','167'],['MACOR [3]','2,520','790','1.46'],['Tool steel (가정)','7,800','460','25']],[142,112,122,CW-376])
section('열용량 및 출력 비교')
para('C = rhoVc_p,  Q = CΔT,  t_min = Q/P. 25 → 400°C에서 B2 외접 블록의 Q = 64.32 kJ, D 순체적 블록의 Q = 12.80 kJ. 무손실 블록만의 가열 시간은 B2 800 W에서 80.4 s, D 200 W에서 64.0 s다. 동일 200 W 비교 시 B2는 321.6 s. 기존 B2의 101 s는 툴·손실을 포함한 별도 예비 모델이므로 직접 비교하지 않는다.')
para('상부 Ø4×30 mm 카트리지 100 W × 2의 외주면 기준 출력밀도는 26.53 W/cm², 하부 Ø6×65 mm 100 W × 2는 8.16 W/cm². 제조사의 일반 제품군 자료 [4]만 참고했으며 실제 유효 발열길이, 400°C 조건 및 홀 끼워맞춤 허용값 검토가 필요하다.')
end()
page(3,'동적 온도 제어 재현','02 / Original HMI model: PID and transient response')
para('기존 HMI의 세 열적 노드(상부 55 J/K, 하부 180 J/K, 냉각판 80 J/K)를 그대로 사용했다. P_max = 200 W/zone, Δt = 0.1 s, 실온 25°C, 접촉 전후 열전달 계수는 소스코드와 동일하다. 열수지: C*dT/dt = P - Q_loss ± Q_contact.<br/>PID는 출력을 0~200 W로 제한한다.')
fig('hmi_temperature_response.png',325);cap('Figure 1. 실제 JavaScript 계산 기록의 온도 곡선. 점선: 설정값, 수직선: 두 노드가 ±2 K 이내에서 3 s 유지한 시점(공정 시작 기준).')
table([['상/하부 목표 (°C)','예열 안정 (s)','전체 공정 (s)','최대 상/하부 (°C)','결과'],['300 / 150','147.1','349.1','300.71 / 150.83','COMPLETE'],['400 / 200','221.9','526.4','400.53 / 200.63','COMPLETE'],['300 / 100','106.0','300.9','300.73 / 113.28','E109'],['300 / 125','115.3','289.5','300.71 / 125.93','COMPLETE']],[112,92,93,130,CW-427])
para('주의: 400°C 설정 시 모델 최대 온도는 400.53°C이므로 400°C를 절대 상한으로 보증할 수 없다. 공정 시간은 가상 시간이고 실물 승온 시간 실측치가 아니다.',10,True)
end()
page(4,'3D 온도 분포: 상부 히터','03 / H05 Cu C110 | finite-volume conduction')
para('30×30×12 mm 블록, Ø4.1 mm 관통 홀 2개(16 mm 간격), 열전대 및 체결 홀을 직교 격자로 근사했다. 정상상태 div(k grad T) = 0, 히터 홀 벽에 균일 총열량을 인가하고 목표 체적평균온도에 맞게 출력을 역산했다.')
fig('upper_400_preheat.png',185);cap('Figure 2. 상부 400°C 예열 조건: 23,524개 고체 셀(0.75 mm). 필요 출력 47.20 W, 전체 ΔT 1.06 K.')
fig('upper_400_contact.png',185);cap('Figure 3. 상부 400°C / 하부 200°C 접촉 조건: 필요 출력 102.87 W, 전체 ΔT 2.13 K. 청록 점선은 24×24 mm 작업면 평가 영역.')
table([['조건','블록 최저~최고 (°C)','작업면 ΔT (K)','출력 (W)'],['400°C 예열','399.46–400.52','0.21','47.20'],['300/150°C 접촉','299.05–300.65','0.83','75.13'],['400/200°C 접촉','398.74–400.88','1.07','102.87']],[137,153,110,CW-400])
para('접촉 시 중앙 하부에서 열이 빠져나가므로 예열보다 온도 편차가 커진다. 작업면 온도는 Cu 블록 최하층 셀 중심이며 실제 본딩 툴·다이 계면 온도는 아니다.',9.5)
end()
page(5,'3D 온도 분포: 하부 히터','04 / S05 Al 6061 | finite-volume conduction')
para('65×65×14 mm 블록, Ø6.1 mm 홀 2개(36 mm 간격), 열전대 홀을 반영했다. 하부에는 MACOR를 통한 25°C 기준부 열손실, 상부 접촉 시에는 38×38 mm 영역에 등가 열유입을 부여했다.')
fig('lower_200_preheat.png',185);cap('Figure 4. 하부 200°C 예열: 27,528개 고체 셀(1.25×1.25×1.27 mm), 출력 108.72 W, 전체 ΔT 2.79 K.')
fig('lower_200_contact.png',185);cap('Figure 5. 상부 400°C / 하부 200°C 접촉: 출력 45.82 W, 전체 ΔT 5.26 K. 청록 점선은 38×38 mm 평가 영역.')
table([['조건','블록 최저~최고 (°C)','작업면 ΔT (K)','출력 (W)'],['200°C 예열','198.57–201.36','1.49','108.72'],['300/150°C 접촉','148.42–152.31','1.61','29.96'],['400/200°C 접촉','197.83–203.09','2.11','45.82']],[137,153,110,CW-400])
para('하부는 접촉 열유입으로 요구 히터 출력이 감소하나 온도 편차가 증가한다. ±2°C 작업면 균일도 등 실제 목표 검증에는 척, 기판, 온도 센서 위치 및 접촉저항을 포함한 결합해석과 실험이 필요하다.',9.5)
end()
page(6,'단열 및 냉각 구조 검토','05 / MACOR thermal break and cold plate')
para('상부 MACOR 순체적 12,955.25 mm³, 두께 15 mm에서 유효 단면적 A = 863.68 mm². G = kA/L = 0.0841 W/K이다. 동일 형상의 Al 6061은 9.616 W/K로, 단열재의 단순 1D 전도 열저항은 약 114배 크다.')
para('냉각판-냉각수 등가 conductance Gw = 5 W/K(기존 HMI 가정), 냉각수 25°C, 상부 400°C 고정 시 Q = (G·Gw)/(G+Gw)·(400-25), Tcold = 25+Q/Gw.')
fig('design_comparisons.png',202);cap('Figure 6. 좌: 블록만의 무손실 가열 시간. 우: 400°C를 외부에서 유지한다고 가정한 단열재 비교. Al 결과는 기존 200 W로 실현 불가한 가상 경계조건.')
table([['비교 항목','MACOR','Al 6061 (가상 대체)'],['전도 conductance (W/K)','0.0841','9.616'],['400°C에서 냉각판 열유입 (W)','31.00','1,233.57'],['냉각판 평균 근사 (°C)','31.20','271.71'],['상부 요구 출력 (HMI 대류손실 포함)','98.50 W','1,301.07 W']],[238,110,CW-348])
section('설계 판단')
para('가정된 냉각수 0.2 L/min에서 31.00 W를 제거하면 ΔTwater = Q/(m_dot*c_p) ≈ 2.23 K. 단, 수랭 채널 유동, 압력손실, 열전달계수 및 실제 유량을 검증하지 않았다. 냉각판 온도는 로드셀 온도의 근사가 아니라 별도 노드 값이다. 볼트 열교와 로드셀 접촉 열저항이 포함된 해석이 추가로 필요하다.')
end()
page(7,'E109 원인 및 열적 운전 영역','06 / Root-cause analysis and thermal feasibility')
para('기존 HMI에서 300/100°C 레시피를 재실행한 결과 297.9 s에 하중 인가 단계에서 E109 발생(상부 300.18°C, 하부 113.17°C). 이후 3 s 안전 정지 구간을 포함한 총 시간은 300.9 s다.')
para('하부 정상상태 요구 출력: P_b = 0.55(T_b - 25) - 0.30(T_t - T_b).<br/>300/100°C에서 P_b = -18.75 W. 히터 출력 하한 0 W 때문에 장시간 100°C 유지 불가. 하부의 수동 열평형은 122.06°C로 계산된다.')
fig('e109_diagnosis.png',215);cap('Figure 7. 접촉 이후 하부 온도와 출력. 출력이 0 W에 포화되고 목표 ±2 K 조건을 벗어나 E109 발생.')
fig('thermal_process_window.png',211);cap('Figure 8. 녹색: 두 히터의 정상상태 요구 출력이 0~200 W인 영역. 적색: 출력 한계 초과. 곡선은 접촉 열전달계수 민감도. 접합 품질 합격 영역은 아님.')
para('300°C 상부에서 하부 최소 정상상태 설정값은 122.06°C. 125°C로 변경한 기존 HMI 시험은 완료됐다. 100°C 장기 유지가 필요하면 능동 냉각 여유를 설계해야 하며 18.75 W는 이 모델의 명목 최소 요구량이다.',9.5,True)
end()
page(8,'수치 검증 및 후속 과제','07 / Numerical checks, uncertainty and references')
table([['수치 검증','결과'],['FVM 6조건 × 2격자','12개 정상상태 해석 완료'],['블록 에너지 수지','전 해석 |오차| < 0.001 W'],['선형 시스템 상대 잔차','전 해석 < 10^-6'],['격자 민감도 (coarse  →  fine)','최대 출력 차이 0.45 W / 전체 ΔT 차이 0.67 K'],['fine voxel vs STEP 순체적','상부 -0.26%, 하부 -0.99%']],[220,CW-220])
section('열용량 민감도: HMI 보정 필요성')
para('STEP 순체적 기반으로 상부 블록+툴 50.51 J/K, 하부 블록+척 222.83 J/K를 계산했다. 기존 HMI의 55/180 J/K 대신 이 두 값만 대입한 별도 시험(나머지 계수 동일) 결과는 다음과 같다.')
table([['레시피 (°C)','원본 예열/결과','열용량 변경 예열/결과'],['300/150','147.1 s / COMPLETE','180.0 s / COMPLETE'],['400/200','221.9 s / COMPLETE','272.8 s / COMPLETE'],['300/100','106.0 s / E109','104.7 s / COMPLETE']],[115,198,CW-313])
para('300/100°C의 완료 여부가 바뀌었다. 열용량 증가로 짧은 dwell 동안 허용 온도 범위에 머물 수 있었기 때문이며, 장기 정상상태 출력 한계는 여전히 존재한다. 실제 열용량·손실 계수 식별 전에는 E109 발생을 일반화할 수 없다. 기존 HMI는 수정하지 않았다.',9.7,True)
section('모델 가정 및 후속 검증')
para('FVM: 자연대류 h=10 W/m²K, 방사율 0.30(선형화), 25°C 외기, 세라믹 경로, 접촉 등가 Gc=0.30 W/K. 두 블록을 개별적으로 계산해 상대 블록을 목표 온도 경계로 놓았으므로 완전 결합해석은 아니다. 격자 수렴은 추가 검토 필요. 실물 히터의 전력밀도, 온도 의존 물성, 열교·계면 저항, 냉각수 CFD, 센서 및 구조 FEA는 미검증.',9.7)
section('참고자료')
para('[1] Copper Development Association, C11000 Alloy: alloys.copper.org/alloy/C11000<br/>[2] ASM/MatWeb, Al 6061-T6: asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061T6<br/>[3] Goodfellow, MACOR: www.goodfellow.com/uk/brands/macor<br/>[4] Watlow, FIREROD cartridge heaters: www.watlow.com/firerod/<br/>설계 원본: Rev. D CAD ZIP / build_cad.py 및 Quality Diagnostics HMI / model.js.',8.7,False,muted,12)
end();c.save()
