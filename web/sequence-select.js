// Qt's native select popup can retain hover backgrounds while WebGL repaints.
// Keep the select as the value/change source, but render its popup in the page.
export function setupSequenceSelect(select){
  select.hidden=true;
  const host=document.createElement('span');host.className='sequence-picker';
  const button=document.createElement('button');button.id='sequence-picker';button.type='button';
  button.setAttribute('role','combobox');button.setAttribute('aria-label','动画');
  button.setAttribute('aria-haspopup','listbox');button.setAttribute('aria-expanded','false');
  button.setAttribute('aria-controls','sequence-options');
  const list=document.createElement('span');list.id='sequence-options';list.hidden=true;
  list.setAttribute('role','listbox');list.setAttribute('aria-label','动画');
  host.append(button,list);select.after(host);
  select.closest('label')?.setAttribute('for',button.id);
  let active=0,signature='',value,disabled,rows=[];
  function close(){list.hidden=true;button.setAttribute('aria-expanded','false');button.removeAttribute('aria-activedescendant');}
  function focusRow(i){
    active=Math.max(0,Math.min(rows.length-1,i));
    rows.forEach((row,j)=>row.classList.toggle('active',j===active));
    if(rows[active]){button.setAttribute('aria-activedescendant',rows[active].id);rows[active].scrollIntoView({block:'nearest'});}
  }
  function commit(i){
    if(!select.options[i]||select.disabled)return;
    const changed=select.selectedIndex!==i;select.selectedIndex=i;close();sync();button.focus();
    if(changed)select.dispatchEvent(new Event('change',{bubbles:true}));
  }
  function sync(){
    const next=Array.from(select.options,o=>[o.value,o.textContent]);
    const key=JSON.stringify(next);
    if(key!==signature){
      signature=key;close();
      rows=next.map(([v,name],i)=>{
        const row=document.createElement('span');row.id='sequence-option-'+i;
        row.setAttribute('role','option');row.textContent=name;
        row.addEventListener('pointermove',()=>focusRow(i));
        row.addEventListener('click',e=>{e.preventDefault();commit(i);});return row;
      });list.replaceChildren(...rows);value=undefined;
    }
    if(value!==select.value){
      value=select.value;button.textContent=select.selectedOptions[0]?.textContent||'无动画';
      rows.forEach((row,i)=>row.setAttribute('aria-selected',String(i===select.selectedIndex)));
      if(!list.hidden)focusRow(select.selectedIndex);
    }
    if(disabled!==select.disabled){disabled=select.disabled;button.disabled=disabled;if(disabled)close();}
  }
  function open(){sync();if(button.disabled)return;list.hidden=false;button.setAttribute('aria-expanded','true');focusRow(select.selectedIndex);}
  button.addEventListener('click',()=>list.hidden?open():close());
  list.addEventListener('pointerdown',e=>e.preventDefault());
  button.addEventListener('keydown',e=>{
    if(e.key==='Escape'){close();return;}
    if(e.key==='Tab'){close();return;}
    if(['ArrowDown','ArrowUp','Home','End'].includes(e.key)){
      e.preventDefault();const wasClosed=list.hidden;if(wasClosed)open();
      if(e.key==='Home')focusRow(0);else if(e.key==='End')focusRow(rows.length-1);
      else if(!wasClosed)focusRow(active+(e.key==='ArrowDown'?1:-1));
    }else if((e.key==='Enter'||e.key===' ')&&!list.hidden){e.preventDefault();commit(active);}
  });
  document.addEventListener('pointerdown',e=>{if(!host.contains(e.target))close();});
  host.addEventListener('focusout',e=>{if(!host.contains(e.relatedTarget))close();});
  sync();return {sync};
}
