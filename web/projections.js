// Planar receiver specialization of official splat.fx. See docs/PROJECTIONS.md.
import {mat4} from 'gl-matrix';
import {fragment} from './material-shader.cjs';
export const PROJECTION_REVISION='official-planar-projectors-20261002';
export class Projections {
 constructor(effects){
  this.effects=effects;this.gl=effects.gl;this.records=[];
  this.shader=effects.viewer.webgl.createShader(`attribute vec2 a_position;varying vec2 v_clip;
   void main(){v_clip=a_position;gl_Position=vec4(a_position,0.,1.);}`,'#define PARTICLE\n#define PROJECTOR\n'+fragment);
  this.buffer=this.gl.createBuffer();this.gl.bindBuffer(this.gl.ARRAY_BUFFER,this.buffer);
  this.gl.bufferData(this.gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),this.gl.STATIC_DRAW);
 }
 draw(enabled,groundZ){
  const e=this.effects,gl=this.gl,s=this.shader,u=s.uniforms,cam=e.scene.camera;this.records=[];
  const rows=(e.report.projections||[]).map((p,index)=>({p,index})).sort((a,b)=>a.p.splatLayer-b.p.splatLayer);
  for(const {p,index} of rows){
   const matrix=e.bone(p),value=r=>e.value(r);
   const min=[p.boxLeftXOffset,p.boxFrontYOffset,p.boxBottomZOffset].map(value);
   const max=[p.boxRightXOffset,p.boxBackYOffset,p.boxTopZOffset].map(value);
   const inverse=mat4.invert(mat4.create(),matrix),active=!!value(p.active);
   const corners=[];for(const x of [min[0],max[0]])for(const y of [min[1],max[1]])for(const z of [min[2],max[2]])corners.push(matrix[2]*x+matrix[6]*y+matrix[10]*z+matrix[14]);
   const intersects=Math.min(...corners)<=groundZ&&Math.max(...corners)>=groundZ;
   const record={index,type:p.projectionType,active,min,max,matrix:Array.from(matrix),intersectsGround:intersects,drawCalls:0};this.records.push(record);
   if(!enabled||!active||p.projectionType!==1||!inverse||!intersects||!min.every((v,k)=>Number.isFinite(v)&&Number.isFinite(max[k])&&max[k]>v))continue;
   // Projected splats use a separate official pass, not the geometry gate.
   for(const pass of e.materialPasses(p.materialReferenceIndex,new Set(),false)){
    if(!pass.material||pass.displacement)continue;
    s.use();e.materialRenderer.bind(s,pass.material,{particle:true,alpha:pass.alpha});
    gl.disable(gl.DEPTH_TEST);gl.depthMask(false);gl.disable(gl.CULL_FACE);
    gl.uniformMatrix4fv(u.u_inverseVP,false,cam.inverseViewProjectionMatrix);
    gl.uniformMatrix4fv(u.u_projectionInverse,false,inverse);
    gl.uniform3fv(u.u_projectionMin,min);gl.uniform3fv(u.u_projectionMax,max);gl.uniform3fv(u.u_camera,cam.location);
    gl.uniform1f(u.u_projectionDepthScale,Math.hypot(matrix[8],matrix[9],matrix[10]));
    gl.uniform1f(u.u_groundZ,groundZ);gl.uniform1f(u.u_projectionAttenuation,p.attenuationPlaneDistance||0);
    gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.vertexAttribPointer(s.attribs.a_position,2,gl.FLOAT,false,0,0);
    gl.drawArrays(gl.TRIANGLES,0,3);record.drawCalls++;
   }
  }
  gl.depthMask(true);gl.enable(gl.DEPTH_TEST);gl.disable(gl.BLEND);
 }
 dispose(){this.gl.deleteBuffer(this.buffer);this.gl.deleteProgram(this.shader.program);}
}
