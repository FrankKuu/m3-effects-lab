const assert=require('node:assert/strict');
const {lengthTrailState,supportsLengthTrail,trailBirth,billboardTrailVertices,cylinderVertices}=require('../web/ribbon-geometry.cjs');
const oracle=require('../reverse/evidence/length-trail-oracle.json');
const I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],value=(v,d)=>v??d;
const p={ribbonType:0,ribbonSides:5,cullType:1,additionalFlags:8,flags:0,size:[.15,.4,.1],rotation:[0,0,0],
 yaw:0,pitch:0,speed:3,baseColoring:[255,255,255,255],centerColoring:[255,255,255,255],tipColoring:[255,255,255,255],sizeMiddleTime:.2,sizeSmoothing:1};
assert.ok(supportsLengthTrail(p));
for(const flags of [0x200,0x2000,0x1000,2,4])assert.equal(supportsLengthTrail({...p,flags}),false);
for(const row of oracle.cases){
 const m=I.map((v,i)=>[0,5,10].includes(i)?v*row.scale:v);m.splice(12,3,...row.positions[0]);
 const born=trailBirth(p,m,value),chain=row.positions.map((pos,i)=>({...born,pos,age:row.ages[i],lifetime:1})).reverse();
 const result=lengthTrailState(p,chain,m,row.length);
 assert.ok(Math.abs(result.ageScale-row.ageScale)<4e-6,row.name);
 if(row.tailBirthTime){
  result.nodes[0].pos.forEach((v,i)=>assert.ok(Math.abs(v-row.tail[i])<1e-6));
  assert.ok(Math.abs(result.nodes[0].age-(10-row.tailBirthTime))<1e-6);
  assert.equal(result.nodes[0].normalizedAge,1);
 }
 for(const build of [billboardTrailVertices,cylinderVertices]){
  const vertices=build(p,result.nodes,m,[0,0,1]);
  assert.equal(vertices[4],result.nodes[0].normalizedAge);assert.equal(vertices[10],vertices[4]);
  assert.equal(vertices[vertices.length-1],0);
 }
 // Physics lifetime is irrelevant for this branch, including a shorter authored lifespan.
 assert.deepEqual(lengthTrailState(p,chain.map(q=>({...q,lifetime:.05})),m,row.length).nodes.map(q=>q.normalizedAge),result.nodes.map(q=>q.normalizedAge));
}
// Retain one sample beyond the cutoff; do not rewrite simulation positions.
const chain=[3,2,1,0].map(y=>({pos:[0,y,0],age:y/3})),saved=JSON.stringify(chain);
const trimmed=lengthTrailState(p,chain,I,1.5);assert.equal(trimmed.keepFrom,1);assert.equal(JSON.stringify(chain),saved);
// Before the trail reaches its full length, it must not stretch the full gradient over it.
assert.ok(Math.abs(lengthTrailState(p,[{pos:[0,.3,0],age:.1},{pos:[0,0,0],age:0}],I,1.5).nodes[0].normalizedAge-.2)<1e-10);
assert.deepEqual(lengthTrailState(p,chain,I,0).nodes,[]);
console.log('Length trails: 5 native clipping/age-scale cases; 2 cross-sections; lifetime independence, startup and retained-boundary checks passed.');
