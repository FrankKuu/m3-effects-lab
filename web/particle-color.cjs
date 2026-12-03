const {clamp,lifeCurve}=require('./curves.cjs');
// SC2Editor 96516 RVA 1c90950. Preserve SSE float32 operations and low-byte
// conversion: this routine clamps negatives, but wraps values greater than 255.
function packedBezierControl(a,b,c,m){
  const f=Math.fround,n=f(m),v=f(1-n),aa=f(v*v),cc=f(n*n);
  const inv=f(1/f(f(v+v)*n)),unit=f(0.003921560011804104);
  const q=f(f(f(f(b*unit)-f(f(a*unit)*aa))-f(f(c*unit)*cc))*inv);
  const scaled=f(f(Math.max(0,q)*255)+.5);
  return Number.isFinite(scaled)?Math.trunc(scaled)&255:0;
}
function prepareColors(colors,mode,m){
  const result=colors.map(c=>c.slice());
  if(mode===2)for(let k=0;k<4;k++)result[1][k]=packedBezierControl(colors[0][k],colors[1][k],colors[2][k],m);
  return result.map(c=>c.map(x=>x/255));
}
function colorCurve(values,t,m,h,mode){
  if(mode===2){t=clamp(t);return (1-t)**2*values[0]+2*t*(1-t)*values[1]+t*t*values[2];}
  return lifeCurve(values,t,m,h,mode);
}
module.exports={packedBezierControl,prepareColors,colorCurve};
