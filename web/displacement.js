// Official shader equations and original CPU evidence: docs/DISPLACEMENT_REVERSE.md.
import {layerFunctions} from './material-shader.cjs';
export const DISPLACEMENT_REVISION='official-packed-alpha-global-uv-20261001';
export class DisplacementRenderer {
 constructor(effects){
  this.effects=effects;this.gl=effects.gl;this.batches=[];this.drawCalls=0;this.width=0;this.height=0;
  this.shader=effects.viewer.webgl.createShader(`
   attribute vec3 a_position;attribute vec2 a_uv;attribute vec4 a_color;attribute vec2 a_baseuv;
   attribute vec3 a_normal;attribute vec3 a_tangent;attribute vec3 a_binormal;
   uniform mat4 u_vp;uniform mat4 u_view;uniform vec3 u_camera;
   varying vec2 v_particleUV;varying vec2 v_baseUV;varying vec4 v_vertexColor;
   varying vec3 v_normal;varying vec3 v_tangent;varying vec3 v_binormal;varying vec3 v_eyeVec;varying float v_depth;
   void main(){gl_Position=u_vp*vec4(a_position,1.);v_depth=-(u_view*vec4(a_position,1.)).z;
    v_particleUV=a_uv;v_baseUV=a_baseuv;v_vertexColor=a_color;
    v_normal=a_normal;v_tangent=a_tangent;v_binormal=a_binormal;v_eyeVec=a_position-u_camera;}`,`
   #define PARTICLE
   precision highp float;
   varying vec2 v_particleUV;varying vec2 v_baseUV;varying vec4 v_vertexColor;
   varying vec3 v_normal;varying vec3 v_tangent;varying vec3 v_binormal;varying vec3 v_eyeVec;varying float v_depth;
   uniform vec3 u_team;uniform mat4 u_view;uniform vec2 u_strength;uniform vec2 u_resolution;
   ${layerFunctions}
   uniform Layer l0;uniform Layer l1;uniform sampler2D t0;uniform sampler2D t1;uniform sampler2D u_scene;
   void main(){
    if(v_depth<=0.)discard;
    vec3 n=v_normal;
    if(l0.enabled){vec3 tn;
     if(l0.constant)tn=l0.color.xyz;
     else{vec2 xy=texture2D(t0,uvFor(l0)).ag*2.-1.;tn=vec3(xy,sqrt(max(0.,1.-dot(xy,xy))));}
     vec3 world=tn.x*v_tangent+tn.y*v_binormal+tn.z*v_normal;
     n=world/max(length(world),.000001);
    }
    float strength=(l1.enabled?layerColor(t1,l1).a:1.)*clamp(v_vertexColor.a,0.,1.);
    vec3 viewNormal=mat3(u_view)*n;
    vec2 uv=gl_FragCoord.xy/u_resolution;
    // SC2 screen X/Z, forward Y -> GL screen X/Y, forward -Z. GL framebuffer UV is bottom-up.
    gl_FragColor=texture2D(u_scene,uv+viewNormal.xy/v_depth*u_strength*strength);
   }`);
  this.buffer=this.gl.createBuffer();this.source=this.gl.createTexture();
 }
 begin(){this.batches.length=0;this.drawCalls=0;}
 queue(data,material,alpha){if(data.length)this.batches.push({data,material,alpha});}
 draw(){
  if(!this.batches.length)return;
  const gl=this.gl,s=this.shader,u=s.uniforms,cam=this.effects.scene.camera,w=gl.drawingBufferWidth,h=gl.drawingBufferHeight;
  s.use();gl.uniformMatrix4fv(u.u_vp,false,cam.viewProjectionMatrix);gl.uniformMatrix4fv(u.u_view,false,cam.viewMatrix);gl.uniform3fv(u.u_camera,cam.location);
  gl.uniform2f(u.u_resolution,w,h);gl.uniform1i(u.u_scene,2);
  gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthMask(false);
  gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,this.source);
  if(this.width!==w||this.height!==h){
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,w,h,0,gl.RGB,gl.UNSIGNED_BYTE,null);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
   this.width=w;this.height=h;
  }
  // Freeze the scene source once per pass: overlapping particles never sample their own output.
  gl.copyTexSubImage2D(gl.TEXTURE_2D,0,0,0,0,0,w,h);
  for(const {data,material,alpha} of this.batches){
   this.effects.materialRenderer.bindLayers(s,material,['normalLayer','strengthLayer']);
   const strength=this.effects.value(material.strengthFactor,0)*alpha*.1;
   // 1b62050: view extents = 2*tan(half FOV); 1ca4d20: strength/extent * alpha * 0.1.
   gl.uniform2f(u.u_strength,strength*cam.projectionMatrix[0]/2,strength*cam.projectionMatrix[5]/2);
   gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),gl.DYNAMIC_DRAW);
   for(const [name,size,offset] of [['position',3,0],['uv',2,3],['color',4,5],['baseuv',2,9],['normal',3,11],['tangent',3,14],['binormal',3,17]]){
    const a=s.attribs['a_'+name];if(a!==undefined&&a>=0)gl.vertexAttribPointer(a,size,gl.FLOAT,false,80,offset*4);
   }
   gl.drawArrays(gl.TRIANGLES,0,data.length/20);this.drawCalls++;
  }
  gl.activeTexture(gl.TEXTURE0);gl.depthMask(true);
 }
 dispose(){this.gl.deleteTexture(this.source);this.gl.deleteBuffer(this.buffer);this.gl.deleteProgram(this.shader.program);}
}
