/* Presentation-only loader poses. Core process time is unchanged. */
(function(root){
const PARK=[250,-30,210],SUB=[120,-30,100],DIE=[380,-30,99.5],ST=[250,260,190],DT=[250,260,271.5];
const stages=[
 {label:'기판 트레이 접근 / 픽업',width:38,keys:[[0,PARK,5],[.25,[120,-30,210],5],[.65,SUB,5],[.8,SUB,0],[1,[120,-30,210],0]],pick:.8},
 {label:'기판 이송 / 진공 척 안착',width:38,keys:[[0,[120,-30,210],0],[.2,[250,-30,210],0],[.58,[250,260,210],0],[.75,ST,0],[.84,ST,5],[1,[250,-30,190],5]],release:.84},
 {label:'다이 트레이 접근 / 픽업',width:10,keys:[[0,[250,-30,190],5],[.25,[380,-30,190],5],[.65,DIE,5],[.8,DIE,0],[1,[380,-30,265],0]],pick:.8},
 {label:'다이 이송 / 상부 툴 인계',width:10,keys:[[0,[380,-30,265],0],[.2,[250,-30,265],0],[.58,[250,260,265],0],[.75,DT,0],[.84,DT,5],[1,[250,-30,271.5],5]],release:.84},
 {label:'로봇 원위치 복귀',width:10,keys:[[0,[250,-30,271.5],5],[1,PARK,5]]}
];
function mix(a,b,t){return a.map((v,i)=>v+(b[i]-v)*t);}
function pose(index,u){if(index<0)return {g:PARK.slice(),width:38,opening:5,sub:SUB.slice(),die:DIE.slice(),index:-1,label:'트레이 공급 대기',done:false};if(index>=stages.length)return {g:PARK.slice(),width:38,opening:5,sub:ST.slice(),die:DT.slice(),index:5,label:'로딩 완료 · 로봇 후퇴',done:true};let a=stages[index],keys=a.keys,g=keys[0][1],opening=keys[0][2];for(let j=1;j<keys.length;j++){if(u<=keys[j][0]){let t=(u-keys[j-1][0])/(keys[j][0]-keys[j-1][0]);t=Math.max(0,Math.min(1,t));t=t*t*(3-2*t);g=mix(keys[j-1][1],keys[j][1],t);opening=keys[j-1][2]+(keys[j][2]-keys[j-1][2])*t;break;}}let sub=index===0&&u>=a.pick?g:index===1?(u<a.release?g:ST):index>=2?ST:SUB;let die=index===2&&u>=a.pick?g:index===3?(u<a.release?g:DT):index>=4?DT:DIE;let width=a.width;if(index===2&&u<.25)width=38+(10-38)*(u/.25);if(index===4)width=10+(38-10)*u;return {g,width,opening,sub,die,index,label:a.label,done:false};}
function move(id,ls){let [x,y,z]=ls.g,dx=x-250,dz=z-210,ext=y+30,i=+id.slice(1,3);if([2,3,19].includes(i))return [dx,0,0];if([4,5].includes(i))return [dx,0,dz];if(i>=6&&i<=11)return [dx,ext*(i-6)/5,dz];if(i===12)return [dx,ext,dz];if(i===13)return [dx+(id.endsWith('_L')?-1:1)*(ls.width/2+1.5+ls.opening-25.5),ext,dz];return [0,0,0];}
function override(id,m){let ls=m.loader||pose(-1,0);if(id[0]==='L')return move(id,ls);if(!ls.done&&id.slice(0,3)==='S10')return ls.sub.map((v,i)=>v-ST[i]);if(!ls.done&&id.slice(0,3)==='H10')return ls.die.map((v,i)=>v-DT[i]);return null;}
root.Loader={pose,override,stages};
})(typeof window!=='undefined'?window:globalThis);
