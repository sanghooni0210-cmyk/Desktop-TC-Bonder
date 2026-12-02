/* Rev D virtual commissioning model. Units: s, W, C, N, mm, um, deg. Not a hardware controller. */
(function(root){
'use strict';
const DT=.1, P={ambient:25,topC:55,bottomC:180,coldC:80,topLoss:.18,bottomLoss:.55,topCold:.12,coldWater:5,contact:.30,maxPower:200,forceTau:.28,forceMax:60,edge:5000,visionScale:.5,baseline:6000};
const phases=['CHECK','VACUUM','PREHEAT','VISION_IN','ALIGN','VISION_OUT','APPROACH','FORCE','DWELL','COOL','RELEASE','RETURN','COMPLETE'];
const labels={READY:'대기 / Ready',CHECK:'안전 확인',VACUUM:'진공 흡착',PREHEAT:'상·하부 예열',VISION_IN:'비전 진입',ALIGN:'XYθ 정렬',VISION_OUT:'비전 후퇴',APPROACH:'Z축 접근',FORCE:'하중 인가',DWELL:'열압착 유지',COOL:'하중 유지 냉각',RELEASE:'하중·진공 해제',RETURN:'헤드 복귀',COMPLETE:'공정 완료',ALARM:'안전 정지',STOPPED:'사용자 정지'};
const defaults={top:300,bottom:150,force:30,dwell:5,x:25,y:-15,theta:.08,fault:'none'};
const faults={none:'정상 공정',door:'도어 열림',coolant:'냉각수 부족',vacuum:'진공 실패',vision:'정렬 마크 검출 실패',park:'비전 미후퇴',overforce:'과하중',overtemp:'과온 센서',estop:'비상정지'};
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
class PID {constructor(kp,ki,kd,lo,hi){Object.assign(this,{kp,ki,kd,lo,hi,i:0,last:null});} update(set,y,dt,ff=0){const e=set-y,d=this.last===null?0:-(y-this.last)/dt;this.last=y;const ni=this.i+e*dt;const raw=ff+this.kp*e+this.ki*ni+this.kd*d;if((raw>=this.lo&&raw<=this.hi)||(raw>this.hi&&e<0)||(raw<this.lo&&e>0))this.i=ni;return clamp(ff+this.kp*e+this.ki*this.i+this.kd*d,this.lo,this.hi);} }
function validate(r){let ranges={top:[50,400],bottom:[25,200],force:[1,50],dwell:[1,60],x:[-60,60],y:[-60,60],theta:[-.2,.2]};let o={};for(const [k,[lo,hi]] of Object.entries(ranges)){if(r[k]===''||r[k]===null||!Number.isFinite(+r[k])||+r[k]<lo||+r[k]>hi)throw Error(`${k}: ${lo} ~ ${hi} 범위로 입력하세요.`);o[k]=+r[k];}if(!(r.fault in faults))throw Error('Invalid scenario');o.fault=r.fault;return o;}
/* Synthetic local camera patches: rasterize Gaussian marks and centroid them. Each ROI uses the known calibration scale. */
function centroid(x,y){let n=33,c=16,sx=0,sy=0,w=0;let a=c+(x/P.visionScale-Math.round(x/P.visionScale)),b=c+(y/P.visionScale-Math.round(y/P.visionScale));for(let j=0;j<n;j++)for(let i=0;i<n;i++){let v=Math.round(255*Math.exp(-((i-a)**2+(j-b)**2)/8));if(v>5){sx+=i*v;sy+=j*v;w+=v;}}return [(Math.round(x/P.visionScale)+sx/w-c)*P.visionScale,(Math.round(y/P.visionScale)+sy/w-c)*P.visionScale];}
function measure(x,y,th,t=0){const ang=th*Math.PI/180,half=P.baseline/2;let a=centroid(x-half*Math.cos(ang)+.025*Math.sin(t),y-half*Math.sin(ang));let b=centroid(x+half*Math.cos(ang),y+half*Math.sin(ang)+.025*Math.cos(t));return {x:(a[0]+b[0])/2,y:(a[1]+b[1])/2,theta:Math.atan2(b[1]-a[1],b[0]-a[0])*180/Math.PI};}
function edge(m){return Math.hypot(m.x,m.y)+P.edge*Math.abs(m.theta*Math.PI/180);}
class Machine {
 constructor(){this.reset();}
 reset(){Object.assign(this,{phase:'READY',time:0,elapsed:0,top:25,bottom:25,cold:25,force:0,topW:0,bottomW:0,forceCmd:0,z:0,v:0,stageX:0,stageY:0,stageTheta:0,upperVac:false,lowerVac:false,door:true,coolant:true,alarm:null,reason:'',running:false,paused:false,recipe:{...defaults},err:{x:0,y:0,theta:0},measure:null,aligned:false,dieBonded:false,contact:false,history:[],events:[],stable:0,iterations:0,faultUsed:false,metrics:{maxTop:25,maxBottom:25,maxForce:0,maxCold:25,energy:0,preheat:null,alignment:null,dwell:0},sampleAt:0});this.pt=new PID(11,.15,10,0,200);this.pb=new PID(15,.18,20,0,200);this.pf=new PID(.8,.18,.015,0,60);}
 log(msg,type='INFO'){this.events.push({time:+this.time.toFixed(1),phase:this.phase,type,msg});}
 transition(p){this.phase=p;this.elapsed=0;this.stable=0;this.log(labels[p]||p);}
 start(r){if(this.phase!=='READY')throw Error('Reset 후 시작하세요.');this.recipe=validate(r);this.err={x:this.recipe.x,y:this.recipe.y,theta:this.recipe.theta};this.running=true;this.transition('CHECK');this.sample();}
 sample(){this.history.push({t:+this.time.toFixed(2),top:+this.top.toFixed(3),bottom:+this.bottom.toFixed(3),cold:+this.cold.toFixed(3),force:+this.force.toFixed(3),topW:+this.topW.toFixed(2),bottomW:+this.bottomW.toFixed(2),z:+this.z.toFixed(3),vision:+this.v.toFixed(3),edge:+edge(this.err).toFixed(4),stageX:+this.stageX.toFixed(5),stageY:+this.stageY.toFixed(5),stageTheta:+this.stageTheta.toFixed(6),phase:this.phase});}
 trip(code,msg,stop=false){if(['ALARM','STOPPED','COMPLETE','READY'].includes(this.phase))return;this.alarm=code;this.reason=msg;this.topW=this.bottomW=this.forceCmd=0;this.paused=false;this.transition(stop?'STOPPED':'ALARM');this.log(`${code} — ${msg}`,'ALARM');this.sample();}
 inject(f){if(!this.running||['ALARM','STOPPED','COMPLETE'].includes(this.phase))return;switch(f){case 'door':this.door=false;this.trip('E101','도어 열림: 히터 및 구동 차단');break;case 'coolant':this.coolant=false;this.trip('E102','냉각수 유량 부족: 가열 차단');break;case 'vacuum':this.upperVac=false;this.trip('E103','상부 진공 손실: 공정 중단');break;case 'vision':this.trip('E104','피듀셜 검출 실패: 접합 금지');break;case 'park':this.trip('E105','비전 후퇴 확인 실패: Z축 하강 금지');break;case 'overforce':this.force=55;this.metrics.maxForce=Math.max(this.metrics.maxForce,55);this.trip('E106','가상 로드셀 55 N: 하중 한계 초과');break;case 'overtemp':this.trip('E107','가상 상부 센서 410 °C: 과온 보호');break;case 'estop':this.trip('E000','비상정지: 출력 차단, 축 위치 유지');break;}}
 step(dt=DT){if(!this.running||this.paused)return;this.time+=dt;this.elapsed+=dt;const r=this.recipe,p=this.phase;
  const faultAt={door:['PREHEAT',5],coolant:['PREHEAT',5],vacuum:['VACUUM',.5],vision:['ALIGN',.5],park:['VISION_OUT',1],overforce:['FORCE',.6],overtemp:['PREHEAT',5],estop:['APPROACH',1]};let fa=faultAt[r.fault];if(!this.faultUsed&&fa&&p===fa[0]&&this.elapsed>=fa[1]){this.faultUsed=true;this.inject(r.fault);}
  const active=!['ALARM','STOPPED','COMPLETE'].includes(this.phase), heat=active&&['PREHEAT','VISION_IN','ALIGN','VISION_OUT','APPROACH','FORCE','DWELL'].includes(this.phase);
  this.topW=heat?this.pt.update(r.top,this.top,dt,P.topLoss*(r.top-25)+P.topCold*(r.top-this.cold)+(this.contact?P.contact*(r.top-r.bottom):0)):0;
  this.bottomW=heat?this.pb.update(r.bottom,this.bottom,dt,P.bottomLoss*(r.bottom-25)+(this.contact?P.contact*(r.bottom-r.top):0)):0;
  let cross=this.contact?P.contact*(this.top-this.bottom):0, loss=P.topCold*(this.top-this.cold);
  this.top+=dt*(this.topW-P.topLoss*(this.top-25)-loss-cross)/P.topC;
  this.bottom+=dt*(this.bottomW-P.bottomLoss*(this.bottom-25)+cross)/P.bottomC;
  this.cold+=dt*(loss-(this.coolant?P.coldWater:.10)*(this.cold-25))/P.coldC;
  let sp=active&&['FORCE','DWELL','COOL'].includes(this.phase)?r.force:0;if(this.phase==='FORCE')sp*=Math.min(1,this.elapsed/3);
  this.forceCmd=sp?this.pf.update(sp,this.force,dt,sp):0;
  this.force+=dt*(this.forceCmd-this.force)/P.forceTau;
  this.metrics.maxTop=Math.max(this.metrics.maxTop,this.top);this.metrics.maxBottom=Math.max(this.metrics.maxBottom,this.bottom);this.metrics.maxCold=Math.max(this.metrics.maxCold,this.cold);this.metrics.maxForce=Math.max(this.metrics.maxForce,this.force);this.metrics.energy+=(this.topW+this.bottomW)*dt;
  if(active){if(this.top>405||this.bottom>205||this.cold>60)this.trip('E107','모델 온도 보호 한계 초과');else if(this.force>52)this.trip('E106','모델 하중 보호 한계 초과');}
  if(['ALARM','STOPPED'].includes(this.phase)){if(this.elapsed>=3){this.running=false;this.sample();}else this.periodic();return;}
  switch(this.phase){
   case 'CHECK':if(this.elapsed>=1)this.transition('VACUUM');break;
   case 'VACUUM':this.upperVac=this.lowerVac=true;if(this.elapsed>=1)this.transition('PREHEAT');break;
   case 'PREHEAT':if(Math.abs(this.top-r.top)<=2&&Math.abs(this.bottom-r.bottom)<=2)this.stable+=dt;else this.stable=0;if(this.stable>=3){this.metrics.preheat=this.time;this.transition('VISION_IN');}else if(this.elapsed>650)this.trip('E108','예열 안정화 시간 초과');break;
   case 'VISION_IN':this.v=Math.min(105,this.v+42*dt);if(this.v>=105)this.transition('ALIGN');break;
   case 'ALIGN':if(this.elapsed>=.7*(this.iterations+1)){let m=measure(this.err.x,this.err.y,this.err.theta,this.time);this.measure=m;let e=edge(m);this.log(`Fiducial ${this.iterations+1}: edge ${e.toFixed(3)} µm`);this.iterations++;if(e<=.8){this.aligned=true;this.metrics.alignment=e;this.transition('VISION_OUT');}else if(this.iterations>=12){this.trip('E104','정렬 수렴 실패');}else {let dx=m.x*.85,dy=m.y*.85,da=m.theta*.85;this.err.x-=dx;this.err.y-=dy;this.err.theta-=da;this.stageX+=dx/1000;this.stageY+=dy/1000;this.stageTheta+=da;}}break;
   case 'VISION_OUT':this.v=Math.max(0,this.v-42*dt);if(this.v<=0){if(!this.aligned)this.trip('E104','정렬 미완료');else this.transition('APPROACH');}break;
   case 'APPROACH':if(this.v>0.01||!this.aligned||!this.upperVac||!this.lowerVac){this.trip('E105','접근 허가 조건 불충족');break;}this.z=Math.min(80,this.z+20*dt);if(this.z>=80){this.contact=true;this.transition('FORCE');}break;
   case 'FORCE':if(Math.abs(this.force-r.force)<=.2&&Math.abs(this.top-r.top)<=2&&Math.abs(this.bottom-r.bottom)<=2)this.stable+=dt;else this.stable=0;if(this.stable>=1)this.transition('DWELL');else if(this.elapsed>180)this.trip('E109','접촉 후 레시피 안정화 실패');break;
   case 'DWELL':if(Math.abs(this.force-r.force)>.5||Math.abs(this.top-r.top)>3||Math.abs(this.bottom-r.bottom)>3){this.trip('E110','유지 구간 레시피 허용 범위 이탈');break;}this.metrics.dwell+=dt;if(this.metrics.dwell+1e-8>=r.dwell)this.transition('COOL');break;
   case 'COOL':if(this.top<=120&&this.bottom<=110)this.transition('RELEASE');else if(this.elapsed>1200)this.trip('E111','냉각 시간 초과');break;
   case 'RELEASE':if(this.force<.1){this.upperVac=false;this.dieBonded=true;this.contact=false;this.transition('RETURN');}break;
   case 'RETURN':this.z=Math.max(0,this.z-20*dt);if(this.z<=0){this.lowerVac=false;this.transition('COMPLETE');this.running=false;this.log('가상 레시피 완료. 실제 접합 품질은 미검증.','OK');this.sample();}break;
  }
  this.periodic();
 }
 periodic(){if(this.time+1e-7>=this.sampleAt){this.sample();this.sampleAt=Math.floor(this.time)+1;}}
 result(){return {phase:this.phase,alarm:this.alarm,time:this.time,metrics:{...this.metrics,energyWh:this.metrics.energy/3600},recipe:this.recipe,events:this.events,history:this.history};}
}
const api={Machine,PID,P,DT,phases,labels,defaults,faults,validate,measure,edge};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TCB=api;
})(typeof window!=='undefined'?window:globalThis);
