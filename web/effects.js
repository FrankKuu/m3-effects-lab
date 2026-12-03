import {DisplacementRenderer} from './displacement';
import {Projections} from './projections';
import {findTrack,trackFrame} from './animation-tracks.cjs';
import {prepareColors,colorCurve} from './particle-color.cjs';
import {buildFaces,sampleMesh} from './mesh-emission.cjs';
import {controlPoints,splineSamples,splineVertices,trailBirth,cylinderVertices,planarTrailVertices,billboardTrailVertices,supportsLengthTrail,lengthTrailState} from './ribbon-geometry.cjs';
import {emissionDirection,packedSize,elementScale,emitterAxes,orientedAxes,tailAxes,terrainAxes,terrainDirectionAxes} from './particle-geometry.cjs';
import {fragment} from './material-shader.cjs';
import {MaterialRenderer} from './materials';
import {geometryVisible} from './material-state.cjs';
import {mat4,vec3} from 'gl-matrix';
import {clamp,mix,lifeCurve,makeRandom,integrate} from './curves.cjs';
import {supportsRadialForce,radialAcceleration} from './particle-forces.cjs';

const vector=v=>v&&typeof v==='object'&&!Array.isArray(v)&&!ArrayBuffer.isView(v)?
  ('red'in v?[v.red,v.green,v.blue,v.alpha]:('x'in v?('z'in v?[v.x,v.y,v.z]:[v.x,v.y]):v)):v;
const arr=v=>Array.from(vector(v));
const transform=(v,m,w=1)=>[m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+w*m[12],m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+w*m[13],m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+w*m[14]];
const normalize=v=>{const n=Math.hypot(...v)||1;return v.map(x=>x/n);};
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];

export class Effects {
  constructor(viewer,scene,instance,report){
    Object.assign(this,{viewer,scene,instance,report});
    this.meshFaces=report.particles.map(p=>buildFaces(instance.model.emissionGeometry,p.emissionRegionIndices));
    this.gl=viewer.gl;this.textures=new Map();this.reset(12345);
    this.images=new Map();this.materialRenderer=new MaterialRenderer(this);
    this.shader=viewer.webgl.createShader(`
      attribute vec3 a_position;attribute vec2 a_uv;attribute vec4 a_color;attribute vec2 a_baseuv;
      uniform mat4 u_vp;uniform vec3 u_camera;uniform vec3 u_normal;
      varying vec2 v_particleUV;varying vec2 v_baseUV;varying vec4 v_vertexColor;varying vec3 v_normal;varying vec3 v_eyeVec;
      void main(){gl_Position=u_vp*vec4(a_position,1.0);v_particleUV=a_uv;v_baseUV=a_baseuv;v_vertexColor=a_color;v_normal=u_normal;v_eyeVec=a_position-u_camera;}`, '#define PARTICLE\n'+fragment);
    this.buffer=this.gl.createBuffer();this.displacement=new DisplacementRenderer(this);this.projections=new Projections(this);
  }
  async loadTextures(){
    await Promise.all(Object.entries(this.report.textureUrls).map(async([name,url])=>{
      const response=await fetch(url);if(!response.ok)throw Error(`Texture failed: ${name}`);
      // M3 selects RGB and alpha independently (often from different textures).
      // Default ImageBitmap premultiplication would destroy RGB in transparent texels.
      const image=await createImageBitmap(await response.blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'});
      const gl=this.gl,t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      this.images.set(name.replace(/\\/g,'/').toLowerCase(),image);this.textures.set(name,t);
    }));
  }
  dispose(){this.projections.dispose();this.displacement.dispose();this.materialRenderer.dispose();for(const image of this.images.values())image.close();for(const t of this.textures.values())this.gl.deleteTexture(t);this.gl.deleteBuffer(this.buffer);this.gl.deleteProgram(this.shader.program);}
  reset(seed){this.seed=seed;this.random=makeRandom(seed);this.time=0;this.particles=this.report.particles.map(()=>[]);this.remainders=this.report.particles.map(()=>0);this.ribbons=this.report.ribbons.map(()=>[]);this.spawned=0;this.limitReached=false;}
  track(ref){
    if(!ref?.header||ref.header.animId===0xffffffff)return null;
    return findTrack(this.instance,ref.header.animId);
  }
  value(ref,fallback=0){
    if(ref==null)return fallback;if(typeof ref==='number')return ref;
    if(!ref.header)return vector(ref);
    const initial=vector(ref.initValue),track=this.track(ref);if(!track?.sd?.keys.length)return initial;
    const {sd}=track,frame=trackFrame(this.instance,track);
    const keys=sd.keys;let hi=0;while(hi<keys.length&&keys[hi]<frame)hi++;
    const a=Math.max(0,hi-1),b=Math.min(hi,keys.length-1);
    const color=ref.initValue&&'red'in Object(ref.initValue);
    const convert=v=>color?[v[2],v[1],v[0],v[3]]:(typeof v==='number'?v:Array.from(v));
    const va=convert(sd.values[a]),vb=convert(sd.values[b]);
    let u=a===b||ref.header.interpolationType===0?0:clamp((frame-keys[a])/(keys[b]-keys[a]));
    return typeof va==='number'?mix(va,vb,u):va.map((x,i)=>mix(x,vb[i],u));
  }
  bursts(ref,previous,current){
    const track=this.track(ref);
    if(!track?.sd)return this.time===0?Math.max(0,Number(ref?.initValue)||0):0;
    let total=0;const {sd}=track;
    for(let j=0;j<sd.keys.length;j++)if((sd.keys[j]>previous&&sd.keys[j]<=current)||(current<previous&&(sd.keys[j]>previous||sd.keys[j]<=current)))total+=Math.max(0,Number(sd.values[j])||0);
    return total;
  }
  bone(p){return p.emissionAreaType===7?this.instance.worldMatrix:(this.instance.skeleton.nodes[p.boneIndex]?.worldMatrix||mat4.create());}
  particleForces(p){
    if(!p.localForceChannels)return [];
    const inverse=p.additionalFlags&8?null:mat4.invert(mat4.create(),this.bone(p));
    if(!(p.additionalFlags&8)&&!inverse)return [];
    // 1c6e290 selects at most eight matching nonzero fields; 1c90be0 transforms
    // radial centers to particle simulation space, retaining the scalar radius.
    return (this.report.forces||[]).map(f=>({...f,strength:this.value(f.strength)}))
      .filter(f=>(f.channels&p.localForceChannels)&&Math.abs(f.strength)>2**-23).slice(0,8)
      .filter(f=>supportsRadialForce(f)&&(f.flags&8)).map(f=>{
        const center=transform([0,0,0],this.bone(f));
        return {...f,center:inverse?transform(center,inverse):center,radius:this.value(f.width)};
      });
  }
  meshPalette(){
    const model=this.instance.model,inv=mat4.invert(mat4.create(),this.instance.worldMatrix);
    if(!inv)return [];
    return Array.from(model.boneLookup,b=>{
      const node=this.instance.skeleton.nodes[b],bind=model.initialReference[b];if(!node||!bind)return null;
      return mat4.multiply(mat4.create(),inv,mat4.multiply(mat4.create(),node.worldMatrix,bind));
    });
  }
  emitterDiagnostics(){return this.report.particles.map((p,i)=>{
    const live=this.particles[i],matrix=this.bone(p),forces=this.particleForces(p),positions=live.map(q=>p.additionalFlags&8?q.pos:transform(q.pos,matrix));
    return {index:i,origin:transform([0,0,0],matrix),shape:p.emissionAreaType,boneIndex:p.boneIndex,meshTriangles:this.meshFaces[i].length,live:live.length,
      alphaControls:live[0]?.colors.map(c=>c[3]),
      particleType:p.particleType,renderAxes:live[0]?.renderAxes,forceCount:forces.length,
      sourceVersion:p.sourceVersion,additionalFlags:p.additionalFlags,simulationSpace:p.additionalFlags&8?'world':'local',
      sample:live[0]?{position:positions[0],velocity:live[0].vel}:null,
      lifetimeRange:live.length?[Math.min(...live.map(q=>q.lifetime)),Math.max(...live.map(q=>q.lifetime))]:null,
      forceCenters:forces.map(f=>f.center),
      motion:{moving:live.filter(q=>Math.hypot(...q.vel)>1e-5).length,
        inward:live.filter(q=>forces.some(f=>q.vel.reduce((sum,v,k)=>sum+v*(q.pos[k]-f.center[k]),0)<-1e-5)).length},
      bounds:positions.length?{min:[0,1,2].map(k=>Math.min(...positions.map(v=>v[k]))),max:[0,1,2].map(k=>Math.max(...positions.map(v=>v[k])))}:null};
  });}
  animationDiagnostics(){return {time:this.instance.animationTime,localFrame:this.instance.frame,
    layers:this.report.materials.flatMap(m=>Object.entries(m).filter(([key,v])=>key.endsWith('Layer')&&Array.isArray(v)).flatMap(([name,layers])=>layers.map(l=>{
      const track=this.track(l.uvOffset);return {material:m.nameText,layer:name,uvOffset:this.value(l.uvOffset,[0,0]),track:track?.stc.name,global:!!track?.global};
    })))};}
  spawn(p,index){
    const r=this.random,rand=(a,b)=>mix(a,b,r()),flags=p.additionalFlags||0;
    const size=this.value(p.emissionAreaSize,[0,0,0]),radius=this.value(p.emissionAreaRadius,0);
    let pos=[0,0,0],dir=[0,0,1];
    if(p.emissionAreaType===7){
      const sample=sampleMesh(this.instance.model.emissionGeometry,this.meshFaces[index],this.meshPaletteCache||this.meshPalette(),r);
      if(!sample)return;pos=sample.pos;dir=sample.normal;
    }
    // Community shape mapping; distributions remain subject to official comparison.
    if(p.emissionAreaType===1)pos=[rand(-size[0]/2,size[0]/2),rand(-size[1]/2,size[1]/2),0];
    if(p.emissionAreaType===2){const z=rand(-1,1),a=r()*Math.PI*2,n=Math.sqrt(1-z*z);dir=[n*Math.cos(a),n*Math.sin(a),z];pos=dir.map(x=>x*radius*Math.cbrt(r()));}
    if(p.emissionAreaType===3)pos=size.map(s=>rand(-s/2,s/2));
    // M3 cylinder uses emissionAreaSize.z as its full axial height (disc is 5).
    if(p.emissionAreaType===4||p.emissionAreaType===5){const a=r()*Math.PI*2,rr=radius*Math.sqrt(r());pos=[Math.cos(a)*rr,Math.sin(a)*rr,p.emissionAreaType===4?rand(-size[2]/2,size[2]/2):0];}
    if(p.spawnPointValues?.length){const q=p.spawnPointValues[Math.floor(r()*p.spawnPointValues.length)];pos=arr(q);}
    const speed=flags&1?rand(this.value(p.emissionSpeed1),this.value(p.emissionSpeed2)):this.value(p.emissionSpeed1);
    if(p.emissionType===1)dir=normalize(pos);
    else if(p.emissionType===2)dir=[0,0,pos[2]<0?-1:1];
    else if(p.emissionType===3){const z=rand(-1,1),a=r()*Math.PI*2;dir=[Math.sqrt(1-z*z)*Math.cos(a),Math.sqrt(1-z*z)*Math.sin(a),z];}
    else if(p.emissionType!==4){
      const sx=this.value(p.emissionSpreadX),sy=this.value(p.emissionSpreadY);
      dir=emissionDirection(this.value(p.emissionAngleX),this.value(p.emissionAngleY),rand(Math.PI-sx,Math.PI+sx),rand(-sy,sy));
    }
    let vel=dir.map(x=>x*speed);
    if(p.rotationFlags&8){const speed=Math.hypot(...vel),n=Math.hypot(vel[0],vel[1]);vel=n>1e-8?[vel[0]/n*speed,vel[1]/n*speed,0]:[0,0,0];}
    if(flags&8){pos=transform(pos,this.bone(p));vel=transform(vel,this.bone(p),0);}
    // Native type-6 spawn kills particles with effectively zero initial velocity.
    if(p.particleType===6&&vel.reduce((sum,v)=>sum+v*v,0)<Math.fround(.00001))return;
    const lifetime=flags&2?rand(this.value(p.lifespan1),this.value(p.lifespan2)):this.value(p.lifespan1);
    if(!(lifetime>0))return;
    const pick=(a,b,on)=>{const w=on?r():0;return this.value(a).map((x,i)=>mix(x,this.value(b)[i],w));};
    const sizes=pick(p.particleSizes1,p.particleSizes2,p.randomizeWithParticleSizes2).map(v=>packedSize(v));
    const rotations=pick(p.rotationValues1,p.rotationValues2,p.randomizeWithRotationValues2);
    if(p.rotationFlags&2){rotations[1]+=rotations[0];rotations[2]+=rotations[1];}
    const cw=p.randomizeWithColor2?r():0;
    const palette=n=>prepareColors(['initial','middle','final'].map(k=>this.value(p[k+'Color'+n])),p.colorSmoothingType,p.sizeAnimationMiddle);
    const first=palette(1),second=p.randomizeWithColor2?palette(2):first;
    const colors=first.map((c,i)=>c.map((x,j)=>mix(x,second[i][j],cw)));
    this.particles[index].push({emitterAxes:flags&8?emitterAxes(this.bone(p)):null,terrainDirection:flags&8?normalize(transform([0,0,1],this.bone(p),0)):[0,0,0],pos,origin:pos.slice(),vel,lifetime,age:0,sizes,rotations,colors,mass:flags&4?rand(p.mass,p.mass2):p.mass,
      frame:p.flags&0x10000?Math.floor(r()*Math.max(1,p.numberOfColumns*p.numberOfRows)):0});this.spawned++;
  }
  step(dt,previousFrame){
    this.meshPaletteCache=this.meshFaces.some(f=>f.length)?this.meshPalette():null;
    this.report.particles.forEach((p,i)=>{
      const live=this.particles[i],forces=this.particleForces(p);
      for(let j=live.length-1;j>=0;j--){const q=live[j];q.age+=dt;if(q.age>=q.lifetime){live.splice(j,1);continue;}
        const acceleration=[p.xAcceleration,p.yAcceleration,p.zAcceleration];
        for(const force of forces)radialAcceleration(force,q.pos,q.mass,acceleration);
        const previousVelocity=p.particleType===6?q.vel.slice():null;
        integrate(q,dt,acceleration,p.drag);
        // 1c96670 preserves the direction just before the first near-stop.
        if(previousVelocity&&!q.terrainStopped&&q.vel.reduce((sum,v)=>sum+v*v,0)<Math.fround(.001)){
          q.terrainDirection=normalize(previousVelocity);q.terrainStopped=true;
        }}
      if(p.flags&0x400000)return;
      let amount=Math.max(0,this.value(p.emissionRate))*dt+this.bursts(p.partEmit,previousFrame,this.instance.frame)+this.remainders[i];
      const total=Math.floor(amount);this.remainders[i]=amount-total;
      const cap=Math.min(p.maxParticles||10000,10000),n=Math.min(total,Math.max(0,cap-live.length));
      if(total>n)this.limitReached=true;
      for(let j=0;j<n;j++)this.spawn(p,i);
    });
    this.report.ribbons.forEach((p,i)=>{
      if(p.endPointValues?.length)return;
      const chain=this.ribbons[i],lengthCull=supportsLengthTrail(p),life=lengthCull?1:Math.max(.001,this.value(p.lifespan,1));
      for(const q of chain){q.age+=dt;integrate(q,dt,[0,0,p.gravity],p.drag);}
      if(!lengthCull)while(chain[0]&&chain[0].age>life)chain.shift();
      // Keep the first node beyond the length boundary for interpolation next frame.
      if(lengthCull){const clipped=this.lengthTrail(p,chain);if(clipped.keepFrom)chain.splice(0,clipped.keepFrom);}
      if(this.value(p.active,1)&&chain.length<4096){
        if(p.ribbonType===0||p.ribbonType===1||p.ribbonType===2){
          const q=trailBirth(p,this.bone(p),(r,d)=>this.value(r,d));
          if(!chain.length||Math.hypot(...q.pos.map((v,k)=>v-chain[chain.length-1].pos[k]))>1e-5||Math.hypot(...q.vel)>0)
            chain.push({...q,age:0,lifetime:life,mass:p.mass||1});
          return;
        }
        const matrix=this.bone(p),yaw=this.value(p.yaw)*Math.PI/180,pitch=this.value(p.pitch)*Math.PI/180,speed=this.value(p.speed);
        const dir=[Math.cos(pitch)*Math.cos(yaw)*speed,Math.cos(pitch)*Math.sin(yaw)*speed,Math.sin(pitch)*speed];
        const pos=transform([0,0,0],matrix),vel=transform(dir,matrix,0);
        if(!chain.length||Math.hypot(...pos.map((v,k)=>v-chain[chain.length-1].pos[k]))>1e-5||speed!==0)
          chain.push({pos,vel,age:0,lifetime:life,mass:p.mass||1});
      }
    });
    this.time+=dt;
  }
  spline(p){
    // The client uses the first SRIB entry (1be3df0). Emission active belongs to trail spawning.
    const endpoint=p.endPointValues?.[0];if(!endpoint||p.ribbonType!==0)return null;
    const start=this.instance.skeleton.nodes[p.boneIndex]?.worldMatrix,end=this.instance.skeleton.nodes[endpoint.boneIndex]?.worldMatrix;
    if(!start||!end)return null;
    const cp=controlPoints(p,endpoint,start,end,(r,d)=>this.value(r,d));
    return {controlPoints:cp,samples:splineSamples(p,cp,start,this.time),size:this.value(p.size),start,endpointBone:endpoint.boneIndex};
  }
  lengthTrail(p,chain){return lengthTrailState(p,chain,this.bone(p),this.value(p.length,0));}
  trailNodes(p,i){const chain=this.ribbons[i];return supportsLengthTrail(p)?this.lengthTrail(p,chain).nodes:chain;}
  ribbonDiagnostics(){return this.report.ribbons.map((p,i)=>{
    const s=this.spline(p),chain=this.trailNodes(p,i),m=this.bone(p),latest=chain[chain.length-1];
    const length=supportsLengthTrail(p)?this.lengthTrail(p,this.ribbons[i]):null;
    return {index:i,type:p.ribbonType,endpointCount:p.endPointValues?.length||0,endpointBone:s?.endpointBone,
      size:s?.size??this.value(p.size),birthSize:latest?.sizes,emitterScale:elementScale(m),
      origin:transform([0,0,0],m),velocity:latest?.vel,controlPoints:s?.controlPoints,
      lengthCulling:length?{maxLength:length.maxLength,ageScale:length.ageScale,clipped:length.clipped,ages:chain.map(q=>q.normalizedAge)}:undefined,
      centerline:s?s.samples.map(q=>q.pos):chain.map(q=>[0,1,2].includes(p.ribbonType)&&!(p.additionalFlags&8)?transform(q.pos,m):q.pos),
      segments:s?s.samples.length-1:Math.max(0,chain.length-1)};
  });}
  materialPasses(index,seen=new Set(),geometry=true){
    if(seen.has(index))return [];seen.add(index);
    const ref=this.report.materialReferences[index];if(!ref)return [];
    if(ref.materialType===1){const material=this.report.materials[ref.materialIndex];return material&&(!geometry||geometryVisible(material))?[{material,alpha:1}]:[];}
    if(ref.materialType===2)return [{material:this.report.displacementMaterials[ref.materialIndex],alpha:1,displacement:true}];
    if(ref.materialType===3){const comp=this.report.composites[ref.materialIndex];return (comp?.sections||[]).flatMap(s=>this.materialPasses(s.materialReferenceIndex,new Set(seen),geometry).map(p=>({...p,alpha:p.alpha*this.value(s.alphaFactor,1)})));}
    return [];
  }
  draw(){
    this.displacement.begin();
    const gl=this.gl,cam=this.scene.camera,shader=this.shader;shader.use();
    gl.uniformMatrix4fv(shader.uniforms.u_vp,false,cam.viewProjectionMatrix);
    gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthMask(false);gl.enable(gl.BLEND);
    const view=cam.viewMatrix,right=[view[0],view[4],view[8]],up=[view[1],view[5],view[9]];
    const normal=normalize(cross(right,up));
    // MAT.priority -> render record +0x2c -> ascending queue comparator.
    // Resolve composite sections before sorting: each standard child has its own priority.
    const passes=this.materialRenderer.transparentPasses();
    const queue=(data,index,source,faceNormal=normal)=>{
      if(!data.length)return;
      for(const pass of this.materialPasses(index))if(pass.material&&!pass.displacement)
        passes.push({data,pass,normal:faceNormal,source,priority:Math.fround(pass.material.priority||0),order:passes.length});
    };
    gl.uniform3fv(shader.uniforms.u_camera,cam.location);gl.uniform3fv(shader.uniforms.u_normal,normal);
    const put=(out,p,uv,c,base=uv)=>out.push(...p,...uv,...c,...base);
    const quad=(out,center,a,b,color,uv,nbt)=>{
      const verts=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([x,y])=>center.map((v,k)=>v+x*a[k]+y*b[k]));
      const tex=[[uv[0],uv[1]+uv[3]],[uv[0]+uv[2],uv[1]+uv[3]],[uv[0]+uv[2],uv[1]],[uv[0],uv[1]]];
      for(const j of [0,1,2,0,2,3]){put(out,verts[j],tex[j],color,[[0,1],[1,1],[1,0],[0,0]][j]);if(nbt)out.push(...nbt);}
    };
    this.report.particles.forEach((p,i)=>{
      const data=[],displaceData=[],matrix=this.bone(p),scale=elementScale(matrix);let live=this.particles[i];
      if(p.flags&1)live=live.slice().sort((a,b)=>{
        const pa=p.additionalFlags&8?a.pos:transform(a.pos,matrix),pb=p.additionalFlags&8?b.pos:transform(b.pos,matrix);
        return p.flags&128?pb[2]-pa[2]:vec3.squaredDistance(pb,cam.location)-vec3.squaredDistance(pa,cam.location);});
      if(p.flags&256)live=live.slice().reverse();
      const displacementPasses=[0,1,7].includes(p.particleType)?this.materialPasses(p.materialReferenceIndex).filter(p=>p.displacement):[];
      for(const q of live){
        const t=clamp(q.age/q.lifetime),s=lifeCurve(q.sizes,t,p.sizeAnimationMiddle,p.sizeHoldTime,p.sizeSmoothingType);
        const rot=lifeCurve(q.rotations,t,p.rotationAnimationMiddle,p.rotationHoldTime,p.rotationSmoothingType,p.sizeAnimationMiddle);
        const color=[0,1,2,3].map(k=>clamp(colorCurve(q.colors.map(c=>c[k]),t,k===3?p.alphaAnimationMiddle:p.colorAnimationMiddle,k===3?p.alphaHoldTime:p.colorHoldTime,p.colorSmoothingType)));
        let pos=p.additionalFlags&8?q.pos:transform(q.pos,matrix);
        let a=right.map((v,k)=>(v*Math.cos(rot)+up[k]*Math.sin(rot))*s),b=up.map((v,k)=>(v*Math.cos(rot)-right[k]*Math.sin(rot))*s);
        if(p.particleType===1||p.particleType===10){
          const velocity=p.additionalFlags&8?q.vel:transform(q.vel,matrix,0);
          [a,b]=tailAxes(velocity,normal,s,p.lengthWidthRatio,p.flags,Math.hypot(...q.vel),Math.hypot(...q.pos.map((v,k)=>v-q.origin[k])));
        }
        if(p.particleType===7)[a,b]=orientedAxes(q.emitterAxes||emitterAxes(matrix),s,rot);
        if(p.particleType===5)[a,b]=terrainAxes(p.facingDirection||[0,0,1],[0,0,1],s,rot);
        if(p.particleType===6)[a,b]=terrainDirectionAxes(q.vel,q.terrainDirection,[0,0,1],s,p.lengthWidthRatio);
        a=a.map(v=>v*scale);b=b.map(v=>v*scale);
        q.renderAxes=[a,b];
        if(p.particleType===10)pos=pos.map((v,k)=>v-b[k]);
        const cols=p.numberOfColumns||1,rows=p.numberOfRows||1,split=p.relativePhase1Length||1;
        let frame=t<split?mix(p.phase1StartImageIndex,p.phase1EndImageIndex,clamp(t/split)):mix(p.phase1EndImageIndex,p.phase2EndImageIndex,clamp((t-split)/(1-split)));
        frame=(Math.floor(frame)+q.frame)%(cols*rows);
        const uv=[(frame%cols)/cols,Math.floor(frame/cols)/rows,1/cols,1/rows];
        quad(data,pos,a,b,color,uv);
        if(displacementPasses.length){
          let tangent=normalize(a),binormal=normalize(b).map(x=>-x),n=normalize(cross(a,b));
          if(p.particleType===7){
            [tangent,binormal]=q.emitterAxes||emitterAxes(matrix);n=normalize(cross(tangent,binormal));
            const sign=Math.sign(n.reduce((sum,x,k)=>sum+x*(cam.location[k]-pos[k]),0));
            tangent=tangent.map(x=>x*sign);binormal=binormal.map(x=>x*sign);n=n.map(x=>x*sign);
          }
          quad(displaceData,pos,a,b,color,uv,[...n,...tangent,...binormal]);
        }
      }
      queue(data,p.materialReferenceIndex,{kind:'particle',index:i},[5,6].includes(p.particleType)?[0,0,cam.location[2]>=matrix[14]?1:-1]:normal);
      for(const pass of displacementPasses)if(pass.material)this.displacement.queue(displaceData,pass.material,pass.alpha);
    });
    gl.uniform3fv(shader.uniforms.u_normal,normal);
    this.report.ribbons.forEach((p,i)=>{
      const spline=this.spline(p);
      if(spline){
        queue(splineVertices(p,spline.samples,spline.controlPoints,normal,(r,d)=>this.value(r,d),elementScale(spline.start)),p.materialReferenceIndex,{kind:'ribbon',index:i});
        return;
      }
      const chain=this.trailNodes(p,i),data=[];
      if(p.ribbonType===0){queue(billboardTrailVertices(p,chain,this.bone(p),normal),p.materialReferenceIndex,{kind:'ribbon',index:i});return;}
      if(p.ribbonType===1){queue(planarTrailVertices(p,chain,this.bone(p)),p.materialReferenceIndex,{kind:'ribbon',index:i});return;}
      if(p.ribbonType===2){queue(cylinderVertices(p,chain,this.bone(p)),p.materialReferenceIndex,{kind:'ribbon',index:i});return;}
      for(let j=1;j<chain.length;j++){
        const a=chain[j-1],b=chain[j],dir=normalize(b.pos.map((x,k)=>x-a.pos[k]));
        const side=normalize(cross(dir,normal));
        const sizes=this.value(p.size,[.1,.1,0]);
        const width=q=>lifeCurve(sizes,q.age/q.lifetime,p.sizeMiddleTime,p.sizeMiddleHoldTime,p.sizeSmoothing);
        const color=q=>[0,1,2,3].map(k=>clamp(lifeCurve([p.baseColoring,p.centerColoring,p.tipColoring].map(x=>this.value(x)[k]/255),q.age/q.lifetime,k===3?p.alphaMiddleTime:p.colorMiddleTime,0,p.colorSmoothing)));
        const aa=width(a),bb=width(b),verts=[a.pos.map((v,k)=>v-side[k]*aa),a.pos.map((v,k)=>v+side[k]*aa),b.pos.map((v,k)=>v+side[k]*bb),b.pos.map((v,k)=>v-side[k]*bb)];
        const uv=[[0,a.age/a.lifetime],[1,a.age/a.lifetime],[1,b.age/b.lifetime],[0,b.age/b.lifetime]];
        for(const k of [0,1,2,0,2,3])put(data,verts[k],uv[k],k<2?color(a):color(b));
      }
      queue(data,p.materialReferenceIndex,{kind:'ribbon',index:i});
    });
    passes.sort((a,b)=>a.priority-b.priority||a.order-b.order);
    this.transparentDrawOrder=passes.map(p=>({...p.source,material:p.pass.material.nameText,priority:p.priority,alpha:p.pass.alpha}));
    this.drawOrder=this.transparentDrawOrder.filter(p=>p.kind!=='mesh');
    for(const p of passes){
      if(p.batch){this.instance.renderBatches([p.batch]);continue;}
      shader.use();gl.uniform3fv(shader.uniforms.u_normal,p.normal);this.drawBatch(p.data,p.pass);
    }
    this.displacement.draw();
    gl.depthMask(true);gl.disable(gl.BLEND);
  }
  drawBatch(data,pass){
    if(!data.length)return;const gl=this.gl,s=this.shader;
    gl.bindBuffer(gl.ARRAY_BUFFER,this.buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),gl.DYNAMIC_DRAW);
    gl.vertexAttribPointer(s.attribs.a_position,3,gl.FLOAT,false,44,0);gl.vertexAttribPointer(s.attribs.a_uv,2,gl.FLOAT,false,44,12);gl.vertexAttribPointer(s.attribs.a_color,4,gl.FLOAT,false,44,20);
    gl.vertexAttribPointer(s.attribs.a_baseuv,2,gl.FLOAT,false,44,36);
    this.materialRenderer.bind(s,pass.material,{particle:true,alpha:pass.alpha});
    gl.drawArrays(gl.TRIANGLES,0,data.length/11);
  }
  stats(){
    const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];let n=0;
    this.particles.forEach((group,i)=>{const p=this.report.particles[i],m=this.bone(p);for(const q of group){const v=p.additionalFlags&8?q.pos:transform(q.pos,m);for(let k=0;k<3;k++){min[k]=Math.min(min[k],v[k]);max[k]=Math.max(max[k],v[k]);}n++;}});
    return {time:this.time,seed:this.seed,liveParticles:n,spawned:this.spawned,
      particleBounds:n?{min,max,center:min.map((v,k)=>(v+max[k])/2)}:null,
      ribbonSegments:this.ribbonDiagnostics().reduce((n,r)=>n+r.segments,0),limitReached:this.limitReached};
  }
}
