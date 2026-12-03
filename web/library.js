// Browsing stays independent of renderer internals; loading uses the same M3 path.
export function setupLibrary({api,openModel,isBusy,onPlay}){
  const $=id=>document.getElementById(id);
  let data={items:[]},filtered=[],selected=null,loading=false;
  function tab(library){
    $('library-pane').hidden=!library;$('studio-pane').hidden=library;
    $('tab-library').setAttribute('aria-selected',String(library));
    $('tab-controls').setAttribute('aria-selected',String(!library));
  }
  $('tab-library').onclick=()=>tab(true);$('tab-controls').onclick=()=>tab(false);
  function updateNavigation(){
    const i=filtered.findIndex(x=>x.path===selected);
    $('library-prev').disabled=loading||i<=0;
    $('library-next').disabled=loading||!filtered.length||i>=filtered.length-1;
    for(const b of $('library-results').children){
      b.disabled=loading;b.classList.toggle('selected',b.dataset.path===selected);
      b.setAttribute('aria-pressed',String(b.dataset.path===selected));
    }
  }
  async function load(item){
    if(!item||loading||isBusy())return;
    loading=true;updateNavigation();$('library-message').textContent='正在载入 '+item.name+'…';
    try{
      await openModel({path:item.path});selected=item.path;
      $('library-message').textContent=item.description||item.name;
      if($('library-autoplay').checked)onPlay();
    }catch(e){$('library-message').textContent='无法预览：'+e.message;}
    finally{loading=false;updateNavigation();}
  }
  function filter(){
    const terms=$('library-search').value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const category=$('library-category').value,kind=$('library-kind').value;
    filtered=data.items.filter(x=>terms.every(t=>(x.name+' '+x.description+' '+x.relativePath).toLowerCase().includes(t))&&(!category||x.category===category)&&(!kind||(kind==='particles'&&x.particles>0)||(kind==='ribbons'&&x.ribbons>0)||(kind==='complete'&&!x.missingTextures)));
    $('library-count').textContent=`${filtered.length} / ${data.items.length} 个模型`;
    $('library-results').replaceChildren(...filtered.map(item=>{
      const b=document.createElement('button');b.className='library-item';b.dataset.path=item.path;b.title=item.relativePath;
      const desc=document.createElement('strong');desc.textContent=item.description.replace(/^[（(]|[）)]$/g,'')||item.name;
      const name=document.createElement('span');name.className='library-filename';name.textContent=item.name;
      const meta=document.createElement('small');meta.textContent=`${item.particles} 粒子发射器 · ${item.ribbons} 条带`+(item.missingTextures?` · 缺 ${item.missingTextures} 个依赖`:' · 贴图齐全');
      if(item.missingTextures)meta.className='missing';
      b.append(desc,name,meta);b.onclick=()=>load(item);return b;
    }));
    $('library-no-results').hidden=filtered.length>0;updateNavigation();
  }
  $('library-search').oninput=filter;$('library-category').onchange=filter;$('library-kind').onchange=filter;
  $('library-search').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();load(filtered[0]);}if(e.key==='Escape'){$('library-search').value='';filter();}};
  $('library-prev').onclick=()=>load(filtered[filtered.findIndex(x=>x.path===selected)-1]);
  $('library-next').onclick=()=>load(filtered[filtered.findIndex(x=>x.path===selected)+1]);
  const ready=api('library').then(result=>{
    data=result;
    for(const value of [...new Set(data.items.map(x=>x.category))].sort()){
      const o=document.createElement('option');o.value=value;o.textContent=({effects:'特效',doodads:'装饰',units:'单位'})[value.toLowerCase()]||value;$('library-category').append(o);
    }
    $('library-message').textContent=data.message||`单击预览 · 自动匹配库内贴图。清单另有 ${data.missingModels} 个模型源文件缺失。`;
    filter();
  }).catch(e=>{$('library-message').textContent='参考库读取失败：'+e.message;});
  return {ready,selectPath(path){selected=path;updateNavigation();},state:()=>({total:data.items.length,filtered:filtered.length,selected,loading,root:data.root})};
}
