const assert=require('node:assert/strict');
const {trailBirth,billboardTrailVertices,cylinderVertices,splineVertices}=require('../web/ribbon-geometry.cjs');
const oracle=require('../reverse/evidence/trail-uv-oracle.json');
const I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],value=(v,d)=>v??d;
const p={ribbonType:0,ribbonSides:5,additionalFlags:8,flags:0xc080,cullType:0,speed:.01,yaw:0,pitch:0,
 size:[.4,.2,.2],rotation:[0,0,0],baseColoring:[60,137,253,255],centerColoring:[99,141,247,150],tipColoring:[205,220,248,150],
 sizeMiddleTime:.996,alphaMiddleTime:.996,colorMiddleTime:.5};
for(const {constants} of oracle.cases)for(const t of [0,.125,.5,.9,1]){
 const q=trailBirth(p,I,value),chain=[{...q,pos:[0,1,0],age:t,lifetime:1},{...q,pos:[0,0,0],age:0,lifetime:1}];
 const expected=1-(constants[1]*t+constants[2]);
 for(const build of [billboardTrailVertices,cylinderVertices]){
  const data=build(p,chain,I,[0,0,1]);assert.equal(data[4],expected);assert.equal(data[10],expected);
  assert.equal(data[data.length-1],0);
 }
}
// An endpoint spline uses the explicit shader 1-age branch, not normal trail constants.
const cp=[[0,0,0],[0,1,0],[0,2,0],[0,3,0]];
const data=splineVertices(p,[{t:0,pos:cp[0]},{t:1,pos:cp[3]}],cp,[0,0,1],value);
assert.equal(data[4],1);assert.equal(data[data.length-1],0);
console.log('Trail UV: 15 native-constant cases for billboard/cylinder; spline branch preserved.');
