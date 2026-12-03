const assert=require('node:assert/strict');
const {trailBirth,cylinderSection,cylinderVertices}=require('../web/ribbon-geometry.cjs');
const oracle=require('../reverse/evidence/cylinder-ribbon-oracle.json');
const value=(x,d)=>x??d,I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];
for(const row of oracle.sections){const out=cylinderSection(row.sides);assert.equal(out.length,row.offsets.length);out.forEach((q,i)=>{q.offset.forEach((x,k)=>assert.ok(Math.abs(x-row.offsets[i][k])<1e-6));assert.ok(Math.abs(q.uv-row.uv[i])<1e-7);});}
const p={ribbonType:2,ribbonSides:5,additionalFlags:8,flags:0xc080,worldForceChannelsCopy:64,cullType:0,yaw:0,pitch:0,speed:1,size:[6,2,2],rotation:[0,0,0],baseColoring:[255,255,255,255],centerColoring:[255,255,255,255],tipColoring:[255,255,255,255],sizeMiddleTime:.5,colorMiddleTime:.5,alphaMiddleTime:.5};
for(const row of oracle.widths){const m=I.map((x,i)=>[0,5,10].includes(i)?row.scale:x);const q=trailBirth({...p,size:row.sizes},m,value);q.sizes.forEach((x,i)=>assert.ok(Math.abs(x-row.packed[i])<1e-6));}
const m=I.map((x,i)=>[0,5,10].includes(i)?.1:x),q=trailBirth(p,m,value);
assert.deepEqual(q.up,[-1,-0,-0]);assert.deepEqual(q.vel,[0,0,.1]);assert.equal(q.mixed,true);
const chain=[{...q,pos:[0,0,1],age:0,lifetime:1},{...q,pos:[0,0,0],age:0,lifetime:1}],data=cylinderVertices(p,chain,m);
assert.equal(data.length/11,30);
for(let i=0;i<data.length;i+=11){assert.ok(Math.abs(Math.hypot(data[i],data[i+1])-.15)<1e-6);assert.ok([0,1].includes(data[i+2]));}
// Paused camera never enters cylindrical geometry; world-size is captured at birth.
const scaled=I.map((x,i)=>[0,5,10].includes(i)?10:x);assert.deepEqual(cylinderVertices(p,chain,scaled),data);
// Local ribbons apply the current emitter transform after constructing the circle.
const localP={...p,additionalFlags:0},local=trailBirth(localP,m,value);
const localData=cylinderVertices(localP,[{...local,pos:[0,0,10],age:0,lifetime:1},{...local,pos:[0,0,0],age:0,lifetime:1}],m);
localData.forEach((x,i)=>assert.ok(Math.abs(x-data[i])<1e-6));
assert.deepEqual(cylinderVertices({...p,ribbonSides:0},chain,m),[]);
console.log('Cylinder: 4 native cross-sections, 9 native width cases, radius/UV/seam/local/world assertions passed.');
