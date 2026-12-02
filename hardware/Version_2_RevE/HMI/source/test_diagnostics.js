const assert=require('node:assert/strict'),T=require('./model.js'),Q=require('./quality.js');
const tests=[];function check(name,fn){fn();tests.push({name,result:'PASS'});}
const sim=r=>Q.simulate({...T.defaults,...r});
check('low top attribution',()=>assert.match(sim({top:250}).verdict,/상부 저온.*접합 부족/));
check('low force attribution',()=>assert.match(sim({force:10}).verdict,/저하중.*접합 부족/));
check('short dwell attribution',()=>assert.match(sim({dwell:2}).verdict,/짧은 유지 시간.*접합 부족/));
check('high force risk',()=>assert.match(sim({force:50}).verdict,/범프 변형/));
check('high top risk',()=>assert.match(sim({top:380}).verdict,/열손상.*열응력/));
check('long dwell',()=>assert.match(sim({dwell:15}).verdict,/긴 유지 시간/));
check('E109 snapshot and heat balance',()=>{const v=sim({bottom:100});assert.equal(v.alarm,'E109');assert.equal(v.trip.phase,'FORCE');assert(v.trip.bottom>102);assert.equal(v.dose,null);assert.match(v.verdict,/하부 온도 초과/);assert(v.details.some(x=>x.includes('-18.75 W')));assert(v.trip.time<v.time);});
for(const [fault,code] of Object.entries({door:'E101',coolant:'E102',vacuum:'E103',vision:'E104',park:'E105',overforce:'E106',overtemp:'E107',estop:'E000'}))check('alarm '+code,()=>{const v=sim({fault});assert.equal(v.alarm,code);assert(v.reason&&v.trip&&v.details.length);assert.match(v.verdict,/공정 중단:/);assert.equal(v.dose,null);});
check('manual stop and reset',()=>{const m=new T.Machine();m.start(T.defaults);m.step();m.trip('S001','사용자 정지',true);while(m.running)m.step();assert.match(Q.assess(m).verdict,/사용자 정지/);m.reset();assert.equal(Q.assess(m).trip,null);});
console.log(JSON.stringify({summary:`${tests.length}/${tests.length} PASS`,tests},null,2));
