// SC2Editor 96516: 1c91400 -> 1c6c850; legacy flags: 1cc52c0.
const supportsRadialForce=f=>f.type===1&&f.shape===0&&!(f.flags&2);
function radialAcceleration(force,position,mass,acceleration){
  if(!supportsRadialForce(force)||!(force.flags&8))return acceleration;
  const delta=position.map((v,k)=>v-force.center[k]),distance=Math.hypot(...delta);
  // Native unbounded forces divide by zero at the center; keep simulation finite.
  if(!(distance>0)||(!(force.flags&4)&&distance>force.radius))return acceleration;
  let strength=force.strength;
  if(force.flags&1){if(!(force.radius>0))return acceleration;strength*=1-distance/force.radius;}
  const factor=strength/(Math.max(1e-8,mass)*distance);
  for(let k=0;k<3;k++)acceleration[k]+=delta[k]*factor;
  return acceleration;
}
module.exports={supportsRadialForce,radialAcceleration};
