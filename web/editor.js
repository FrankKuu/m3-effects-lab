// Actual images from the two independent renderers; no parity score is inferred.
export function setupEditorComparison({api,state,onPause}) {
  const $=id=>document.getElementById(id);
  let pending=false;
  let preparation=null,requestNumber=0;
  function prepare(current){
    return new Promise(resolve=>{
      const id=String(++requestNumber);preparation={id,resolve};
      location.href='lab://prepare-editor?request='+id+'&path='+encodeURIComponent(current.model);
    });
  }
  const run=fn=>async()=>{
    if(pending)return;
    pending=true;$('editor-open').disabled=$('editor-capture').disabled=true;
    try{await fn();}catch(e){$('status').textContent=e.message;}
    finally{pending=false;$('editor-open').disabled=$('editor-capture').disabled=false;}
  };
  $('editor-open').onclick=run(async()=>{
    const current=state();
    if(!current.model)throw Error('请先在 Lab 打开模型');
    $('status').textContent='正在准备官方预览所需的贴图…';
    const result=await prepare(current);
    if(result.cancelled){$('status').textContent='已取消官方预览。';return;}
    if(result.error)throw Error('未打开官方预览：'+result.error);
    if(state().model!==current.model||state().sequence!==current.sequence)throw Error('准备期间模型或动画已切换，请重新点击官方预览。');
    const synced=result.textures.length?`已同步 ${result.textures.length} 个 DDS 到 ${result.destination}。`:'';
    $('status').textContent=synced+'正在打开官方编辑器模型预览…';
    await api('call',{action:'open_editor_preview',args:{path:current.model,sequence:current.sequence}});
    $('status').textContent=synced+'模型已送到官方预览。可在编辑器调整视角、播放或暂停，再点击“抓取对照图”。';
  });
  $('editor-capture').onclick=run(async()=>{
    const current=state();onPause();
    $('status').textContent='正在抓取 Lab 与官方编辑器画面…';
    const value=await api('call',{action:'capture_editor_comparison',args:{}});
    if(state().model!==current.model||state().sequence!==current.sequence)throw Error('截图期间模型或动画已切换；图像已保存，请重新打开官方预览。');
    $('lab-reference').src=value.labImageUrl;$('editor-reference').src=value.imageUrl;
    $('editor-note').textContent='时间、相机、灯光和随机种子未同步；请确认右图模型正确。这组截图尚不代表渲染一致。';
    $('editor-comparison').hidden=false;
    $('status').textContent='对照图已保存：'+value.path;
  });
  $('editor-close').onclick=()=>{$('editor-comparison').hidden=true;};
  return {prepared(id,result){if(preparation?.id!==id)return;const {resolve}=preparation;preparation=null;resolve(result);}};
}
