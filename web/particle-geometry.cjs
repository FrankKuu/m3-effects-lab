// Evidence: docs/PARTICLE_BEACON_REVERSE.md; editor RVA 1bdb820 and official particle.fx.
const PARTICLE_REVISION='official-legacy-terrain-direction-20261001';
const normalize=v=>{const n=Math.hypot(...v);return n>1e-12?v.map(x=>x/n):[0,0,0];};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function emissionDirection(angleX,angleY,phi,theta){
  const ax=angleX*Math.PI/180,ay=angleY*Math.PI/180;
  const x=Math.sin(phi)*Math.cos(theta),y=Math.sin(theta),z=-Math.cos(phi)*Math.cos(theta);
  const xx=Math.cos(ay)*x+Math.sin(ay)*z,zz=-Math.sin(ay)*x+Math.cos(ay)*z;
  return [xx,Math.cos(ax)*y-Math.sin(ax)*zz,Math.sin(ax)*y+Math.cos(ax)*zz];
}
// Spawn RVA 1bd9cd4..1bd9d26; signed short vertex size / 256 in particle.fx.
function packedSize(value,scaleRatio=1){
  const scaled=Math.fround(Math.fround(Math.fround(value)*128)*Math.fround(scaleRatio));
  const integer=Number.isFinite(scaled)&&scaled>=-2147483648&&scaled<2147483648?Math.trunc(scaled):-2147483648;
  return ((integer<<16)>>16)/256;
}
function elementScale(matrix){return Math.max(...[0,4,8].map(i=>Math.hypot(matrix[i],matrix[i+1],matrix[i+2])));}
function emitterAxes(matrix){return [normalize(Array.from(matrix).slice(0,3)),normalize(Array.from(matrix).slice(4,7))];}
function orientedAxes(axes,size,rotation){
  const [right,up]=axes,c=Math.cos(rotation),s=Math.sin(rotation),axis=normalize(cross(right,up));
  // vsutils.fx MakeRotation uses mul(rowVector, matrix): negative Rodrigues cross term.
  const rotate=v=>{const cv=cross(axis,v),dot=axis.reduce((sum,x,k)=>sum+x*v[k],0);return v.map((x,k)=>size*(c*x-s*cv[k]+(1-c)*axis[k]*dot));};
  return [rotate(right),rotate(up)];
}
function tailAxes(velocity,cameraNormal,size,ratio,flags,simulationSpeed,displacement){
  // particle.fx CalculatePositionAndVelocity and TAIL/TRAIL branches retain distinct fixed formulas.
  const fixed=!!(flags&0x100000);
  if(flags&0x40000){
    const candidate=(fixed?ratio*simulationSpeed:Math.max(ratio,ratio*simulationSpeed))*size;
    const divisor=simulationSpeed*size;
    if(displacement<candidate && divisor>0)ratio=Math.min(displacement/divisor,ratio);
  }
  const length=fixed?ratio:Math.max(ratio,ratio*simulationSpeed),d=normalize(velocity);
  return [normalize(cross(d,cameraNormal)).map(v=>v*size),d.map(v=>v*length*size)];
}
function terrainAxes(direction,normal,size,rotation){
  // particle.fx PARTICLE_TERRAIN_ORIENTED; flat preview uses normal=(0,0,1).
  const d=normalize(direction),dot=d.reduce((sum,v,k)=>sum+v*normal[k],0);
  let up=d.map((v,k)=>v-dot*normal[k]);
  if(up.reduce((sum,v)=>sum+v*v,0)<.01)up=[1,0,0];
  up=normalize(up);const right=cross(up,normal),c=Math.cos(rotation),s=Math.sin(rotation);
  // mul(rowVector, MakeRotation): negative Rodrigues cross term.
  const rotate=v=>{const cv=cross(normal,v),dn=v.reduce((sum,x,k)=>sum+x*normal[k],0);return v.map((x,k)=>size*(c*x-s*cv[k]+(1-c)*normal[k]*dn));};
  return [rotate(right),rotate(up)];
}
function terrainDirectionInput(velocity,fallback,ratio){
  // CPU uploader 1c929e0: velocity below squared magnitude .001 uses the
  // saved direction; lengthWidthRatio replaces signed-short rotation.x.
  const v=velocity.reduce((sum,x)=>sum+x*x,0)<Math.fround(.001)?fallback:velocity;
  const scaled=Math.fround(Math.fround(ratio)*32);
  const integer=Number.isFinite(scaled)&&scaled>=-2147483648&&scaled<2147483648?Math.trunc(scaled):-2147483648;
  return {velocity:v,ratio:((integer<<16)>>16)/32};
}
function terrainDirectionAxes(velocity,fallback,normal,size,ratio){
  // particle.fx PARTICLE_TERRAIN_DIR_ORIENTED: no camera-facing rotation.
  const input=terrainDirectionInput(velocity,fallback,ratio),d=normalize(input.velocity);
  const dot=d.reduce((sum,v,k)=>sum+v*normal[k],0),up=normalize(d.map((v,k)=>v-dot*normal[k]));
  const length=Math.max(input.ratio,Math.hypot(...input.velocity)*input.ratio);
  return [cross(up,normal).map(v=>v*size),up.map(v=>v*size*length)];
}
module.exports={PARTICLE_REVISION,emissionDirection,packedSize,elementScale,emitterAxes,orientedAxes,tailAxes,terrainAxes,terrainDirectionInput,terrainDirectionAxes};
