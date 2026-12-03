// SC2Editor 96516: docs/SPLINE_RIBBONS.md. Noise oracle executes the original code.
const {permutation:P,gradients:G,seed}=require('./ribbon-noise-table.json');
const {lifeCurve,clamp}=require('./curves.cjs');
const RIBBON_REVISION='official-planar-trails-20261002';
const f=Math.fround,add=(a,b)=>f(f(a)+f(b)),sub=(a,b)=>f(f(a)-f(b)),mul=(a,b)=>f(f(a)*f(b));
const lerp=(a,b,t)=>add(a,mul(t,sub(b,a)));
function noise(x,y,z){
 const q=[x,y,z].map(v=>add(v,4096)),b=q.map(v=>Math.trunc(v)&255),r=q.map(v=>sub(v,Math.trunc(v)));
 const smooth=r.map(v=>mul(mul(v,v),sub(3,add(v,v))));
 const ix=[P[(b[0]+seed)&255]+seed,P[(b[0]+1+seed)&255]+seed];
 const hash=[P[(ix[0]+b[1])&255],P[(ix[1]+b[1])&255],P[(ix[0]+b[1]+1)&255],P[(ix[1]+b[1]+1)&255]];
 const dot=(h,dx,dy,dz)=>{const g=G[h];return add(add(mul(dy,g[1]),mul(dx,g[0])),mul(dz,g[2]));};
 const plane=k=>{const zz=(b[2]+k)&255,dz=sub(r[2],k);return lerp(lerp(dot(hash[0]+zz,r[0],r[1],dz),dot(hash[1]+zz,sub(r[0],1),r[1],dz),smooth[0]),lerp(dot(hash[2]+zz,r[0],sub(r[1],1),dz),dot(hash[3]+zz,sub(r[0],1),sub(r[1],1),dz),smooth[0]),smooth[1]);};
 return lerp(plane(0),plane(1),smooth[2]);
}
const transform=(v,m,w=1)=>[m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+w*m[12],m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+w*m[13],m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+w*m[14]];
const normalize=v=>{const n=Math.hypot(...v);return n>1e-10?v.map(x=>x/n):[0,0,0];};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function rotate(v,a,b){
 a*=Math.PI/180;b*=Math.PI/180;
 const x=Math.cos(b)*v[0]+Math.sin(b)*v[2],z=-Math.sin(b)*v[0]+Math.cos(b)*v[2];
 return [x,Math.cos(a)*v[1]-Math.sin(a)*z,Math.sin(a)*v[1]+Math.cos(a)*z];
}
function controlPoints(p,e,start,end,value){
 const cp=e.controlPoints,angles=o=>p.flags&0x8000?[value(o.yaw),value(o.pitch)]:[value(o.pitch),value(o.yaw)];
 const a=angles(p),b=angles(e);
 return [transform(cp[0],start),transform(rotate(cp[1].map(x=>x*value(e.startTangentScale,1)),...a),start),transform(rotate(cp[2].map(x=>x*value(e.endTangentScale,1)),...b),end),transform(rotate(cp[3],...b),end)];
}
function bezier(cp,t){const u=1-t;return [0,1,2].map(k=>u*u*u*cp[0][k]+3*t*u*u*cp[1][k]+3*u*t*t*cp[2][k]+t*t*t*cp[3][k]);}
function tangent(cp,t){const u=1-t;return normalize([0,1,2].map(k=>(cp[1][k]-cp[0][k])*u*u+2*(cp[2][k]-cp[1][k])*t*u+(cp[3][k]-cp[2][k])*t*t));}
// 1db1320: explicit CPU flag wins; surface noise <= 0.001 permits GPU spline.
const usesGpuSpline=p=>!(p.flags&0x200)&&(p.surfaceNoiseAmplitude||0)<=f(.001);
// 1c58640 vertex.y/w, consumed by ribbon.fx contracted hodograph.
const contractedAge=t=>add(mul(t,.99),.005);
function splineDirection(p,samples,cp,i){
 const q=samples[i];
 if(usesGpuSpline(p))return tangent(cp,clamp(contractedAge(q.t)));
 // 1c56690 / 1c571d0 supply undisturbed adjacent nodes, reflecting a missing
 // neighbor about the current (possibly noisy) position. Never extend Bezier t.
 const prev=i?bezier(cp,samples[i-1].t):null;
 const next=i+1<samples.length?bezier(cp,samples[i+1].t):null;
 const a=prev||q.pos.map((v,k)=>2*v-next[k]);
 const b=next||q.pos.map((v,k)=>2*v-prev[k]);
 return normalize(b.map((v,k)=>v-a[k]));
}
function splineSamples(p,cp,start,time){
 // The noisy legacy spline path allocates 32 points (1be42d0); RIB.divisions isn't its point count.
 const count=32,out=[];
 for(let i=0;i<count;i++){
  const t=i/(count-1),pos=bezier(cp,t),amp=usesGpuSpline(p)?0:(p.surfaceNoiseAmplitude||0),edge=p.surfaceNoiseScale||0;
  let strength=amp;if(t<edge)strength*=t/edge;else if(edge&&1-edge<t)strength*=(1-t)/edge;
  if(strength){const displacement=transform([0,.33,.66].map(z=>strength*noise(t*p.surfaceNoiseNumberOfWaves,time*p.surfaceNoiseFrequency,z)),start,0);for(let k=0;k<3;k++)pos[k]+=displacement[k];}
  out.push({t,pos});
 }
 return out;
}
function splineVertices(p,samples,cp,cameraNormal,value,scale=1){
 const sizes=value(p.size,[0,0,0]),colors=[p.baseColoring,p.centerColoring,p.tipColoring].map(c=>value(c)),data=[];
 const rows=samples.map((q,i)=>{
  const t=q.t;
  const dir=splineDirection(p,samples,cp,i);
  let side=normalize(cross(dir,cameraNormal.map(v=>-v)));
  if(Math.hypot(...side)<1e-8)side=normalize(cross(dir,[0,0,1]));
  if(Math.hypot(...side)<1e-8)side=[1,0,0];
  const width=lifeCurve(sizes,t,p.sizeMiddleTime,p.sizeMiddleHoldTime,p.sizeSmoothing)*.25*scale;
  const color=[0,1,2,3].map(k=>clamp(lifeCurve(colors.map(c=>c[k]/255),t,k===3?p.alphaMiddleTime:p.colorMiddleTime,k===3?p.alphaMiddleHoldTime:p.colorMiddleHoldTime,p.colorSmoothing)));
  // EmitRibbonUV uses internalUV.yx; cross-section -1 maps to 1, +1 maps to 0.
  return [-1,1].map((sign,j)=>[...q.pos.map((v,k)=>v+sign*side[k]*width),1-j,1-t,...color,1-j,1-t]);
 });
 for(let i=1;i<rows.length;i++)for(const [row,j] of [[i-1,0],[i-1,1],[i,1],[i-1,0],[i,1],[i,0]])data.push(...rows[row][j]);
 return data;
}
// 1be2100 captures width and orientation at birth; ribbon.fx halves width again.
function trailBirth(p,matrix,value){
 const world=!!(p.additionalFlags&8),m=world?matrix:[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];
 const angles=p.flags&0x8000?[value(p.yaw),value(p.pitch)]:[value(p.pitch),value(p.yaw)];
 const velocity=rotate([0,0,value(p.speed)],...angles);
 const scale=Math.max(...[0,4,8].map(i=>Math.hypot(m[i],m[i+1],m[i+2])));
 // Native sim selection (1db1320), excluding developer override globals.
 const legacy=!!(p.flags&0x200)||!!(p.localForceChannelsCopy||p.worldForceChannelsCopy)||!!(p.flags&0x1006)||(p.surfaceNoiseAmplitude||0)>f(.001);
 const mixed=legacy||!!(p.flags&0x2000)||p.cullType!==0;
 return {pos:transform([0,0,0],m),vel:transform(velocity,m,0),
  up:normalize(Array.from(m).slice(mixed?0:4,mixed?3:7).map(x=>mixed?-x:x)),
  mixed,sizes:value(p.size,[0,0,0]).map(x=>f(f(x*.5)*f(scale))),rotations:p.ribbonType===0?[0,0,0]:value(p.rotation,[0,0,0]),
  colors:[p.baseColoring,p.centerColoring,p.tipColoring].map(c=>value(c))};
}
function cylinderSection(sides){
 if(!Number.isInteger(sides)||sides<3||sides>256)return [];
 return Array.from({length:sides+1},(_,i)=>i===sides?{offset:[1,0],uv:1}:{offset:[Math.cos(i/sides*2*Math.PI),Math.sin(i/sides*2*Math.PI)],uv:i/sides});
}
function inverseDirection(v,m){
 const axes=[0,4,8].map(i=>Array.from(m).slice(i,i+3)),dot=(a,b)=>a.reduce((sum,x,i)=>sum+x*b[i],0);
 const reciprocal=[cross(axes[1],axes[2]),cross(axes[2],axes[0]),cross(axes[0],axes[1])],det=dot(axes[0],reciprocal[0]);
 return Math.abs(det)>1e-12?reciprocal.map(a=>dot(v,a)/det):v.slice();
}
// Non-endpoint age-cull ribbons: native GPURibbonValues.yz=(-1,1), so
// ribbon.fx computes 1-(-age+1)=age. Splines explicitly use 1-age instead.
// Length-cull nodes normalized below use their own age. Unsupported CPU modes
// still use the previous approximation until their UV generation is ported.
const trailV=(p,age)=>p.cullType===0?age:1-age;
// 1db1320 simulation 2: mixed GPU path, length-cull, no forces/noise/CPU override.
// Other simulation modes have different CPU age generation and remain separate.
const supportsLengthTrail=p=>p.cullType===1&&(p.ribbonType===0||p.ribbonType===2)&&!p.endPointValues?.length&&
 !(p.flags&0x3206)&&!(p.localForceChannelsCopy||p.worldForceChannelsCopy)&&(p.surfaceNoiseAmplitude||0)<=f(.001);
function lengthTrailState(p,chain,matrix,length){
 const scale=p.additionalFlags&8?Math.max(...[0,4,8].map(i=>Math.hypot(matrix[i],matrix[i+1],matrix[i+2]))):1;
 const maxLength=length*scale,origin=p.additionalFlags&8?transform([0,0,0],matrix):[0,0,0];
 if(!(maxLength>1e-8)||!chain.length)return {nodes:[],keepFrom:chain.length,ageScale:0,maxLength,clipped:false};
 let distance=0,prevPos=origin,prevAge=chain[chain.length-1].age,keepFrom=0,boundary=null;
 const newestAge=prevAge;
 for(let i=chain.length-1;i>=0;i--){
  const q=chain[i],segment=Math.hypot(...q.pos.map((v,k)=>v-prevPos[k]));
  if(distance+segment>=maxLength&&segment>1e-12){
   const u=(maxLength-distance)/segment;
   boundary={...q,pos:q.pos.map((v,k)=>prevPos[k]+u*(v-prevPos[k])),age:prevAge+u*(q.age-prevAge)};
   keepFrom=i;break;
  }
  distance+=segment;prevPos=q.pos;prevAge=q.age;
 }
 // 1c9ca30 normalizes time by the interpolated length boundary, not by lifespan.
 // During startup, only the populated fraction of the gradient is visible.
 const ageScale=boundary?(boundary.age>1e-10?1/boundary.age:0):
  (prevAge-newestAge>1e-10?distance/maxLength/(prevAge-newestAge):0);
 const nodes=(boundary?[boundary,...chain.slice(keepFrom+1)]:chain).map(q=>({...q,normalizedAge:clamp(q.age*ageScale)}));
 if(boundary)nodes[0].normalizedAge=1;
 return {nodes,keepFrom,ageScale,maxLength,clipped:!!boundary};
}
// Non-endpoint type 0: same native birth widths as cylinders, camera-facing section.
function billboardTrailVertices(p,chain,matrix,cameraNormal){
 if(chain.length<2)return [];
 const normal=p.additionalFlags&8?cameraNormal:inverseDirection(cameraNormal,matrix),data=[];
 const rows=chain.map((q,i)=>{
  const t=clamp(q.normalizedAge??q.age/q.lifetime),prev=chain[Math.max(0,i-1)].pos,next=chain[Math.min(chain.length-1,i+1)].pos;
  let tangent=next.map((v,k)=>v-prev[k]);
  if(!q.mixed&&Math.hypot(...q.vel)>1e-10)tangent=q.vel.map(v=>-v);
  tangent=Math.hypot(...tangent)>1e-10?normalize(tangent):[1,0,0];
  let side=cross(normal,tangent);side=Math.hypot(...side)>1e-10?normalize(side):[0,1,0];
  const width=lifeCurve(q.sizes,t,p.sizeMiddleTime,p.sizeMiddleHoldTime,p.sizeSmoothing)*.5;
  const color=[0,1,2,3].map(k=>clamp(lifeCurve(q.colors.map(c=>c[k]/255),t,k===3?p.alphaMiddleTime:p.colorMiddleTime,k===3?p.alphaMiddleHoldTime:p.colorMiddleHoldTime,p.colorSmoothing)));
  // 1c58080: offsets (0,-1),(0,+1) have cross-section UV 1,0.
  return [-1,1].map((sign,j)=>{
   let pos=q.pos.map((v,k)=>v+sign*side[k]*width);if(!(p.additionalFlags&8))pos=transform(pos,matrix);
   const v=q.normalizedAge===undefined?trailV(p,t):t;return [...pos,1-j,v,...color,1-j,v];
  });
 });
 for(let i=1;i<rows.length;i++)for(const [r,j] of [[i-1,0],[i-1,1],[i,1],[i-1,0],[i,1],[i,0]])data.push(...rows[r][j]);
 return data;
}
function orientedTrailVertices(p,chain,matrix,planar){
 // 1c58080: PLANAR uses the same (0,-1),(0,+1), UV 1,0 as BILLBOARD.
 const section=planar?[{offset:[0,-1],uv:1},{offset:[0,1],uv:0}]:cylinderSection(p.ribbonSides),data=[];if(chain.length<2||!section.length)return data;
 const safe=(v,fallback)=>Math.hypot(...v)>1e-10?normalize(v):fallback;
 const rows=chain.map((q,i)=>{
  const t=clamp(q.normalizedAge??q.age/q.lifetime),prev=chain[Math.max(0,i-1)].pos,next=chain[Math.min(chain.length-1,i+1)].pos;
  const tangent=safe(planar&&!q.mixed?q.vel.map(v=>-v):next.map((v,k)=>v-prev[k]),[1,0,0]);
  let binormal=q.mixed?q.up:safe(cross(tangent,q.up),[0,1,0]);
  let normal=safe(cross(tangent,binormal),[0,0,1]);
  const angle=lifeCurve(q.rotations,t,p.rotationMiddleTime,0,0),c=Math.cos(angle),s=Math.sin(angle);
  const spin=v=>{const cv=cross(tangent,v),dot=v.reduce((a,x,k)=>a+x*tangent[k],0);return v.map((x,k)=>x*c-cv[k]*s+tangent[k]*dot*(1-c));};
  binormal=spin(binormal);normal=spin(normal);
  const radius=lifeCurve(q.sizes,t,p.sizeMiddleTime,p.sizeMiddleHoldTime,p.sizeSmoothing)*.5;
  const color=[0,1,2,3].map(k=>clamp(lifeCurve(q.colors.map(c=>c[k]/255),t,k===3?p.alphaMiddleTime:p.colorMiddleTime,k===3?p.alphaMiddleHoldTime:p.colorMiddleHoldTime,p.colorSmoothing)));
  return section.map(({offset:[x,y],uv})=>{
   // ribbon.fx PLANAR uses offset.y * binormal without the cylinder normalize.
   const radial=planar?binormal.map(v=>y*v):safe(normal.map((v,k)=>x*v+y*binormal[k]),[0,0,1]);
   let pos=q.pos.map((v,k)=>v+radial[k]*radius);if(!(p.additionalFlags&8))pos=transform(pos,matrix);
   // UV0/1 use EmitRibbonUV's yx order; supported length nodes carry normalizedAge.
   const v=q.normalizedAge===undefined?trailV(p,t):t;return [...pos,uv,v,...color,uv,v];
  });
 });
 for(let i=1;i<rows.length;i++)for(let j=1;j<section.length;j++)for(const [r,k] of [[i-1,j-1],[i-1,j],[i,j],[i-1,j-1],[i,j],[i,j-1]])data.push(...rows[r][k]);
 return data;
}
function cylinderVertices(p,chain,matrix){return orientedTrailVertices(p,chain,matrix,false);}
function planarTrailVertices(p,chain,matrix){return orientedTrailVertices(p,chain,matrix,true);}
module.exports={RIBBON_REVISION,usesGpuSpline,contractedAge,splineDirection,noise,rotate,controlPoints,bezier,tangent,splineSamples,splineVertices,trailBirth,cylinderSection,cylinderVertices,planarTrailVertices,billboardTrailVertices,supportsLengthTrail,lengthTrailState};
