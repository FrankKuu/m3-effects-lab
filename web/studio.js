export function setupStudio({api,openModel,command,isBusy,onPlay}){
 const $=id=>document.getElementById(id);let items=[],selected=null,loading=false,exporting=false;
 function selection(){for(const b of $('studio-results').children){b.disabled=loading||exporting;b.classList.toggle('selected',b.dataset.path===selected);b.setAttribute('aria-pressed',String(b.dataset.path===selected));}$('studio-export').disabled=loading||exporting||!items.some(i=>i.path===selected);}
 $('studio-export').onclick=()=>{
  if(loading||exporting||isBusy()||!items.some(i=>i.path===selected))return;
  exporting=true;selection();$('studio-message').textContent='请选择导出文件夹…';
  location.href='lab://export-studio?path='+encodeURIComponent(selected);
 };
 function exportFinished(result){
  exporting=false;selection();
  if(result.cancelled)$('studio-message').textContent='已取消导出。';
  else if(result.error)$('studio-message').textContent='导出失败：'+result.error;
  else $('studio-message').textContent=`已导出至 ${result.destination}。M3：models；DDS：${result.copiedTextures.length} 个；保留参考库引用：${result.skippedLibraryTextures.length} 个。`;
 }
 async function load(item){
  if(loading||isBusy())return;loading=true;selection();$('studio-message').textContent='正在载入 '+item.name+'…';
  try{
   await openModel({path:item.path,sequence:item.sequence,time:item.time});
   await command('set_model_position',{x:0,y:0,height:0});
   $('duration').value=item.duration||16;$('timeline').max=$('duration').value;
   await command('render_preview',{sequence:item.sequence,time:item.time,ground:item.ground??true,camera:item.camera});
   selected=item.path;$('studio-message').textContent=item.description;onPlay();
  }catch(e){$('studio-message').textContent='无法预览：'+e.message;}
  finally{loading=false;selection();}
 }
 const ready=api('studio').then(data=>{
  items=data.items;$('studio-count').textContent=items.length+' 个作品';
  $('studio-results').replaceChildren(...items.map(item=>{
   const b=document.createElement('button');b.className='studio-card';b.dataset.path=item.path;
   if(item.thumbnailUrl){const image=document.createElement('img');image.src=item.thumbnailUrl;image.alt='';b.append(image);}
   const title=document.createElement('strong');title.textContent=item.name;
   const desc=document.createElement('span');desc.textContent=item.description;
   const meta=document.createElement('small');meta.textContent='M3 · 点击播放';
   b.append(title,desc,meta);b.onclick=()=>load(item);return b;
  }));$('studio-message').textContent=items.length?'选择作品，浏览实际粒子效果。':data.message||'暂无作品。';selection();
 }).catch(e=>{$('studio-message').textContent='作品读取失败：'+e.message;});
 return {ready,exportFinished,selectPath(path){selected=path;selection();},state:()=>({total:items.length,selected,loading,exporting})};
}
