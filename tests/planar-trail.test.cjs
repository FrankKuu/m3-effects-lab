const assert=require('node:assert/strict');
const {trailBirth,planarTrailVertices}=require('../web/ribbon-geometry.cjs');
const section=require('../reverse/evidence/planar-section-oracle.json');
const widths=require('../reverse/evidence/cylinder-ribbon-oracle.json').widths;
const I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],value=(x,d)=>x??d;
const p={ribbonType:1,additionalFlags:8,flags:0x8000,cullType:0,speed:.5,yaw:0,pitch:0,
 size:[.6,.02,.02],rotation:[0,0,0],baseColoring:[255,255,255,255],centerColoring:[255,255,255,255],tipColoring:[255,255,255,255],sizeMiddleTime:.996,colorMiddleTime:.996,alphaMiddleTime:.996,rotationMiddleTime:.5};
assert.deepEqual(section.offsets,[[0,-1],[0,1]]);assert.deepEqual(section.uv,[1,0]);
for(const row of widths){
 const matrix=I.map((x,i)=>[0,5,10].includes(i)?row.scale:x),params={...p,size:row.sizes};
 const q=trailBirth(params,matrix,value),chain=[{...q,pos:[0,0,1],age:0,lifetime:1},{...q,pos:[0,0,0],age:0,lifetime:1}];
 const data=planarTrailVertices(params,chain,matrix),half=Math.abs(row.packed[0]*.5);
 assert.equal(data.length,66);
 for(let i=0;i<data.length;i+=11){assert.ok(Math.abs(Math.abs(data[i])-half)<1e-6);assert.equal(data[i+1],0);}
 assert.equal(data[3],1);assert.equal(data[14],0);
 const local=trailBirth({...params,additionalFlags:0},matrix,value);
 const localData=planarTrailVertices({...params,additionalFlags:0},[{...local,pos:[0,0,1/row.scale],age:0,lifetime:1},{...local,pos:[0,0,0],age:0,lifetime:1}],matrix);
 localData.forEach((x,i)=>assert.ok(Math.abs(x-data[i])<1e-6));
 // Once born in world space, subsequent emitter scale must not resize nodes.
 assert.deepEqual(planarTrailVertices(params,chain,I),data);
}
// A quarter turn rotates the plane around its tangent, not toward the camera.
const q=trailBirth({...p,rotation:[Math.PI/2,Math.PI/2,Math.PI/2]},I,value);
const data=planarTrailVertices(p,[{...q,pos:[0,0,1],age:0,lifetime:1},{...q,pos:[0,0,0],age:0,lifetime:1}],I);
assert.ok(Math.abs(data[0])<1e-6);assert.ok(Math.abs(Math.abs(data[1])-.15)<1e-6);
console.log('Planar section, native birth widths, local/world transforms and rotation passed.');
