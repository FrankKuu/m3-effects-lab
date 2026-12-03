const assert=require('node:assert/strict');
const {radialAcceleration}=require('../web/particle-forces.cjs');
const oracle=require('../reverse/evidence/radial-force-oracle.json');
let maxError=0;
for(const c of oracle.cases){
  const result=radialAcceleration({...c,type:1,shape:0},c.pos,c.mass,c.initial.slice());
  c.native.forEach((v,k)=>{
    const error=Math.abs(v-result[k]);maxError=Math.max(maxError,error);
    // Original RSQRTSS has up to ~0.04% relative error; JS uses exact sqrt.
    assert(error<.0005*Math.max(1,Math.abs(v)),JSON.stringify({c,result,error}));
  });
}
assert.deepEqual(radialAcceleration({type:1,shape:0,flags:13,radius:1,strength:-10,center:[0,0,0]},[0,0,0],1,[0,0,0]),[0,0,0]);
console.log(JSON.stringify({passed:true,nativeCases:oracle.cases.length,maxError}));
