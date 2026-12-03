const assert=require('node:assert/strict');
const {skinVertex,barycentric,buildFaces,sampleMesh}=require('../web/mesh-emission.cjs');
const oracle=require('../reverse/evidence/mesh-emission-oracle.json');
let maxError=0;
for(const c of oracle.cases){
 const raw=new Uint8Array(3*32),view=new DataView(raw.buffer);
 c.points.forEach((p,i)=>{p.forEach((v,k)=>view.setFloat32(i*32+k*4,v,true));c.weights.forEach((v,k)=>view.setUint8(i*32+12+k,v));[0,1,2,3].forEach((v,k)=>view.setUint8(i*32+16+k,v));});
 const skinned=c.points.map((_,i)=>skinVertex(view,i*32,0,oracle.palette));
 const actual=barycentric(...skinned,...c.samples);
 for(const [ours,want] of [[actual.pos,c.position],[actual.normal,c.normal]])for(let k=0;k<3;k++){const e=Math.abs(ours[k]-want[k]);maxError=Math.max(maxError,e);assert(e<5e-6,JSON.stringify({c,actual,e}));}
 const geometry={vertices:raw,vertexSize:32,triangles:[0,1,2],regions:[{firstVertexIndex:0,verticesCount:3,firstTriangleIndex:0,triangleIndicesCount:3,firstBoneLookupIndex:0}]};
 const faces=buildFaces(geometry,[0]);assert.equal(faces.length,1);
 const rng=[.5,...c.samples];assert.deepEqual(sampleMesh(geometry,faces,oracle.palette,()=>rng.shift()),actual);
 assert.equal(sampleMesh(geometry,[],oracle.palette,()=>0),null);
}
console.log(JSON.stringify({passed:true,originalMachineCodeCases:oracle.cases.length,maxError}));
