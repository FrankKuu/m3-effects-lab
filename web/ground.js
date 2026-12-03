// Infinite world plane. Homogeneous directions at infinity avoid an arbitrary
// plane size and let rasterization write the correct perspective depth.
export const GROUND_Z=-.01;
export const GROUND_REVISION='depth-receiving-ground-20261002';
export class Ground {
 constructor(viewer){
  this.gl=viewer.gl;
  this.ready=Promise.resolve();
  this.shader=viewer.webgl.createShader(`
   attribute vec4 a_position;uniform mat4 u_vp;uniform vec3 u_eye;
   void main(){vec4 world=a_position;world.xy+=u_eye.xy*world.w;gl_Position=u_vp*world;}
  `,`
   precision highp float;
   uniform mat4 u_inverseVP;uniform vec3 u_eye;uniform float u_distance;uniform vec2 u_resolution;
   void main(){
    vec2 clip=gl_FragCoord.xy/u_resolution*2.0-1.0;
    vec4 a=u_inverseVP*vec4(clip,-1.0,1.0),b=u_inverseVP*vec4(clip,0.5,1.0);
    vec3 origin=a.xyz/a.w,ray=normalize(b.xyz/b.w-origin);
    if(abs(ray.z)<0.00001)discard;
    float t=(${GROUND_Z}-origin.z)/ray.z;if(t<0.0)discard;
    vec3 hit=origin+ray*t;
    vec2 cell=abs(fract(hit.xy+0.5)-0.5);
    float grid=1.0-smoothstep(0.012,0.032,min(cell.x,cell.y));
    vec3 floorColor=mix(vec3(0.10,0.12,0.13),vec3(0.19,0.22,0.23),grid);
    float fade=exp(-length(hit.xy-u_eye.xy)/max(8.0,u_distance*6.0));
    gl_FragColor=vec4(mix(vec3(0.035,0.047,0.06),floorColor,fade),1.0);
   }
  `);
  this.buffer=this.gl.createBuffer();this.gl.bindBuffer(this.gl.ARRAY_BUFFER,this.buffer);
  this.gl.bufferData(this.gl.ARRAY_BUFFER,new Float32Array([
   0,0,GROUND_Z,1, 1,0,0,0, 0,1,0,0, -1,0,0,0, 0,-1,0,0, 1,0,0,0
  ]),this.gl.STATIC_DRAW);
 }
 draw(camera,distance){
  const gl=this.gl,s=this.shader;s.use();
  gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);
  gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.vertexAttribPointer(s.attribs.a_position,4,gl.FLOAT,false,0,0);
  gl.uniformMatrix4fv(s.uniforms.u_vp,false,camera.viewProjectionMatrix);
  gl.uniform2f(s.uniforms.u_resolution,gl.drawingBufferWidth,gl.drawingBufferHeight);
  gl.uniformMatrix4fv(s.uniforms.u_inverseVP,false,camera.inverseViewProjectionMatrix);
  gl.uniform3fv(s.uniforms.u_eye,camera.location);gl.uniform1f(s.uniforms.u_distance,distance);
  gl.drawArrays(gl.TRIANGLE_FAN,0,6);
 }
}
