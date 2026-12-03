import {uvMatrix} from './model-transforms.cjs';
import {slots,active,runtime,layerValues,environmentSupported,geometryVisible} from './material-state.cjs';
export const MATERIAL_REVISION='official-geometry-visibility-20261002';
export class MaterialRenderer {
 constructor(effects){this.effects=effects;this.gl=effects.gl;this.wrapTextures=new Map();this.meshAttached=false;}
 dispose(){for(const t of this.wrapTextures.values())this.gl.deleteTexture(t);}
 texture(layer){
  if(!layer?.path)return null;
  const name=layer.path.replace(/\\/g,'/').toLowerCase(),source=this.effects.images.get(name);if(!source)return null;
  // WebGL1 sampler state belongs to a texture. Separate variants prevent same image's layers sharing wrap accidentally.
  const wrap=(layer.flags||0)&12,key=name+':'+wrap;if(this.wrapTextures.has(key))return this.wrapTextures.get(key);
  const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
  let image=source;const pot=n=>(n&(n-1))===0;
  if(wrap&&(!pot(source.width)||!pot(source.height))){const c=document.createElement('canvas');c.width=2**Math.ceil(Math.log2(source.width));c.height=2**Math.ceil(Math.log2(source.height));c.getContext('2d').drawImage(source,0,0,c.width,c.height);image=c;}
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,wrap&4?gl.REPEAT:gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,wrap&8?gl.REPEAT:gl.CLAMP_TO_EDGE);this.wrapTextures.set(key,t);return t;
 }
 bind(shader,m,{particle=false,alpha=1}={}){
  const gl=this.gl,u=shader.uniforms,value=(ref,fallback)=>this.effects.value(ref,fallback);
  const f1=(n,v)=>{if(u[n]!=null)gl.uniform1f(u[n],v);},b1=(n,v)=>{if(u[n]!=null)gl.uniform1i(u[n],v?1:0);},v4=(n,v)=>{if(u[n]!=null)gl.uniform4fv(u[n],v);};
  const vertexAlpha=particle||!!((m.additionalFlags||0)&8),state=runtime(m,alpha,vertexAlpha);
  gl.blendEquation(gl.FUNC_ADD);
  const weightAlpha=state.mode===1||state.mode===3;
  if(state.mode===0)gl.disable(gl.BLEND);else{gl.enable(gl.BLEND);const modes={1:[gl.ONE,gl.ONE_MINUS_SRC_ALPHA],2:[gl.ONE,gl.ONE],3:[gl.ONE,gl.ONE],4:[gl.DST_COLOR,gl.ZERO],5:[gl.DST_COLOR,gl.SRC_COLOR],6:[gl.DST_COLOR,gl.ZERO],7:[gl.ONE,gl.ONE_MINUS_SRC_ALPHA]};const [src,dst]=modes[state.mode]||modes[1];gl.blendFuncSeparate(src,dst,weightAlpha?gl.SRC_ALPHA:src,dst);}
  gl.enable(gl.DEPTH_TEST);gl.depthMask(!particle&&state.mode===0);
  if(particle||(m.flags&8))gl.disable(gl.CULL_FACE);else gl.enable(gl.CULL_FACE);
  f1('u_alpha',state.alpha);f1('u_cutout',state.cutout);b1('u_modAlpha',state.modAlpha);b1('u_blendAdd',state.blendAdd);b1('u_clampOutput',m.flags&0x40000000);b1('u_weightSourceAlpha',weightAlpha);
  b1('u_vertexRGB',particle||((m.additionalFlags||0)&4));b1('u_vertexAlpha',vertexAlpha);b1('u_unlit',m.flags&16);
  f1('u_specularity',m.specularity??0);f1('u_specMult',m.specMult??0);f1('u_emisMult',m.emisMult??1);f1('u_emisOp',m.emisBlendType??2);f1('u_emis2Op',m.emisMode??2);
  f1('u_envOp',m.layerBlendType??2);
  // 1da4a50 enables environment multipliers only with a positive light term.
  const envLit=(m.envDiffMult||0)>0||(m.envSpecMult||0)>0;
  if(u.u_envFactors!=null)gl.uniform3f(u.u_envFactors,envLit?(m.envConstMult??1):1,envLit?(m.envDiffMult||0):0,envLit?(m.envSpecMult||0):0);
  if(u.u_team!=null)gl.uniform3f(u.u_team,1,3/255,3/255);
  b1('u_normalBlend',m.flags&4);b1('u_mask2',m.flags&0x08000000);
  const factors=(m.normalBlendFactors||[]).map(x=>Number(value(x.value??x,0)));v4('u_factors',[0,1,2,3].map(i=>factors[i]||0));v4('u_factors2',[4,5,6,7].map(i=>factors[i]||0));
  this.bindLayers(shader,m);
 }
 bindLayers(shader,m,layerSlots=slots){
  const gl=this.gl,u=shader.uniforms,value=(ref,fallback)=>this.effects.value(ref,fallback);
  const f1=(n,v)=>{if(u[n]!=null)gl.uniform1f(u[n],v);},b1=(n,v)=>{if(u[n]!=null)gl.uniform1i(u[n],v?1:0);},v4=(n,v)=>{if(u[n]!=null)gl.uniform4fv(u[n],v);};
  layerSlots.forEach((slot,i)=>{
   const layer=m[slot]?.[0],s=layerValues(layer,slot,m,value),prefix='l'+i+'.';
   if((slot==='evioLayer'||slot==='evioMaskLayer')&&!environmentSupported(m))s.enabled=false;
   b1(prefix+'enabled',s.enabled);if(u['t'+i]!=null)gl.uniform1i(u['t'+i],i);
   // Bind every slot even when disabled, so materials cannot leak sampler state into one another.
   gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,this.texture(layer)||this.effects.viewer.webgl.emptyTexture);
   if(!s.enabled)return;
   b1(prefix+'constant',s.constant);v4(prefix+'color',Array.from(value(layer.color,[255,255,255,255])).map(x=>x/255));
   f1(prefix+'channel',s.channel);f1(prefix+'uv',layer.uvSource??0);b1(prefix+'invert',s.invert);b1(prefix+'clampValue',s.clamp);
   const off=value(layer.uvOffset,[0,0]),tile=value(layer.uvTiling,[1,1]),angle=value(layer.uvAngle,[0,0,0]);
   // Editor 1c10db0 returns without registering offset/angle/tiling for UV source 6.
   // particle.fx already emits the particle's flipbook cell coordinates.
   const matrix=layer.uvSource===6?[[1,0,0,0],[0,1,0,0]]:uvMatrix(off,angle,tile);v4(prefix+'uvRow0',matrix[0]);v4(prefix+'uvRow1',matrix[1]);
   let atlas=[0,0,1,1];if(layer.flipBookRows>0&&layer.flipBookColumns>0){const cols=layer.flipBookColumns,rows=layer.flipBookRows,frame=Math.max(0,Math.floor(value(layer.flipBookFrame,0)))%(rows*cols);atlas=[frame%cols/cols,Math.floor(frame/cols)/rows,1/cols,1/rows];}v4(prefix+'atlas',atlas);
   if(u[prefix+'multAddAlpha']!=null)gl.uniform3f(u[prefix+'multAddAlpha'],s.multiply,s.add,s.alpha);
   v4(prefix+'fresnel',[s.fresnel,layer.fresnelExponent??1,layer.fresnelMin??0,layer.fresnelMaxOffset??1]);b1(prefix+'oneSided',layer.flags&0x20000);
   f1(prefix+'team',slot==='diffuseLayer'&&s.channel===1&&m.unknown2481ae8a!==2?1:0);
  });
  // Bone sampler stays at unit15; restore only active unit, not its binding.
  gl.activeTexture(gl.TEXTURE0);
 }
 prepareMesh(){
  if(!this.meshAttached)return;
  const batches=this.effects.instance.model.batches;
  for(const b of batches){const m=b.labMaterial;if(!m)continue;
   b.labPass={name:m.nameText,mode:runtime(m,b.labAlpha(),!!((m.additionalFlags||0)&8)).mode};
  }
  // A depth-writing opaque pass must precede blended surfaces. Preserve authored order within each group.
  batches.sort((a,b)=>Number(a.labPass.mode!==0)-Number(b.labPass.mode!==0)||a.labOrder-b.labOrder);
 }
 drawOpaque(){
  if(this.meshAttached)this.effects.instance.renderBatches(this.effects.instance.model.batches.filter(b=>b.labPass.mode===0));
 }
 transparentPasses(){
  if(!this.meshAttached)return [];
  return this.effects.instance.model.batches.filter(b=>b.labPass.mode!==0).map((batch,order)=>({
   batch,pass:{material:batch.labMaterial,alpha:batch.labAlpha()},
   source:{kind:'mesh',index:batch.labOrder},priority:Math.fround(batch.labMaterial.priority||0),order
  }));
 }
 attachMesh(){
  const {instance,report}=this.effects,model=instance.model;
  const resolve=(index,refs=[],seen=new Set())=>{if(seen.has(index))return [];seen.add(index);const ref=report.materialReferences[index];if(!ref)return [];
   if(ref.materialType===1)return [{m:report.materials[ref.materialIndex],refs}];
   if(ref.materialType===3)return (report.composites[ref.materialIndex]?.sections||[]).flatMap(s=>resolve(s.materialReferenceIndex,[...refs,s.alphaFactor],new Set(seen)));return [];
  };
  let ordinal=0;
  model.batches=model.batchDefinitions.flatMap(b=>resolve(b.materialReferenceIndex).filter(p=>geometryVisible(p.m)).map(p=>({region:model.regions[b.regionIndex],labOrder:ordinal++,labMaterial:p.m,labAlpha:()=>p.refs.reduce((a,r)=>a*this.effects.value(r,1),1),material:{
   bind:shader=>this.bind(shader,p.m,{alpha:p.refs.reduce((a,r)=>a*this.effects.value(r,1),1)}),
   unbind:()=>{this.gl.depthMask(true);this.gl.disable(this.gl.BLEND);}
  }})));
  this.meshAttached=true;
 }
}
