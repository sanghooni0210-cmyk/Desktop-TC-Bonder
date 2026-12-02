const {Machine,defaults,P,DT}=require('./hmi_model');const fs=require('fs'),path=require('path');
const out=path.join(__dirname,'../data');let results=[];
for(const [name,top,bottom] of [['baseline',300,150],['max_setpoints',400,200],['low_preheat',300,100],['boundary',300,125],['high_top',380,150]]){
 const m=new Machine();m.start({...defaults,top,bottom});let states=[];while(m.running&&m.time<3000){m.step();if(!states.length||states.at(-1).phase!==m.phase)states.push({phase:m.phase,time:m.time,top:m.top,bottom:m.bottom,topW:m.topW,bottomW:m.bottomW,cold:m.cold});}
 let r=m.result();results.push({name,top,bottom,phase:r.phase,alarm:r.alarm,time:r.time,metrics:r.metrics,states});fs.writeFileSync(path.join(out,name+'.csv'),Object.keys(r.history[0]).join(',')+'\n'+r.history.map(x=>Object.values(x).join(',')).join('\n'));
}fs.writeFileSync(path.join(out,'hmi_runs.json'),JSON.stringify({parameters:P,dt:DT,runs:results},null,2));
