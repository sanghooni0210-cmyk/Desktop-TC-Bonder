/* Change thermal capacity only; not a calibrated replacement of original HMI. */
const {Machine,defaults,P}=require('./hmi_model');const fs=require('fs'),path=require('path');
const out=path.join(__dirname,'../data');const cad=JSON.parse(fs.readFileSync(path.join(out,'cad_volumes.json')));const c=(id,rho,cp)=>cad[id].volume_mm3*1e-9*rho*cp;
const top=c('H05',8910,385)+c('H08',7800,460),bottom=c('S05',2700,896)+c('S08',2700,896);let result=[];
for (const [name,ct,cb] of [['original',55,180],['CAD block + tool/chuck only',top,bottom]]){P.topC=ct;P.bottomC=cb;for(const [t,b] of [[300,150],[400,200],[300,100]]){let m=new Machine();m.start({...defaults,top:t,bottom:b});while(m.running&&m.time<3000)m.step();let r=m.result();result.push({name,topC:ct,bottomC:cb,topSet:t,bottomSet:b,phase:r.phase,alarm:r.alarm,time:r.time,preheat:r.metrics.preheat,maxTop:r.metrics.maxTop,maxBottom:r.metrics.maxBottom,energyWh:r.metrics.energyWh});}}
fs.writeFileSync(path.join(out,'hmi_capacity_sensitivity.json'),JSON.stringify(result,null,2));
