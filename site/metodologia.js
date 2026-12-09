'use strict';
(()=>{
 const groups=window.METODOLOGIA_DATA, $=id=>document.getElementById(id), group=$('metGroup'), resource=$('metResource'), search=$('metSearch'), dialog=$('metDialog'), img=$('metImage'), area=$('metImageArea');
 const all=groups.flatMap(g=>g.resources.map(r=>({...r,group:g}))); let visible=all, current=null, zoom=1, opener=null;
 const node=(tag,text,cls)=>{const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n;};
 const opt=(v,t)=>{const n=node('option',t);n.value=v;return n;};
 const norm=v=>String(v).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
 const matches=(r)=>norm(search.value).split(/\s+/).every(w=>norm(`${r.code} ${r.title} ${r.group.title}`).includes(w));
 group.replaceChildren(opt('','Todas las agrupaciones'),...groups.map(g=>opt(g.id,`${g.order}. ${g.title}`)));
 function render(){
  const filtered=all.filter(matches), scoped=filtered.filter(r=>!group.value||r.group.id===group.value);
  const previous=resource.value; resource.replaceChildren(opt('','Todos los recursos'),...scoped.map(r=>opt(r.code,`${r.code} · ${r.title}`)));resource.value=scoped.some(r=>r.code===previous)?previous:'';resource.disabled=!scoped.length;
  visible=scoped.filter(r=>!resource.value||r.code===resource.value);
  $('metCount').textContent=`${visible.length} ${visible.length===1?'recurso':'recursos'}`;
  $('metHeading').textContent=groups.find(g=>g.id===group.value)?.title||'Todas las agrupaciones';
  $('metTopics').replaceChildren(...groups.map(g=>{const b=node('button','','met-topic');b.type='button';b.dataset.group=g.id;b.setAttribute('aria-pressed',String(group.value===g.id));b.append(node('span',String(g.order).padStart(2,'0'),'met-index'),node('span',g.title),node('span',String(filtered.filter(r=>r.group.id===g.id).length),'met-topic-count'));b.onclick=()=>{group.value=group.value===g.id?'':g.id;resource.value='';render();$('metTopics').querySelector(`[data-group="${g.id}"]`)?.focus();};return b;}));
  const result=$('metResults');result.replaceChildren();
  if(!visible.length){const e=node('div','','panel empty');e.append(node('h2','No se encontraron recursos'),node('p','Prueba otra búsqueda o limpia los filtros.'));result.append(e);return;}
  for(const g of groups){const list=visible.filter(r=>r.group.id===g.id);if(!list.length)continue;
   const section=node('section','','met-group');section.dataset.group=g.id;const h=node('h3','','met-group-title');h.append(node('span',String(g.order).padStart(2,'0')),document.createTextNode(g.title));section.append(h);const grid=node('div','','met-grid');
   for(const r of list){const b=node('button','','met-card');b.type='button';b.dataset.code=r.code;const thumb=node('div','','met-thumb');const im=node('img');im.src=r.src;im.alt='';im.loading='lazy';im.decoding='async';thumb.append(im);const body=node('div','','met-card-body');const meta=node('div',`RECURSO ${r.code}`,'met-code');if(r.new)meta.append(node('span','Nueva incorporación','met-new'));body.append(meta,node('div',r.title,'met-card-title'),node('span','Ver recurso ↗','met-open'));b.append(thumb,body);b.onclick=()=>open(r,b);grid.append(b);}
   section.append(grid);result.append(section);
  }
 }
 function applyZoom(){if(!current||!dialog.open)return;const availableW=Math.max(1,area.clientWidth-16),availableH=Math.max(1,area.clientHeight-16);const fit=Math.min(availableW/current.width,availableH/current.height,1);img.style.width=`${Math.round(current.width*fit*zoom)}px`;img.style.height=`${Math.round(current.height*fit*zoom)}px`;$('metZoomOut').disabled=zoom<=1;$('metZoomIn').disabled=zoom>=6;}
 function show(r){current=r;zoom=1;const i=visible.findIndex(x=>x.code===r.code);$('metDialogMeta').textContent=`RECURSO ${r.code}${r.new?' · NUEVA INCORPORACIÓN':''}`;$('metDialogTitle').textContent=r.title;$('metDialogGroup').textContent=`${r.group.order}. ${r.group.title}`;$('metPosition').textContent=`${i+1} / ${visible.length}`;$('metPrev').disabled=i<=0;$('metNext').disabled=i>=visible.length-1;$('metImageError').hidden=true;img.alt=`Recurso gráfico ${r.code}: ${r.title}`;img.src=r.src;$('metOriginal').href=r.src;applyZoom();area.scrollTop=0;area.scrollLeft=0;}
 function open(r,b){opener=b;dialog.showModal();document.body.classList.add('met-modal-open');show(r);$('metClose').focus();}
 function step(delta){const i=visible.findIndex(r=>r.code===current?.code);if(visible[i+delta])show(visible[i+delta]);}
 function close(){if(document.fullscreenElement===dialog&&document.exitFullscreen)document.exitFullscreen().catch(()=>{});dialog.close();}
 dialog.addEventListener('close',()=>{dialog.classList.remove('met-maximized');$('metFull').textContent='Pantalla completa';document.body.classList.remove('met-modal-open');opener?.focus();});
 $('metClose').onclick=close; $('metPrev').onclick=()=>step(-1);$('metNext').onclick=()=>step(1);
 $('metZoomIn').onclick=()=>{zoom=Math.min(6,zoom*1.5);applyZoom();};$('metZoomOut').onclick=()=>{zoom=Math.max(1,zoom/1.5);applyZoom();};$('metFit').onclick=()=>{zoom=1;applyZoom();area.scrollTo(0,0);};
 $('metFull').onclick=()=>{const max=dialog.classList.toggle('met-maximized');$('metFull').textContent=max?'Salir de pantalla completa':'Pantalla completa';requestAnimationFrame(applyZoom);};
 img.addEventListener('load',applyZoom);img.addEventListener('error',()=>{$('metImageError').hidden=false;});window.addEventListener('resize',applyZoom);window.addEventListener('hashchange',()=>{if(dialog.open&&location.hash!=='#metodologia')close();});
 dialog.addEventListener('keydown',e=>{if(e.target===area)return;if(e.key==='ArrowRight'){e.preventDefault();step(1);}if(e.key==='ArrowLeft'){e.preventDefault();step(-1);}});
 group.onchange=()=>{resource.value='';render();};resource.onchange=render;search.oninput=()=>{resource.value='';render();};$('metReset').onclick=()=>{search.value='';group.value='';resource.value='';render();};render();
})();
