const assert=require('node:assert/strict');
const {trailBirth,billboardTrailVertices,rotate}=require('../web/ribbon-geometry.cjs');
const oracle=require('../reverse/evidence/billboard-section-oracle.json');
const widths=require('../reverse/evidence/cylinder-ribbon-oracle.json').widths;
const rotations=require('../reverse/evidence/ribbon-noise-oracle.json').rotations;
const I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],value=(v,d)=>v??d;
const p={ribbonType:0,additionalFlags:8,flags:0xc080,worldForceChannelsCopy:64,cullType:0,speed:0,yaw:0,pitch:0,size:[.5,.22,.22],rotation:[2,3,4],baseColoring:[255,255,255,255],centerColoring:[255,255,255,255],tipColoring:[255,255,255,0],sizeMiddleTime:.996,alphaMiddleTime:.4,colorMiddleTime:.4};
const q=trailBirth(p,I,value);assert.deepEqual(q.rotations,[0,0,0]);
const chain=[{...q,pos:[0,1,0],age:0,lifetime:1},{...q,pos:[0,0,0],age:0,lifetime:1}];
const data=billboardTrailVertices(p,chain,I,[0,0,1]);assert.equal(data.length,66);
for(let j=0;j<2;j++){
 assert.equal(data[j*11],oracle.offsets[j][1]*.125);
 assert.equal(data[j*11+3],oracle.uv[j]);
}
for(const row of widths){
 const m=I.map((x,i)=>[0,5,10].includes(i)?row.scale:x);
 const born=trailBirth({...p,size:row.sizes},m,value);
 const v=billboardTrailVertices(p,[{...born,pos:[0,1,0],age:0,lifetime:1},{...born,pos:[0,0,0],age:0,lifetime:1}],m,[0,0,1]);
 assert.ok(Math.abs(Math.abs(v[0])-row.packed[0]*.5)<1e-6);
}
// Common spawn directions are the third row of the independently executed native matrix.
for(const row of rotations){
 const born=trailBirth({...p,speed:1,yaw:row.angles[0],pitch:row.angles[1]},I,value);
 born.vel.forEach((v,k)=>assert.ok(Math.abs(v-row.matrix[6+k])<1e-6));
}
// Bone changes do not resize emitted world-space trail nodes.
assert.deepEqual(billboardTrailVertices(p,chain,I.map((x,i)=>[0,5,10].includes(i)?2:x),[0,0,1]),data);
// Local-space camera direction is transformed before constructing the facing section.
const m=[0,2,0,0,-3,0,0,0,0,0,4,0,3,5,7,1],localP={...p,additionalFlags:0};
const local=trailBirth(localP,m,value),v=billboardTrailVertices(localP,[{...local,pos:[0,1,0],age:0,lifetime:1},{...local,pos:[0,0,0],age:0,lifetime:1}],m,[0,0,1]);
assert.deepEqual(v.slice(0,3),[0,4.75,7]);
const degenerate=billboardTrailVertices(p,chain,I,[0,-1,0]);assert.ok(degenerate.every(Number.isFinite));
console.log('Billboard trail: native section, 9 width cases, 5 native direction cases, local/world/camera assertions passed.');
