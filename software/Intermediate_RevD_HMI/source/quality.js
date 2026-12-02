/* Educational relative process-exposure model, NOT a bond-strength or yield model. */
(function(root){'use strict';
const T=typeof module!=='undefined'&&module.exports?require('./model.js'):root.TCB;
const ref={top:300,bottom:150,force:30,dwell:5,interface:225,Ea:50000,R:8.314462618,dieArea:100};
const limits={lowDose:.75,highDose:1.5,highForce:40,highTop:350,highGradient:180,edge:1};
const storage=new WeakMap(), origReset=T.Machine.prototype.reset, origStep=T.Machine.prototype.step, origTrip=T.Machine.prototype.trip;
const trips=new WeakMap();
function blank(){return {seconds:0,dose:0,top:0,bottom:0,force:0,gradient:0,peakForce:0,peakTop:0,peakEdge:0};}
T.Machine.prototype.reset=function(){origReset.call(this);storage.set(this,blank());trips.delete(this);};
// Capture the trigger state BEFORE the alarm cuts power and cool-down changes readings.
T.Machine.prototype.trip=function(code,msg,stop=false){if(!['ALARM','STOPPED','COMPLETE','READY'].includes(this.phase)){trips.set(this,{phase:this.phase,time:this.time,elapsed:this.elapsed,top:this.top,bottom:this.bottom,cold:this.cold,force:this.force,topW:this.topW,bottomW:this.bottomW,z:this.z,vision:this.v,edge:T.edge(this.err),reason:msg});}return origTrip.call(this,code,msg,stop);};
T.Machine.prototype.step=function(dt=T.DT){const previous=this.metrics.dwell;origStep.call(this,dt);const d=this.metrics.dwell-previous;if(d>0){const a=storage.get(this),ti=(this.top+this.bottom)/2+273.15;const factor=Math.exp(ref.Ea/ref.R*(1/(ref.interface+273.15)-1/ti));a.seconds+=d;a.dose+=d/ref.dwell*factor*(Math.max(0,this.force)/ref.force);a.top+=d*this.top;a.bottom+=d*this.bottom;a.force+=d*this.force;a.gradient=Math.max(a.gradient,Math.abs(this.top-this.bottom));a.peakForce=Math.max(a.peakForce,this.force);a.peakTop=Math.max(a.peakTop,this.top);a.peakEdge=Math.max(a.peakEdge,T.edge(this.err));}};
const f=(v,d=1)=>Number.isFinite(v)?v.toFixed(d):'—';
function diagnose(m){
 const t=trips.get(m),r=m.recipe,P=T.P,code=m.alarm;
 const desc={E000:['비상정지 작동','비상정지 요청에 따라 가상 히터 및 구동 출력을 차단했습니다.'],S001:['사용자 정지','사용자가 공정 중 정지를 요청했습니다.'],E101:['도어 열림','도어 인터록이 해제되어 가열 및 구동을 금지했습니다.'],E102:['냉각수 유량 부족','냉각수 인터록으로 가열을 차단했습니다.'],E103:['진공 흡착 실패','상부 칩 고정이 유지되지 않아 공정을 중단했습니다.'],E104:['비전 정렬 실패','피듀셜 검출 또는 정렬 수렴 조건을 만족하지 못해 접합을 금지했습니다.'],E105:['Z축 접근 인터록','비전 후퇴·정렬·진공 조건을 확인하지 못해 Z축 접근을 금지했습니다.'],E106:['과하중 보호','하중 보호 조건이 작동했습니다. 칩 및 범프 손상 위험을 방지하기 위한 정지입니다.'],E107:['과온 보호','온도 보호 조건이 작동했습니다. 열손상 및 장비 과열 위험을 방지하기 위한 정지입니다.'],E108:['예열 안정화 실패','예열 단계에서 상·하부 목표 온도 ±2 °C를 3초 연속 유지하지 못했습니다.'],E109:['접촉 후 안정화 실패','접촉 후 온도 ±2 °C 및 하중 ±0.2 N을 1초 연속 만족하지 못해 유지 단계로 진입하지 못했습니다.'],E110:['접합 유지 조건 이탈','유지 단계의 온도 ±3 °C 또는 하중 ±0.5 N 허용 범위를 벗어났습니다.'],E111:['냉각 시간 초과','1200초 이내 상부 ≤120 °C 및 하부 ≤110 °C 조건을 만족하지 못했습니다.'],E999:['계산 시간 한계','모델 계산 한계에 도달했습니다.']};
 const [title,explanation]=desc[code]||['공정 중단','장비 이벤트 로그를 확인하세요.'];
 const details=[explanation];let cause=title;
 if(t){
  const topErr=t.top-r.top,botErr=t.bottom-r.bottom,forceErr=t.force-r.force;
  if(['E108','E109','E110'].includes(code)){
   const tol=code==='E110'?3:2,ftol=code==='E110'?.5:.2;
   const bad=[];if(Math.abs(topErr)>tol)bad.push('상부 온도 '+(topErr>0?'초과':'부족'));if(Math.abs(botErr)>tol)bad.push('하부 온도 '+(botErr>0?'초과':'부족'));if(code!=='E108'&&Math.abs(forceErr)>ftol)bad.push('하중 '+(forceErr>0?'초과':'부족'));
   if(bad.length)cause=bad.join(' · ')+' / '+title;
   details.push(`정지 순간: 상부 ${f(t.top)} / 목표 ${r.top} °C, 하부 ${f(t.bottom)} / 목표 ${r.bottom} °C, 하중 ${f(t.force,2)} / 목표 ${r.force} N.`);
   if(code!=='E108'){
    const bottomRequired=P.bottomLoss*(r.bottom-P.ambient)+P.contact*(r.bottom-r.top);
    if(bottomRequired<0){details.push(`모델 원인: 접촉 후 상부에서 하부로 전달되는 열이 하부 방열량보다 큽니다. 목표 온도에서 하부 순필요 출력은 ${f(bottomRequired,2)} W로 음수이며, 현재 하부 히터는 0~${P.maxPower} W만 공급하고 능동 냉각은 하지 못합니다.`);if(botErr>tol)cause='하부 온도 초과(접촉 열유입) / '+title;}
   }
  }else if(code==='E106')details.push(`정지 순간 모델 하중 ${f(t.force,2)} N (보호 한계 52 N).`);
  else if(code==='E107')details.push(`정지 순간 모델 온도: 상부 ${f(t.top)} °C, 하부 ${f(t.bottom)} °C, 냉각판 ${f(t.cold)} °C. 오류 주입 시에는 가상 센서 신호가 실제 모델 온도와 다를 수 있습니다.`);
  else if(code==='E105')details.push(`정지 순간 비전 이동량 ${f(t.vision,2)} mm, Z축 하강량 ${f(t.z,2)} mm.`);
  else if(code==='E111')details.push(`정지 순간 상부 ${f(t.top)} °C, 하부 ${f(t.bottom)} °C.`);
 }
 return {cause,reason:m.reason||t?.reason||title,details,trip:t||null};
}
function assess(m){
 const a=storage.get(m)||blank(),complete=m.phase==='COMPLETE'&&!m.running,flags=[],details=[];const valid=complete&&a.seconds>0;
 const v={phase:m.phase,alarm:m.alarm,recipe:{...m.recipe},time:m.time,energyWh:m.metrics.energy/3600,dwell:a.seconds,meanTop:a.seconds?a.top/a.seconds:null,meanBottom:a.seconds?a.bottom/a.seconds:null,meanForce:a.seconds?a.force/a.seconds:null,interfaceProxy:a.seconds?(a.top+a.bottom)/(2*a.seconds):null,pressure:a.seconds?a.force/a.seconds/ref.dieArea:null,gradient:a.seconds?a.gradient:null,edge:a.seconds?a.peakEdge:null,dose:valid?a.dose:null,flags,details,verdict:'미평가',severity:'neutral',reason:'',trip:null};
 if(!valid){if(m.phase==='ALARM'||m.phase==='STOPPED'){const d=diagnose(m);v.verdict='공정 중단: '+d.cause;v.reason=d.reason;v.trip=d.trip;v.details=d.details;v.severity='alarm';}else v.verdict=complete?'유지 데이터 없음':'공정 미완료';return v;}
 const r=m.recipe;
 // Attribute low exposure using material-independent, reference-relative factors; not validated defect thresholds.
 if(v.dose<limits.lowDose){
  const factors=[['상부 저온',Math.exp(ref.Ea/ref.R*(1/(ref.interface+273.15)-1/((v.meanTop+ref.bottom)/2+273.15))),`상부 설정 ${r.top} °C (기준 ${ref.top} °C)`,'계면 열활성화 감소로 불완전 접합 가능성'],['하부 저온',Math.exp(ref.Ea/ref.R*(1/(ref.interface+273.15)-1/((ref.top+v.meanBottom)/2+273.15))),`하부 설정 ${r.bottom} °C (기준 ${ref.bottom} °C)`,'예열 부족에 따른 계면 온도 감소 및 불완전 접합 가능성'],['저하중',v.meanForce/ref.force,`하중 설정 ${r.force} N (기준 ${ref.force} N)`,'계면 밀착 부족으로 미접합 가능성'],['짧은 유지 시간',a.seconds/ref.dwell,`유지 설정 ${r.dwell} s (기준 ${ref.dwell} s)`,'계면 반응·확산 시간 부족 가능성']];
  const contributors=factors.filter(x=>x[1]<.95).sort((a,b)=>a[1]-b[1]);
  flags.push((contributors.length?contributors.map(x=>x[0]).join('·')+' / ':'')+'접합 부족 주의');
  details.push(`접합 노출 지수 ${f(v.dose,3)} < ${limits.lowDose}. ${contributors.length?'기준 대비 노출 감소에 기여하는 변수:':'복합 조건으로 접합 노출이 부족합니다.'}`);
  for(const x of contributors)details.push(x[2]+': '+x[3]+'.');
 }
 if(v.dose>limits.highDose){const causes=[];if(r.top>ref.top+5)causes.push('상부 고온');if(r.bottom>ref.bottom+5)causes.push('하부 고온');if(r.force>ref.force+1)causes.push('높은 하중');if(r.dwell>ref.dwell+.25)causes.push('긴 유지 시간');flags.push((causes.length?causes.join('·')+' / ':'')+'과도한 접합 노출 주의');details.push(`접합 노출 지수 ${f(v.dose,3)} > ${limits.highDose}. 소재에 따라 과도한 계면 반응 또는 변형이 발생할 가능성이 있으나 본 지수로 실제 손상을 확정할 수 없습니다.`);}
 if(m.metrics.maxForce>limits.highForce){flags.push('높은 하중 / 범프 변형·칩 손상 주의');details.push(`최대 하중 ${f(m.metrics.maxForce,2)} N > 교육용 주의 기준 ${limits.highForce} N. 국부 압착 응력에 의해 범프 변형 또는 칩 손상 위험이 증가할 수 있습니다.`);}
 if(m.metrics.maxTop>limits.highTop){flags.push('높은 상부 온도 / 열손상 주의');details.push(`최대 상부 온도 ${f(m.metrics.maxTop)} °C > ${limits.highTop} °C. 소재에 따라 열손상 및 과도한 계면 반응 위험이 있습니다.`);}
 if(v.gradient>limits.highGradient){flags.push('큰 온도차 / 열응력·휨 주의');details.push(`유지 중 최대 상·하부 온도차 ${f(v.gradient)} K > ${limits.highGradient} K. 열팽창 불일치에 따른 열응력 및 휨 위험이 있을 수 있습니다.`);}
 if(v.edge>limits.edge){flags.push('정렬 목표 이탈 / 패드 미스매치 주의');details.push(`유지 중 edge error ${f(v.edge,3)} µm > ${limits.edge} µm. 범프와 패드의 위치 불일치 위험이 있습니다.`);}
 v.verdict=flags.length?flags.join(' · '):'교육용 기준 범위 (주의 조건 없음)';v.severity=flags.length?'warn':'good';
 if(!flags.length)details.push('모델의 설정된 주의 조건을 만족합니다. 실제 접합 합격이나 강도를 보장하지 않습니다.');return v;
}
function simulate(recipe){const m=new T.Machine();m.start(recipe);for(let i=0;i<25000&&m.running;i++)m.step();if(m.running)throw Error('계산 한계 초과');return assess(m);}
const presets=[['기준',{}],['상부 저온',{top:250}],['하부 저온',{bottom:100}],['저하중',{force:10}],['짧은 유지',{dwell:2}],['고하중',{force:50}],['고온',{top:380}],['긴 유지',{dwell:15}],['큰 초기 오차',{x:60,y:-60,theta:.2}],['비전 실패',{fault:'vision'}]];
const api={ref,limits,assess,simulate,presets};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TCBQuality=api;
})(typeof window!=='undefined'?window:globalThis);
