/* Reproduce the development-stage gain/ramp change, using the same model and max recipe. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const current=require('./model.js');
const oldCode=fs.readFileSync(__dirname+'/model.js','utf8').replace('new PID(.8,.18,.015,0,60)','new PID(.35,1.2,.015,0,60)').replace('this.elapsed/3)','this.elapsed/2)');
const sandbox={module:{exports:{}}};vm.runInNewContext(oldCode,sandbox);
function run(t){let m=new t.Machine();m.start({...t.defaults,top:400,bottom:200,force:50});for(let i=0;i<25000&&m.running;i++)m.step();return {phase:m.phase,alarm:m.alarm,maxForce_N:m.metrics.maxForce,time_s:m.time};}
let before=run(sandbox.module.exports),after=run(current);assert.equal(before.alarm,'E106');assert.equal(after.phase,'COMPLETE');console.log(JSON.stringify({scope:'Reconstructed initial tuning versus final numerical model, not hardware tests',recipe:{top_C:400,bottom_C:200,force_N:50,dwell_s:5},before:{kp:.35,ki:1.2,kd:.015,ramp_s:2,...before},after:{kp:.8,ki:.18,kd:.015,ramp_s:3,...after}},null,2));
