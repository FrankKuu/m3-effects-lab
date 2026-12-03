const assert=require('node:assert/strict');
const {noise,rotate,controlPoints,bezier,splineSamples,splineVertices,splineDirection,contractedAge,usesGpuSpline}=require('../web/ribbon-geometry.cjs');
const oracle=require('../reverse/evidence/ribbon-noise-oracle.json');
let worst=0;
for(const c of oracle.cases){const e=Math.abs(noise(...c.input)-c.actual);worst=Math.max(worst,e);assert(e<2e-7,JSON.stringify({c,ours:noise(...c.input),e}));}
for(const c of oracle.rotations)for(let j=0;j<3;j++){const v=[0,0,0];v[j]=1;const result=rotate(v,...c.angles);for(let k=0;k<3;k++)assert(Math.abs(result[k]-c.matrix[j*3+k])<4e-7);}
const identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],end=identity.slice();end[13]=10;
const value=(x,d=0)=>x??d,p={flags:0x8000,size:[1,1,1],surfaceNoiseAmplitude:.2,surfaceNoiseNumberOfWaves:10,surfaceNoiseFrequency:20,surfaceNoiseScale:.1,baseColoring:[255,255,255,255],centerColoring:[255,255,255,255],tipColoring:[255,255,255,255]},ep={controlPoints:[[0,0,0],[0,0,1],[0,0,1],[0,0,0]],startTangentScale:2,endTangentScale:3};
const cp=controlPoints(p,ep,identity,end,value);assert.deepEqual(cp,[[0,0,0],[0,0,2],[0,10,3],[0,10,0]]);
assert.deepEqual(bezier(cp,0),cp[0]);assert.deepEqual(bezier(cp,1),cp[3]);
const samples=splineSamples(p,cp,identity,.43);assert.equal(samples.length,32);assert.deepEqual(samples[0].pos,cp[0]);assert.deepEqual(samples[31].pos,cp[3]);
assert.deepEqual(samples,splineSamples(p,cp,identity,.43));assert.notDeepEqual(samples,splineSamples(p,cp,identity,.46));
const data=splineVertices(p,samples,cp,[1,0,0],value);assert.equal(data.length,31*6*11);assert(data.every(Number.isFinite));
assert(Math.abs(Math.hypot(...data.slice(0,3).map((v,k)=>v-data[11+k]))-.5)<1e-6);
console.log(JSON.stringify({passed:true,noiseOracleCases:oracle.cases.length,maxNoiseError:worst,rotationOracleCases:oracle.rotations.length,segments:31}));

const endpoints=require('../reverse/evidence/ribbon-endpoint-oracle.json');
let maxDirectionError=0;
for(const c of endpoints.cases){
 const props={surfaceNoiseAmplitude:c.amplitude,flags:0};
 const samples=c.kind==='start'?[{t:c.t,pos:c.position},{t:c.t+1/31}]:c.kind==='end'?[{t:c.t-1/31},{t:c.t,pos:c.position}]:[{t:c.t-1/31},{t:c.t,pos:c.position},{t:c.t+1/31}];
 const d=splineDirection(props,samples,c.cp,c.kind==='start'?0:1);
 const raw=c.next.map((v,k)=>v-c.previous[k]),length=Math.hypot(...raw);
 const error=Math.max(...d.map((v,k)=>Math.abs(v-raw[k]/length)));
 maxDirectionError=Math.max(maxDirectionError,error);assert(error<2e-5,JSON.stringify({c,error}));
}
for(const c of endpoints.gpu)assert.equal(contractedAge(c.t),c.contracted);
assert(usesGpuSpline({surfaceNoiseAmplitude:.001}));assert(!usesGpuSpline({flags:0x200}));
// Real Alarak geometry: short vertical control vectors must not turn endpoint
// cross-sections into the beam direction. Original extrapolation and .0001 clamp fail.
const beamCP=[[0,0,0],[0,0,.01],[0,-3.2,.01],[0,-3.2,0]];
for(const amplitude of [0,.1]){
 const props={...p,surfaceNoiseAmplitude:amplitude};
 const rows=splineSamples(props,beamCP,identity,.43);
 for(const i of [0,31]){
  const dir=splineDirection(props,rows,beamCP,i);
  assert(-dir[1]>.9,JSON.stringify({amplitude,i,dir}));
  assert.deepEqual(rows[i].pos,beamCP[i?3:0]);
 }
}
console.log(JSON.stringify({passed:true,cpuEndpointOracleCases:endpoints.cases.length,gpuContractionOracleCases:endpoints.gpu.length,maxDirectionError}));
