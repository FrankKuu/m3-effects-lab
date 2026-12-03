// Official editor 1c0f690 (UV) and 1c8df10 type 6 (BBSC). See docs/BEACON_TRANSFORMS.md.
const MODEL_REVISION='official-vertex-layout-20261001';
const norm=v=>{const n=Math.hypot(...v);return n>1e-10?v.map(x=>x/n):[0,0,0];};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function uvMatrix(offset,angle,tile){
 const c=angle.map(Math.cos),s=angle.map(Math.sin);
 const transform=(x,y,z)=>{
  let a=c[0]*y-s[0]*z,b=s[0]*y+c[0]*z;y=a;z=b;
  a=c[1]*x+s[1]*z;b=-s[1]*x+c[1]*z;x=a;z=b;
  a=c[2]*x-s[2]*y;b=s[2]*x+c[2]*y;
  return [a*tile[0],b*tile[1]];
 };
 const x=transform(1,0,0),y=transform(0,1,0),z=transform(0,0,1);
 const t=transform(-.5-offset[0],-.5-offset[1],-.5);
 return [[x[0],y[0],z[0],t[0]+.5],[x[1],y[1],z[1],t[1]+.5]];
}
function billboardBasis(eye,position,up,direction,lookAt){
 const d=lookAt?norm(position.map((v,k)=>v-eye[k])):Array.from(direction);
 const r=cross(d,up);if(Math.hypot(...r)<.01)return null;
 const right=norm(r),z=norm(cross(right,d));
 return [...right,...d,...z];
}
module.exports={MODEL_REVISION,uvMatrix,billboardBasis};
