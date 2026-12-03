// Scalar life evaluator recovered from SC2 build 96516 (editor RVA 0x1C95C40).
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const mix=(a,b,t)=>a+(b-a)*t;
function lifeCurve(values,t,m=.5,h=0,mode=0,bezierMiddle=m){
  t=clamp(t);m=clamp(m);h=Math.max(0,Math.min(h,m,1-m));
  const [a,b,c]=values;
  const unit=(x,d)=>d>1e-8?clamp(x/d):(x>=0?1:0);
  if(mode===2){
    // Preserve the serialized middle value; solve for the control point.
    const n=clamp(bezierMiddle,1e-6,1-1e-6);
    const q=(b-(1-n)**2*a-n*n*c)/(2*n*(1-n));
    return (1-t)**2*a+2*t*(1-t)*q+t*t*c;
  }
  const left=mode>=3?m-h:m,right=mode>=3?m+h:m;
  if(t<left){let u=unit(t,left);if(mode===1)u=u*u*(3-2*u);if(mode===4)u=1-(1-u)**2;return mix(a,b,u);}
  if(t<right)return b;
  let u=unit(t-right,1-right);if(mode===1)u=u*u*(3-2*u);if(mode===4)u=u*u;
  return mix(b,c,u);
}
function makeRandom(seed){let state=seed>>>0;return()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;};}
function integrate(p,dt,accel,drag,wind=[0,0,0]){
  const k=Math.min(Math.max(0,drag)/Math.max(1e-8,p.mass),1/dt);
  for(let j=0;j<3;j++){p.vel[j]+=(accel[j]-k*p.vel[j])*dt;p.pos[j]+=(p.vel[j]+wind[j])*dt;}
}
module.exports={clamp,mix,lifeCurve,makeRandom,integrate};
