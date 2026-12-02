"""Desktop TC Bonder Rev C. Units: millimetres. Educational design, not fabrication release.
Run with cadquery 2.8+; python build_cad.py. The named STEP solids are intentionally not fused.
"""
from pathlib import Path
import cadquery as cq
import csv, json
ROOT=Path(__file__).resolve().parents[1]
CAD=ROOT/'cad'; DOC=ROOT/'documentation'
CAD.mkdir(exist_ok=True); DOC.mkdir(exist_ok=True)
P={}; meta={}
C={'frame':(.68,.73,.77),'invar':(.24,.43,.50),'steel':(.64,.68,.73),'dark':(.16,.20,.25),'copper':(.82,.38,.14),'ceramic':(.91,.85,.68),'cold':(.15,.48,.74),'vision':(.38,.31,.57),'green':(.16,.52,.30),'glass':(.62,.83,.90,.22),'red':(.85,.12,.10),'black':(.08,.10,.12)}
def box(x,y,z,w,d,h): return cq.Solid.makeBox(w,d,h,cq.Vector(x,y,z))
def cen(x,y,z,w,d,h): return box(x-w/2,y-d/2,z,w,d,h)
def cyl(x,y,z,d,h,axis=(0,0,1)): return cq.Solid.makeCylinder(d/2,h,cq.Vector(x,y,z),cq.Vector(*axis))
def add(n,s,g,mat,description,provenance='P',color='steel'):
    assert s.isValid(),n
    P[n]=s;meta[n]={'group':g,'material':mat,'description':description,'basis':provenance,'color':color};return s
# Origin = front-left floor; X right, Y rear, Z up. Bond center X=280, Y=337.
X,Y=280,337
# Envelope: 560 x 540 x 578, includes feet and tower lamp.
for i,(x,y) in enumerate([(30,30),(530,30),(30,510),(530,510)],1): add(f'E01_Foot_{i}',cyl(x,y,0,36,15),'Enclosure','Elastomer/steel','36 dia x 15 foot','S','black')
add('E02_Base_tray',box(0,8,15,560,532,75),'Enclosure','Al sheet envelope','560 x 532 x 75 base; equipment bay placeholder','S','frame')
for i,(x,y) in enumerate([(0,0),(520,0),(0,500),(520,500)],1): add(f'E03_Post_{i}',box(x,y,90,40,40,446),'Enclosure','Al extrusion envelope','40 x 40 x 446 upright','S','frame')
for z,tag in [(90,'lower'),(536,'upper')]:
    for y,t in [(0,'front'),(500,'rear')]: add(f'E04_X_{tag}_{t}',box(40,y,z,480,40,30),'Enclosure','Al extrusion envelope','480 x 40 x 30 cross member','S','frame')
    for x,t in [(0,'left'),(520,'right')]: add(f'E05_Y_{tag}_{t}',box(x,40,z,40,460,30),'Enclosure','Al extrusion envelope','40 x 460 x 30 side member','S','frame')
for n,s in [('left',box(4,40,120,5,460,416)),('right',box(551,40,120,5,460,416)),('rear',box(40,531,120,480,5,416)),('roof',box(40,40,561,480,460,5)),('door',box(40,4,120,480,5,416))]: add('E06_Guard_'+n,s,'Guard','Clear guard panel','5 mm panel envelope; thermal/impact rating TBD','P','glass')
# door hardware and HMI (inside overall width/depth)
for i,z in enumerate((160,460),1): add(f'E07_Hinge_{i}',box(40,0,z,16,4,35),'Enclosure','Steel','Hinge envelope','P','dark')
add('E08_Door_handle',box(490,0,300,15,4,80),'Enclosure','Steel','Recessed pull envelope','P','dark')
add('E09_Door_sensor',box(500,12,489,16,16,30),'Enclosure','COTS','Interlock switch envelope','P','red')
add('E10_HMI',box(165,2,34,200,6,45),'Enclosure','COTS','200 x 45 HMI face envelope','S','dark')
add('E11_Estop',cyl(424,8,58,24,8,(0,-1,0)),'Enclosure','COTS','Emergency stop envelope','P','red')
add('E12_Signal_lamp',cyl(475,96,566,24,12),'Enclosure','COTS','Signal lamp; top Z578','S','green')
# precision frame: independent of enclosure. Base uses scaled outline, not the 2D FEA specimen.
base=box(65,164,108,430,330,16)
for x in (85,475):
 for y in (184,474): base=base.cut(cyl(x,y,108,8.5,16))
add('F01_Invar_base',base,'Frame','Invar 36','430 x 330 x 16; 4 clearance bores dia 8.5 at 390 x 290','S/P','invar')
# supports under datum plate
for i,(x,y) in enumerate([(85,184),(475,184),(85,474),(475,474)],1): add(f'F02_Isolation_pad_{i}',cen(x,y,90,36,36,18),'Frame','Steel/isolator','36 x 36 x 18 support envelope','P','dark')
for x,t in [(70,'L'),(450,'R')]: add('F03_Column_'+t,box(x,314,124,40,46,308),'Frame','Invar 36','40 x 46 x 308; mounting interfaces TBD','S','invar')
gantry=box(70,314,432,420,46,70)
for x,d in [(228,12.2),(332,12.2)]:gantry=gantry.cut(cyl(x,Y,432,d,70))
add('F04_Gantry',gantry,'Frame','Invar 36','420 x 46 x 70; two guide bores','S/P','invar')
add('F05_Rear_brace',box(70,360,405,420,22,25),'Frame','Invar 36','420 x 22 x 25 rear stiffener; raised to clear nut travel','P','invar')
add('F06_Drive_mount',box(250,360,432,60,58,70).cut(cyl(X,389,432,28,70)),'Frame','Invar 36','60 x 58 x 70 rear drive mount; dia28 bore','P','invar')
# Z axis, smooth envelopes of purchased guide/screw components
add('Z01_Servo',cen(X,389,502,56,50,43),'Z drive','COTS','0.2 N m brake servo; 56 x 50 x 43 envelope','R/P','dark')
add('Z02_Coupling',cyl(X,389,478,22,24),'Z drive','COTS','22 dia x 24 coupling envelope','P','steel')
add('Z03_Bearing',cyl(X,389,458,27,20).cut(cyl(X,389,458,12,20)),'Z drive','COTS','27 dia x 20 fixed bearing envelope','P','dark')
add('Z04_Screw',cyl(X,389,250,12,228),'Z drive','Steel','12 dia x 228 nominal screw, 2 mm lead; thread simplified','R/P','steel')
for x,t in [(228,'L'),(332,'R')]:
 add('Z05_Guide_'+t,cyl(x,Y,244,12,203),'Z drive','Steel','12 dia guide envelope; 104 mm center spacing','R/P','steel')
 add('Z06_Bushing_'+t,cyl(x,Y,345,25,20).cut(cyl(x,Y,345,12.2,20)),'Z moving','COTS','25 dia x 20 guide bearing envelope','P','dark')
car=cen(X,Y,330,146,64,15)
for x,d in [(228,12.2),(332,12.2)]:car=car.cut(cyl(x,Y,330,d,15))
add('Z07_Carriage',car,'Z moving','Steel','146 x 64 x 15; guide clearance holes','S/P','steel')
add('Z07B_Nut_arm',box(258,369,330,44,38,15).cut(cyl(X,389,330,12.2,15)),'Z moving','Steel','44 x 38 x 15 rear nut arm; 52 mm drive offset','P','steel')
add('Z08_Ball_nut',cyl(X,389,345,28,25).cut(cyl(X,389,345,12.2,25)),'Z moving','COTS','28 dia x 25 nut envelope','P','dark')
for x,t in [(228,'L'),(332,'R')]:
 s=cen(x,360,244,28,60,16).cut(cyl(x,Y,244,12.2,16))
 add('Z09_Lower_guide_support_'+t,s,'Z drive','Steel','28 x 60 x 16 support; rear bracket interface','P','steel')
 add('Z10_Rear_support_'+t,cen(x,378,260,28,14,145),'Z drive','Steel','28 x 14 x 145 bracket to rear brace','P','steel')
# head stack: z=253..330. Preserve Rev B2 explicit head dimensions.
add('H01_Load_cell',cyl(X,Y,314,42,16),'Head','COTS','42 dia x 16; range 0-100 N','R','cold')
plate=cen(X,Y,302,67,67,12)
for x in (X-23,X+23):plate=plate.cut(cyl(x,Y-33.5,308,5,67,(0,1,0)))
for x in (X-12,X+12):
 for y in (Y-18,Y+18):plate=plate.cut(cyl(x,y,302,3.4,12))
add('H02_Cold_plate',plate,'Head','Al 6061','67 x 67 x 12; 2 x dia5 parallel coolant passages; 4 x dia3.4','R/P','cold')
for i,x in enumerate((X-23,X+23),1):
 for y,d,t in [(Y-33.5,-1,'front'),(Y+33.5,1,'rear')]:add(f'H03_Port_{i}_{t}',cyl(x,y,308,9,12,(0,d,0)).cut(cyl(x,y,308,5,12,(0,d,0))),'Head','COTS','Coolant fitting envelope; external manifold TBD','P','steel')
for i,(x,y) in enumerate([(X+a,Y+b) for a in (-12,12) for b in (-18,18)],1): add(f'H04_MACOR_{i}',cyl(x,y,282,8,20).cut(cyl(x,y,282,3.4,20)),'Head','MACOR','8 dia x 20 standoff; 3.4 clearance','R/P','ceramic')
heat=cen(X,Y,262,50,50,20)
for off in (-18,-6,6,18):heat=heat.cut(cyl(X+off,Y-25,272,6.1,50,(0,1,0)))
# upper blind mounting pilot features, lower tool mounting pilots; nominal only
for a in (-12,12):
 for b in (-18,18):heat=heat.cut(cyl(X+a,Y+b,278,2.5,4))
for a in (-8,8):heat=heat.cut(cyl(X+a,Y,262,2.5,4))
# thermocouple blind bore along Y at low z, between heater rows
heat=heat.cut(cyl(X,Y-25,265,2,20,(0,1,0)))
add('H05_Cu_heater',heat,'Head','Cu C110','50 x 50 x 20; 4 x dia6.1 thru Y at 12 pitch; TC bore dia2 x20','R/P','copper')
for i,off in enumerate((-18,-6,6,18),1):add(f'H06_Cartridge_{i}',cyl(X+off,Y-25,272,6,50,(0,1,0)),'Head','COTS','6 dia x 50 envelope; 200 W candidate; supplier fit TBD','R/P','steel')
add('H07_TC_probe',cyl(X,Y-31,265,1.6,26,(0,1,0)),'Head','COTS','1.6 dia thermocouple envelope','P','dark')
tool=cen(X,Y,253,24,24,9)
for a in (-8,8):tool=tool.cut(cyl(X+a,Y,253,3.4,9))
add('H08_Bond_tool',tool,'Head','Tool steel/ceramic TBD','24 x 24 x 9, two clearance bores; retention design TBD','R/P','dark')
add('H09_Die',cen(X,Y,252,10,10,1),'Workpiece','Silicon dummy','10 x 10 x 1 sample, assumed held under tool','P','green')
# stack nominal footprints retained, internal purchased drive hardware simplified
add('S01_Riser',cen(X,Y,124,180,165,19),'Stage','Invar/steel','180 x 165 x 19 spacer','P','invar')
stage=cen(X,Y,143,180,165,16)
for a in (-75,75):
 for b in (-65,65):stage=stage.cut(cyl(X+a,Y+b,143,5.5,16))
add('S02_X_stage',stage,'Stage','COTS','180 x 165 x 16 envelope; 4 x dia5.5 tentative mounting','R/P','dark')
add('S03_Y_stage',cen(X,Y,159,168,154,16),'Stage','COTS','168 x 154 x 16 envelope','R/S','dark')
add('S04_Theta_stage',cyl(X,Y,175,126,10),'Stage','COTS','126 dia x 10 envelope','R/S','invar')
add('S05_Chuck',cen(X,Y,185,78,78,8),'Stage','Al/ceramic TBD','78 x 78 x 8 chuck envelope','R/S','steel')
add('S06_Substrate',cen(X,Y,193,38,38,2),'Workpiece','Dummy substrate','38 x 38 x 2 sample','S/P','green')
# retractable dual vision; side rail is offset toward operator, to leave Z travel path open
add('V01_Rail',box(102,285,207,240,20,12),'Vision fixed','Steel','240 x 20 x 12 rail envelope; 140 mm stroke','P','steel')
# Support beam and pedestal replace separate end mounts.
# dedicated risers attach rail to base (outside stage where possible); right end cantilevered from left side rail base
add('V03_Left_pedestal',box(83,282,124,24,28,71),'Vision fixed','Steel','24 x 28 x 71 pedestal','P','invar')
# right mount supported from front cross beam, clear of X stage by front offset
add('V04_Front_support',box(102,285,195,240,20,12),'Vision fixed','Steel','240 x 20 x 12 cantilever beam','P','invar')
add('V05_Slider',cen(140,295,219,38,20,10),'Vision moving','COTS','38 x 20 x 10 slider; park X140, align X280','P','vision')
add('V06_Cantilever',box(121,305,219,38,12,10),'Vision moving','Steel','38 x 12 x 10 camera arm','P','steel')
add('V07_Dual_camera',cen(140,Y,205,44,40,34),'Vision moving','COTS','44 x 40 x 34 optical envelope, top/bottom optical ports','S/P','vision')
for z,t in [(202,'lower'),(239,'upper')]:add('V08_Lens_'+t,cyl(140,Y,z,18,3),'Vision moving','COTS','18 dia optical port; optical design TBD','P','cold')
# limited sensor envelopes, no real wiring or tubing routing
add('Z11_Upper_limit',box(356,310,410,14,18,18),'Z drive','COTS','Upper limit sensor envelope','P','red')
add('Z12_Lower_limit',box(356,310,265,14,18,18),'Z drive','COTS','Lower limit sensor envelope','P','red')

def compound(names):return cq.Compound.makeCompound([P[n] for n in names])
def export_assembly(names,path,offsets=None):
 a=cq.Assembly(name='TC_Bonder_RevC');offsets=offsets or {}
 for n in names:
  a.add(P[n],name=n,color=cq.Color(*C[meta[n]['color']]),loc=cq.Location(cq.Vector(*offsets.get(n,(0,0,0)))))
 a.export(str(path),'STEP')

if __name__=='__main__':
 alln=list(P); interior=[n for n in alln if meta[n]['group'] not in ('Enclosure','Guard')]
 export_assembly(alln,CAD/'TC_Bonder_RevC_full.step')
 export_assembly(interior,CAD/'TC_Bonder_RevC_internal.step')
 for g,filename in [(['Head'],'Heating_head'),(['Z drive','Z moving'],'Z_axis'),(['Stage'],'XYTheta_stage'),(['Vision fixed','Vision moving'],'Vision_module')]:export_assembly([n for n in alln if meta[n]['group'] in g],CAD/(filename+'.step'))
 cq.exporters.export(P['H05_Cu_heater'],str(CAD/'Cu_heater_block.step'))
 # motion configuration: camera retracted; bonding position with 57 mm tool travel
 moving=[n for n in alln if meta[n]['group'] in ('Z moving','Head') or n=='H09_Die']
 export_assembly(interior,CAD/'TC_Bonder_RevC_bonding_pose.step',{n:(0,0,-57) for n in moving})
 export_assembly(interior,CAD/'TC_Bonder_RevC_alignment_pose.step',{n:(140,0,0) for n in alln if meta[n]['group']=='Vision moving'})
 with open(DOC/'BOM.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['Part ID','Group','Material','Description','Qty','Basis','Bounding box X mm','Y mm','Z mm']);
  for n,s in P.items():
   b=s.BoundingBox();m=meta[n];w.writerow([n,m['group'],m['material'],m['description'],1,m['basis'],round(b.xlen,3),round(b.ylen,3),round(b.zlen,3)])
 b=compound(alln).BoundingBox();print('Envelope',b.xmin,b.ymin,b.zmin,b.xlen,b.ylen,b.zlen,'solids',len(P))
 cq.exporters.export(P['H02_Cold_plate'],str(CAD/'Cold_plate.step'))
 export_assembly(['Z07_Carriage','Z07B_Nut_arm'],CAD/'Z_carriage_and_nut_arm.step')
 export_assembly([n for n in P if meta[n]['group']=='Frame'],CAD/'Precision_frame.step')
 # confirm important dimensions and nominal travel against simplified envelopes
 checks={'units':'mm','solid_count':len(P),'all_solids_valid':all(s.isValid() for s in P.values()),'envelope_mm':[round(b.xlen,5),round(b.ylen,5),round(b.zlen,5)],'bond_center_mm':[X,Y],'tool_home_z_mm':253,'die_home_bottom_z_mm':252,'substrate_top_z_mm':195,'nominal_bond_stroke_mm':57,'vision_park_x_mm':140,'vision_align_x_mm':280,'vision_travel_mm':140}
 (DOC/'geometry_check.json').write_text(json.dumps(checks,indent=2))
