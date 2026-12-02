/* Virtual inspection: qualitative illustrations and model-based recipe grid. No empirical defect prediction. */
(function(root){'use strict';
const T=typeof module!=='undefined'&&module.exports?require('./model.js'):root.TCB;
const Q=typeof module!=='undefined'&&module.exports?require('./quality.js'):root.TCBQuality;
function thermal(r){const p=T.P, b=r.bottom,t=r.top;const cold=(p.topCold*t+p.coldWater*p.ambient)/(p.topCold+p.coldWater);const topW=p.topLoss*(t-p.ambient)+p.topCold*(t-cold)+p.contact*(t-b);const bottomW=p.bottomLoss*(b-p.ambient)+p.contact*(b-t);return {topW,bottomW,cold,minimumBottom:(p.contact*t+p.bottomLoss*p.ambient)/(p.contact+p.bottomLoss),feasible:topW>=0&&topW<=p.maxPower&&bottomW>=0&&bottomW<=p.maxPower};}
function inspect(r){if(!r)return {kind:'empty',title:'케이스를 선택하세요',note:'비교표의 케이스를 선택하면 해당 모델 결과에 맞는 단면 모식도가 표시됩니다.',mechanisms:[]};
 if(r.phase!=='COMPLETE'||r.dose===null)return {kind:'alarm',title:'공정 중단 — 접합 상태 미판정',note:r.verdict,mechanisms:r.details||[]};
 let types=[];if(r.dose<Q.limits.lowDose)types.push('weak');if(r.flags.some(f=>f.includes('범프 변형')))types.push('compression');if(r.flags.some(f=>/열손상|열응력|휨/.test(f)))types.push('thermal');if(r.edge>Q.limits.edge)types.push('alignment');if(r.dose>Q.limits.highDose)types.push('exposure');
 return {kind:types[0]||'reference',types:types.length?types:['reference'],title:r.verdict,note:'가상 위험에 대응하는 예시 단면입니다. 실제 SEM 영상, 보이드율, 균열, 전기적 불량 또는 접합 강도 측정값이 아닙니다.',mechanisms:r.details||[]};}
const axes={force:{label:'하중 (N)',values:[10,20,30,40,50]},bottom:{label:'하부 설정 (°C)',values:[75,100,125,150,175,200]},dwell:{label:'유지 시간 (s)',values:[1,2,5,10,15]}};
const tops=[200,225,250,275,300,325,350,375,400];
function grid(base,axis){if(!axes[axis])throw Error('Unknown axis');const r=T.validate({...base,fault:'none'});return axes[axis].values.map(y=>tops.map(x=>({...r,top:x,[axis]:y})));}
function cell(recipe){const result=Q.simulate(recipe),heat=thermal(recipe);return {recipe,result,heat,status:result.phase==='COMPLETE'?(result.severity==='good'?'good':'warn'):'alarm'};}
const api={thermal,inspect,axes,tops,grid,cell};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TCBInspection=api;
})(typeof window!=='undefined'?window:globalThis);
