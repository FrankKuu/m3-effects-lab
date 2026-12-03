const assert=require('node:assert/strict');
const {emissionDirection,packedSize,elementScale,emitterAxes,orientedAxes,tailAxes,terrainAxes}=require('../web/particle-geometry.cjs');
const oracle=require('./fixtures/particle-direction-oracle.json');
const close=(a,b,epsilon=2e-6)=>{assert.equal(a.length,b.length);a.forEach((x,i)=>assert.ok(Math.abs(x-b[i])<epsilon,`${a} != ${b}`));};
for(const v of oracle.cases)close(emissionDirection(v.angleX,v.angleY,v.phi,v.theta),v.direction);
// Emitter basis stays nondegenerate at zero velocity; normalizing removes bone scale.
const matrix=[0,2,0,0,-3,0,0,0,0,0,4,0,10,20,30,1];
const saved=emitterAxes(matrix);matrix[0]=2;matrix[1]=0;
let [a,b]=orientedAxes(saved,2,0);close(a,[0,2,0]);close(b,[-2,0,0]);
[a,b]=orientedAxes(saved,2,Math.PI/2);close(a,[2,0,0]);close(b,[0,2,0]);
// Official shader expectations: fixed ratio, velocity scaling, and early-life clamping.
const tail=(flags,speed=5,distance=100)=>tailAxes([0,0,speed],[0,1,0],.1,12,flags,speed,distance);
close(tail(0)[1],[0,0,6]);close(tail(0x100000)[1],[0,0,1.2]);
close(tail(0x40000,5,.2)[1],[0,0,.2]);close(tail(0x140000,5,.2)[1],[0,0,.04]);
assert.ok(tail(0x40000,0,0).flat().every(Number.isFinite));
// Official terrain-oriented shader: parallel direction falls back to X;
// row-vector rotation by +90 degrees turns that X direction toward -Y.
for(const direction of [[0,0,1],[0,0,0]]){
  const axes=terrainAxes(direction,[0,0,1],2,0);
  close(axes[0],[0,-2,0]);close(axes[1],[2,0,0]);
}
[a,b]=terrainAxes([0,0,1],[0,0,1],2,Math.PI/2);
close(a,[-2,0,0]);close(b,[0,-2,0]);
[a,b]=terrainAxes([0,3,4],[0,0,1],2,0);
close(a,[2,0,0]);close(b,[0,2,0]);
console.log(`Passed ${oracle.cases.length} original-machine-code direction fixtures and emitter/tail geometry regressions`);

const sizeOracle=require('../reverse/evidence/particle-size-oracle.json');
for(const row of sizeOracle.cases)close(row.values.map(v=>packedSize(v,row.ratio)),row.decoded,1e-12);
assert.equal(elementScale([0,2,0,0,-3,0,0,0,0,0,4,0,0,0,0,1]),4);
console.log(`Passed ${sizeOracle.cases.length} original-machine-code particle size packing fixtures`);

const {terrainDirectionInput,terrainDirectionAxes}=require('../web/particle-geometry.cjs');
const terrainOracle=require('../reverse/evidence/terrain-direction-oracle.json');
for(const row of terrainOracle.cases){
  const input=terrainDirectionInput(row.velocity,row.initialDirection,row.ratio);
  close(input.velocity,row.shaderVelocity.slice(0,3));
  assert.equal(input.ratio,row.packedRotation[0]/32);
}
// Shader projection retains the full speed for stretching, but removes Z from
// the two plane axes. Authored .4 becomes .375 after native short packing.
[a,b]=terrainDirectionAxes([0,3,4],[1,0,0],[0,0,1],2,.4);
close(a,[2,0,0]);close(b,[0,3.75,0]);
[a,b]=terrainDirectionAxes([0,0,0],[1,0,0],[0,0,1],2,.4);
close(a,[0,-2,0]);close(b,[.75,0,0]);
assert.ok(terrainDirectionAxes([0,0,2],[1,0,0],[0,0,1],2,.4).flat().every(Number.isFinite));
console.log(`Passed ${terrainOracle.cases.length} original uploader fixtures and terrain-direction projection cases`);
