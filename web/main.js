import {cursorOnPlane,interpolatePosition} from './model-motion.cjs';
import {DISPLACEMENT_REVISION} from './displacement';
import {Ground,GROUND_Z,GROUND_REVISION} from './ground';
import {PROJECTION_REVISION} from './projections';
import {MESH_EMISSION_REVISION} from './mesh-emission.cjs';
import {RIBBON_REVISION} from './ribbon-geometry.cjs';
import {MODEL_REVISION} from './model-transforms.cjs';
import {PARTICLE_REVISION} from './particle-geometry.cjs';
import {installGlobalAnimation} from './animation-tracks.cjs';
import {MATERIAL_REVISION} from './materials';
import Viewer from '../vendor/viewer/src/viewer/viewer';
import m3 from '../vendor/viewer/src/viewer/handlers/m3/handler';
import {Effects} from './effects';
import {setupLibrary} from './library';
import {setupStudio} from './studio';
import {setupEditorComparison} from './editor';
import {setupSequenceSelect} from './sequence-select';

const $=id=>document.getElementById(id),canvas=$('canvas');
const sequencePicker=setupSequenceSelect($('sequence'));
const token=new URLSearchParams(location.search).get('token');
async function api(route,data){const r=await fetch('/api/'+route,{method:data?'POST':'GET',headers:{'Content-Type':'application/json','X-Lab-Token':token},body:data?JSON.stringify(data):undefined});const v=await r.json();if(!r.ok)throw Error(v.error||r.statusText);return v;}
let lastResourceError="",groundEnabled=false;
let modelPosition=[0,0,0],simulationPosition=[0,0,0],followMouse=false;
let instance,effects,report,playing=false,busy=false,sequence=0,elapsed=0,frameError=null;
let camera={yaw:.8,pitch:.5,distance:12,target:[0,0,0]},last=0,carry=0;
const viewer=new Viewer(canvas,{alpha:false,antialias:true,preserveDrawingBuffer:true});
const ground=new Ground(viewer);
viewer.on('error',e=>{lastResourceError=String(e.reason?.message||e.reason||e.error);console.error(e.reason?.stack||e.reason||e.error);$('status').textContent='资源错误：'+String(e.reason||e.error);});
viewer.addHandler(m3);const scene=viewer.addScene();scene.color.set([.035,.047,.06]);
function resize(){const w=Math.max(1,Math.floor(canvas.clientWidth)),h=Math.max(1,Math.floor(canvas.clientHeight));if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}scene.viewport.set([0,0,w,h]);scene.camera.perspective(Math.PI/4,w/h,.01,100000);}
function updateCamera(){const {yaw,pitch,distance:d,target:t}=camera;scene.camera.moveToAndFace([t[0]+d*Math.cos(pitch)*Math.cos(yaw),t[1]+d*Math.cos(pitch)*Math.sin(yaw),t[2]+d*Math.sin(pitch)],t,[0,0,1]);scene.camera.update();}
function render(){if(instance&&!effects?.materialRenderer.meshAttached)return;resize();updateCamera();viewer.update(0);if(instance)instance.updateSkeletonAndBoneTexture(0);viewer.startFrame();const gl=viewer.gl;gl.clearColor(.035,.047,.06,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);scene.startFrame();if(groundEnabled)ground.draw(scene.camera,camera.distance);effects?.projections.draw(groundEnabled,GROUND_Z);effects?.materialRenderer.prepareMesh();effects?.materialRenderer.drawOpaque();if(effects)effects.draw();gl.finish();}
function setFrame(t){if(!instance)return;instance.animationTime=t*1000;const seq=instance.model.sequences[sequence];instance.frame=seq?seq.interval[0]+((t*1000)%Math.max(1,seq.interval[1]-seq.interval[0])):0;instance.forced=true;instance.updateSkeletonAndBoneTexture(0);}
function applyModelPosition(position){
 if(!Array.isArray(position)||position.length!==3||!position.every(v=>Number.isFinite(v)&&Math.abs(v)<=1e6))throw Error('模型位置必须是 ±1000000 范围内的 XYZ 数值');
 modelPosition=position.slice();instance?.setLocation(modelPosition);if($('model-height').valueAsNumber!==modelPosition[2])$('model-height').value=modelPosition[2];
 if(!playing)simulationPosition=modelPosition.slice();
}
function step(position=modelPosition){const prev=elapsed===0?-1:instance.frame;instance.setLocation(position);elapsed+=1/120;setFrame(elapsed);effects.step(1/120,prev);simulationPosition=position.slice();}
function reset(seed=Number($('seed').value)){elapsed=0;carry=0;effects?.reset(seed);simulationPosition=modelPosition.slice();instance?.setLocation(modelPosition);setFrame(0);}
function seek(t,seed=Number($('seed').value)){if(!Number.isFinite(t)||t<0||t>60)throw Error('时间必须在 0–60 秒之间');playing=false;reset(seed);const n=Math.round(t*120);for(let i=0;i<n;i++)step();render();sync();}
function sync(){const stats=effects?.stats();$('time').textContent=elapsed.toFixed(3)+' s';$('timeline').value=elapsed;$('count').textContent=(stats?.liveParticles||0)+' 粒子';$('play').textContent=playing?'Ⅱ':'▶';$('play').disabled=busy||!instance||!effects?.materialRenderer.meshAttached;$('play').setAttribute('aria-pressed',String(playing));$('sequence').disabled=busy||!instance?.model.sequences.length;sequencePicker.sync();}
function fit(){
 if(!instance)return;
 const lo=report.bounds?.minBorder,hi=report.bounds?.maxBorder,points=[];
 if(lo&&hi){points.push(['x','y','z'].map((k,i)=>lo[k]+modelPosition[i]),['x','y','z'].map((k,i)=>hi[k]+modelPosition[i]));}
 for(const r of effects?.ribbonDiagnostics()||[])if(r.centerline)points.push(...r.centerline);
 const bounds=effects?.stats().particleBounds;if(bounds)points.push(bounds.min,bounds.max);
 if(points.length){
  const min=[0,1,2].map(k=>Math.min(...points.map(p=>p[k]))),max=[0,1,2].map(k=>Math.max(...points.map(p=>p[k])));
  camera.target=min.map((v,k)=>(v+max[k])/2);
  const radius=Math.hypot(...max.map((v,k)=>v-min[k]))/2;
  const halfFov=Math.atan(Math.tan(Math.PI/8)*Math.min(1,canvas.clientWidth/Math.max(1,canvas.clientHeight)));
  camera.distance=Math.max(.3,radius/Math.sin(halfFov)*1.05);
 }else{camera.distance=Math.max(.3,(report.bounds?.radius||2)*3);camera.target=modelPosition.slice();}
 render();
}
async function openModel(args){
  if(busy)throw Error('模型正在载入，请稍候');
  lastResourceError='';frameError=null;playing=false;busy=true;sync();$('status').textContent='读取模型、动画和纹理…';
  const oldResources=viewer.resources.slice();
  try{
    const next=await api('inspect',{path:args.path});
    const textures=new Map();
    await Promise.all(Object.entries(next.textureUrls).map(async([name,url])=>{const r=await fetch(url);if(!r.ok)throw Error('无法读取纹理 '+name);textures.set(name,await r.arrayBuffer());}));
    const binary=await(await fetch(next.modelUrl)).arrayBuffer();
    const model=await viewer.load(binary,src=>{
      if(typeof src!=='string')return src;
      const found=textures.get(src.replace(/\\/g,'/').toLowerCase())||textures.get(src.toLowerCase());
      if(found)return found;
      // Explicit missing-resource report remains visible; no network fallback.
      const c=document.createElement('canvas');c.width=c.height=2;const g=c.getContext('2d');g.fillStyle='#ff00ff';g.fillRect(0,0,2,2);return c;
    });
    if(!model)throw Error(lastResourceError||'M3 解析或模型初始化失败');
    await viewer.whenAllLoaded();
    effects?.dispose();scene.clear();for(const resource of oldResources)viewer.unload(resource);report=next;instance=model.addInstance();scene.addInstance(instance);
    applyModelPosition([0,0,modelPosition[2]]);
    instance.skeleton.billboardBehaviors=next.billboards||[];
    sequence=Math.max(0,Math.min(args.sequence||0,model.sequences.length-1));instance.setSequence(model.sequences.length?sequence:-1);
    // Lab owns the fixed-step clock. Scene updates cannot advance the sequence.
    instance.updateAnimations=()=>{};
    installGlobalAnimation(instance);
    effects=new Effects(viewer,scene,instance,report);await effects.loadTextures();effects.materialRenderer.attachMesh();
    $('name').textContent=report.name;$('modelTag').textContent='M3 / '+report.particles.length+' PAR · '+report.ribbons.length+' RIB';$('empty').hidden=true;
    $('path').value=args.path;$('seed').value=args.seed??12345;
    $('sequence').replaceChildren(...model.sequences.map((s,i)=>{const o=document.createElement('option');o.value=i;o.textContent=s.name;return o;}));$('sequence').value=sequence;if(!model.sequences.length){const o=document.createElement('option');o.value=0;o.textContent='无动画';$('sequence').append(o);}
    $('emitters').replaceChildren(...[...report.particles.map((p,i)=>({p,name:'PAR '+String(i).padStart(2,'0'),type:'类型 '+p.particleType})),...report.ribbons.map((p,i)=>({p,name:'RIB '+String(i).padStart(2,'0'),type:'条带 '+p.ribbonType}))].map(({p,name,type})=>{const b=document.createElement('button');b.className='emitter';b.textContent=name;const s=document.createElement('span');s.textContent=type;b.append(s);b.onclick=()=>{$('parameters').textContent=JSON.stringify(p,null,2);};return b;}));
    const warnings=[...report.warnings,...report.missingTextures.map(x=>'缺失纹理：'+x)];
    $('warnings').replaceChildren(...warnings.map(x=>{const li=document.createElement('li');li.textContent=x;return li;}));$('warningCount').textContent=warnings.length+' 项兼容性说明';$('support').textContent='待官方对照';
    $('status').textContent=`已加载 ${model.bones.length} 根骨骼、${model.batches.length} 个网格批次。${report.missingTextures.length?'部分纹理缺失：网格使用紫色占位，粒子纹理通道被省略。':'纹理已就绪。'}`;
    reset();viewer.update(0);seek(args.time??0.5);fit();
    $('editor-comparison').hidden=true;
    library.selectPath(report.path);studio.selectPath(report.path);
    $('parameters').textContent='{ }';
    return state();
  }finally{busy=false;sync();}
}
function state(){return {ready:true,playing,busy,modelPosition:modelPosition.slice(),followMouse,ground:groundEnabled,playbackError:frameError,modelRevision:MODEL_REVISION,displacementRevision:DISPLACEMENT_REVISION,projectionRevision:PROJECTION_REVISION,groundRevision:GROUND_REVISION,materialRevision:MATERIAL_REVISION,particleRevision:PARTICLE_REVISION,ribbonRevision:RIBBON_REVISION,meshEmissionRevision:MESH_EMISSION_REVISION,model:report?.path||null,sequence,camera,...effects?.stats(),missingTextures:report?.missingTextures||[],warnings:report?.warnings||[],officialParityVerified:false};}
function applyCamera(values){
  const next={...camera,...values};
  if(![next.yaw,next.pitch,next.distance].every(Number.isFinite)||next.distance<=0||Math.abs(next.pitch)>=Math.PI/2||!Array.isArray(next.target)||next.target.length!==3||!next.target.every(Number.isFinite))throw Error('相机必须使用有限数值、正距离、三维目标点，俯仰角须在 (-π/2,π/2) 内');
  camera=next;
}
async function command(action,args){
  if(action==='open_model')return openModel(args);
  if(action==='render_preview'&&args.preserveSimulation!=null&&typeof args.preserveSimulation!=='boolean')throw Error('preserveSimulation 必须是布尔值');
  if(action==='render_preview'&&args.preserveSimulation&&['path','sequence','time','seed'].some(k=>args[k]!=null))throw Error('保留现场截图不能同时指定模型、动画、时间或种子');
  if(action==='render_preview'&&args.path&&(!instance||args.path!==report.path))await openModel(args);
  if(!instance)throw Error('请先打开 M3 模型');
  if(action==='set_sequence'){sequence=Number(args.sequence);if(!Number.isInteger(sequence)||sequence<0||sequence>=instance.model.sequences.length)throw Error('无效动画序列');instance.setSequence(sequence);$('sequence').value=sequence;seek(0);}
  if(action==='set_model_position'){applyModelPosition([args.x??modelPosition[0],args.y??modelPosition[1],args.height??modelPosition[2]]);render();}
  if(action==='set_camera'){applyCamera(args);render();}
  if(action==='set_time')seek(Number(args.time),args.seed??Number($('seed').value));
  if(action==='render_preview'){
    if(args.ground??groundEnabled)await ground.ready;
    if(args.ground!=null){if(typeof args.ground!=='boolean')throw Error('ground 必须是布尔值');groundEnabled=args.ground;$('ground').checked=groundEnabled;}
    if(args.path&&args.path!==report.path)await openModel(args);
    if(args.sequence!=null){sequence=args.sequence;if(!instance.model.sequences[sequence])throw Error('无效动画序列');instance.setSequence(sequence);$('sequence').value=sequence;}
    if(args.camera)applyCamera(args.camera);
    if(args.preserveSimulation)render();else seek(args.time??elapsed,args.seed??Number($('seed').value));
    return {...state(),png:canvas.toDataURL('image/png'),width:canvas.width,height:canvas.height};
  }
  return state();
}
async function poll(){try{const item=await api('next');if(item){let result;try{result=await command(item.action,item.args);}catch(e){result={error:String(e.message||e)};$('status').textContent=result.error;}await api('result',{id:item.id,result});}await api('state',state());}catch(e){console.error(e);}setTimeout(poll,150);}
const guarded=fn=>async()=>{try{await fn();}catch(e){$('status').textContent=String(e.message||e);console.error(e);}};
$('model-height').oninput=()=>{const input=$('model-height');if(input.value===''||!Number.isFinite(input.valueAsNumber))return;try{applyModelPosition([modelPosition[0],modelPosition[1],input.valueAsNumber]);render();}catch(e){$('status').textContent=e.message;}};
$('model-height').onchange=()=>{$('model-height').value=modelPosition[2];};
$('follow-mouse').onchange=()=>{
 followMouse=$('follow-mouse').checked;canvas.parentElement.classList.toggle('following',followMouse);
 if(!followMouse){applyModelPosition([0,0,modelPosition[2]]);render();}
};
$('ground').title='世界坐标网格';
$('ground').onchange=guarded(async()=>{groundEnabled=$('ground').checked;if(groundEnabled)await ground.ready;render();});
$('load').onclick=guarded(()=>openModel({path:$('path').value}));$('open').onclick=()=>{location.href='lab://open';};
$('examples').onchange=guarded(()=>openModel({path:$('examples').value}));
$('sequence').onchange=guarded(async()=>{const resume=playing;await command('set_sequence',{sequence:Number($('sequence').value)});playing=resume;last=performance.now();sync();});
$('play').onclick=()=>{if(instance&&!busy&&effects?.materialRenderer.meshAttached){frameError=null;playing=!playing;last=performance.now();}sync();};$('reset').onclick=()=>{reset();render();sync();};$('fit').onclick=fit;
$('timeline').oninput=guarded(()=>seek(Number($('timeline').value)));$('duration').onchange=()=>{$('timeline').max=$('duration').value;};
$('capture').onclick=guarded(async()=>{const request=api('call',{action:'render_preview',args:{preserveSimulation:true}});$('status').textContent='正在保存截图…';const result=await request;$('status').textContent='截图已保存：'+result.path;});
let drag;canvas.oncontextmenu=e=>e.preventDefault();canvas.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,button:e.button};canvas.setPointerCapture(e.pointerId);};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=()=>drag=null;
canvas.onpointermove=e=>{
 if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.x=e.clientX;drag.y=e.clientY;
  if(drag.button===2){const k=camera.distance*.0015;camera.target[0]+=Math.sin(camera.yaw)*dx*k;camera.target[1]-=Math.cos(camera.yaw)*dx*k;camera.target[2]+=dy*k;}
  else{camera.yaw-=dx*.006;camera.pitch=Math.max(-1.5,Math.min(1.5,camera.pitch+dy*.006));}render();return;
 }
 if(!followMouse||!instance||busy||e.buttons)return;
 const rect=canvas.getBoundingClientRect();if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)return;
 resize();updateCamera();
 const hit=cursorOnPlane(scene.camera.inverseViewProjectionMatrix,2*(e.clientX-rect.left)/rect.width-1,1-2*(e.clientY-rect.top)/rect.height,modelPosition[2],scene.camera.location,camera.distance*100);
 if(hit){applyModelPosition(hit);render();}
};
canvas.onwheel=e=>{e.preventDefault();camera.distance=Math.max(.05,camera.distance*Math.exp(e.deltaY*.001));render();};
function frame(now){
 try{
  if(!frameError){
   if(playing&&effects&&!busy){carry+=Math.min(.1,(now-last)/1000);const steps=Math.min(12,Math.floor(carry*120)),start=simulationPosition.slice(),end=modelPosition.slice();for(let i=1;i<=steps;i++){step(interpolatePosition(start,end,i/steps));carry-=1/120;}instance.setLocation(modelPosition);if(elapsed>Number($('duration').value))reset();}
   render();
  }
 }catch(e){playing=false;frameError=String(e.message||e);$('status').textContent='播放已暂停：'+frameError;console.error(e);}
 finally{last=now;requestAnimationFrame(frame);}
 sync();
}
function diagnostics(){
 const gl=viewer.gl;
 return {projections:effects?.projections.records,geometry:instance?.model.vertexLayout,animation:effects?.animationDiagnostics(),instancePosition:instance?Array.from(instance.worldLocation):null,displacement:{drawCalls:effects?.displacement.drawCalls||0,materials:report?.displacementMaterials?.length||0},emitters:effects?.emitterDiagnostics(),drawOrder:instance?.model.batches.map(b=>b.labPass),effectDrawOrder:effects?.drawOrder,transparentDrawOrder:effects?.transparentDrawOrder,ribbons:effects?.ribbonDiagnostics(),regions:instance?.model.regions.map(r=>({regionUV:r.regionUV,uvwMult:r.uvwMult,uvwOffset:r.uvwOffset})),billboardBones:instance?.skeleton.billboardBehaviors.map(b=>({index:b.boneIndex,type:b.billboardType,worldMatrix:Array.from(instance.skeleton.nodes[b.boneIndex]?.worldMatrix||[])})),modelRevision:MODEL_REVISION,displacementRevision:DISPLACEMENT_REVISION,projectionRevision:PROJECTION_REVISION,groundRevision:GROUND_REVISION,materialRevision:MATERIAL_REVISION,particleRevision:PARTICLE_REVISION,ribbonRevision:RIBBON_REVISION,meshEmissionRevision:MESH_EMISSION_REVISION,materialFeatures:['standard-layers','dual-emissive','dual-alpha-mask','environment-constant-and-uv-layers','fresnel-scalar','normal-blending','composite-standard-children','particle-scene-displacement'],unsupportedMaterialTypes:[...new Set((report?.materialReferences||[]).filter(r=>![1,2,3].includes(r.materialType)).map(r=>r.materialType))],library:library.state(),studio:studio.state(),webglError:gl.getError(),meshBatches:instance?.model.batches.length,materials:instance?.model.materials?.flat().map(m=>({name:m.name,layers:m.layers?.map(l=>({type:l.type,active:l.active,color:Array.from(l.layer?.color?.initValue||[]),flags:l.layer?.flags,texture:!!l.texture?.texture}))}))};
}
const library=setupLibrary({api,openModel,isBusy:()=>busy,onPlay:()=>{playing=true;sync();}});
const studio=setupStudio({api,openModel,command,isBusy:()=>busy,onPlay:()=>{playing=true;sync();}});
const editor=setupEditorComparison({api,state,onPause:()=>{playing=false;sync();}});
window.lab={command,state,diagnostics,library,studio,editor};
api('examples').then(files=>{for(const path of files){const o=document.createElement('option');o.value=path;o.textContent=path.split(/[\\/]/).pop();$('examples').append(o);}});
poll();requestAnimationFrame(frame);
