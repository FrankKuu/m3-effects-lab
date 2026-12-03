// Intersect the cursor's world ray with the plane at the model's height.
function cursorOnPlane(inverseVP,x,y,height,eye,maxDistance){
 const unproject=z=>{const v=[x,y,z,1],q=[0,1,2,3].map(row=>v.reduce((sum,a,k)=>sum+inverseVP[k*4+row]*a,0));return q.slice(0,3).map(a=>a/q[3]);};
 const a=unproject(-1),b=unproject(.5),delta=b.map((v,k)=>v-a[k]),length=Math.hypot(...delta);
 if(!Number.isFinite(length)||length===0)return null;
 const ray=delta.map(v=>v/length);if(Math.abs(ray[2])<1e-4)return null;
 const t=(height-a[2])/ray[2];if(t<0)return null;
 const hit=a.map((v,k)=>v+t*ray[k]);hit[2]=height;
 return hit.every(Number.isFinite)&&Math.hypot(...hit.map((v,k)=>v-eye[k]))<=maxDistance?hit:null;
}
function interpolatePosition(a,b,t){return a.map((v,k)=>v+(b[k]-v)*t);}
module.exports={cursorOnPlane,interpolatePosition};
