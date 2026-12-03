const assert=require('node:assert/strict');
const {quat,mat3}=require('gl-matrix');
const {uvMatrix,billboardBasis}=require('../web/model-transforms.cjs');
const fixture=require('../reverse/evidence/beacon-transform-oracle.json');
const close=(a,b,e=2e-5)=>a.forEach((v,i)=>assert.ok(Math.abs(v-b[i])<e,`${i}: ${v} != ${b[i]}`));
for(const v of fixture.uv){
 const rows=uvMatrix(v.offset,v.angle,v.tile),m=v.matrix;
 close(rows[0],[m[0],m[4],m[8],m[12]]);close(rows[1],[m[1],m[5],m[9],m[13]]);
}
for(const v of fixture.billboard){
 const d=v.position.map((p,i)=>p-v.eye[i]),n=Math.hypot(...d);
 const basis=billboardBasis(v.eye,v.position,v.up,d.map(x=>x/n),v.lookAt);
 close(basis,v.basis);
 const q=quat.normalize(quat.create(),quat.fromMat3(quat.create(),basis));quat.mul(q,q,v.rotation);
 close(mat3.fromQuat(mat3.create(),q),mat3.fromQuat(mat3.create(),v.quaternion));
}
assert.equal(billboardBasis([0,0,0],[0,0,1],[0,0,1],[0,0,1],true),null);
console.log(`Passed ${fixture.uv.length} UV matrices and ${fixture.billboard.length} BBSC bases/quaternions from original instructions`);
