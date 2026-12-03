const assert=require('node:assert/strict');
const {lifeCurve,integrate,makeRandom}=require('../web/curves.cjs');
function near(a,b){assert.ok(Math.abs(a-b)<1e-8,`${a} != ${b}`);}
for(const mode of [0,1,2,3,4]){
  near(lifeCurve([2,7,3],0,.3,.08,mode),2);
  near(lifeCurve([2,7,3],1,.3,.08,mode),3);
  near(lifeCurve([2,7,3],.3,.3,.08,mode),7);
}
near(lifeCurve([0,10,0],.1,.4,0,1),1.5625);
near(lifeCurve([0,10,0],.3,.5,.2,3),10);
near(lifeCurve([0,10,0],.6,.5,.2,4),10);
const p={pos:[0,0,0],vel:[10,0,0],mass:1};
integrate(p,.1,[0,0,0],1000);near(p.vel[0],0);near(p.pos[0],0);
const q={pos:[0,0,0],vel:[0,0,0],mass:2};
integrate(q,.5,[0,0,-2],0,[1,0,0]);assert.deepEqual(q.pos,[.5,0,-.5]);
const a=makeRandom(7),b=makeRandom(7),c=makeRandom(8);
assert.deepEqual(Array.from({length:100},a),Array.from({length:100},b));assert.notEqual(a(),c());
console.log('Curve, Bezier midpoint, hold interval, drag cap, integration and replay tests passed.');
