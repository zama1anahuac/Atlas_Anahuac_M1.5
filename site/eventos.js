'use strict';
(()=>{
 const events=window.EVENTS_DATA, get=id=>document.getElementById(id), scope=get('eventScope'),type=get('eventType'),audience=get('eventAudience'),region=get('eventRegion'),date=get('eventDate'),search=get('eventSearch'),results=get('eventResults');
 const make=(tag,text,cls)=>{const node=document.createElement(tag);if(text)node.textContent=text;if(cls)node.className=cls;return node;};
 const categories=['Foro','Coloquio','Congreso','Simposio','Concurso','Conferencia','Taller','Reunión','Encuentro','Asamblea','Seminario','Otro'];
 type.append(new Option('Todos los tipos',''),...categories.filter(c=>c!=='Otro'||events.some(e=>e.category===c)).map(c=>new Option(c,c)));
 const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 const card=e=>{const a=make('article','','event-card');a.dataset.eventId=e.id;const tags=make('div','','event-tags');tags.append(make('span',e.scope),make('span',e.type),make('span',e.dateStatus,e.dateStatus==='Por confirmar'?'pending':''));a.append(tags,make('h3',e.name));const facts=make('dl','','event-facts');for(const [k,v] of [['Fecha',e.date],['Sede',e.place||'Por verificar'],['Estado',e.state],['Organiza',e.organizer],['Público objetivo',e.audience]]){if(v)facts.append(make('dt',k),make('dd',v));}a.append(facts);const footer=make('div','','event-footer');if(e.url){const link=make('a','Consultar enlace de referencia ↗');link.href=e.url;link.target='_blank';link.rel='noopener noreferrer';footer.append(link);}else footer.append(make('span','Enlace no disponible'));footer.append(make('small',e.linkNote,e.linkFlag?'link-alert':''),make('small','Fuente: '+e.source+' · fila '+e.row+' · '+e.id,'event-source'));a.append(footer);return a;};
 const months=['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];
 const monthSelect=get('calMonth'),days=get('calDays'),prev=get('calPrev'),next=get('calNext');
 months.forEach((name,i)=>monthSelect.add(new Option(name+' 2027',String(i))));
 const iso=(m,d)=>`2027-${String(m+1).padStart(2,'0')}-${String(d).padStart(2,'0')}`;
 const lastDay=m=>new Date(2027,m+1,0).getDate();
 const overlaps=(e,a,b)=>!!e.startDate&&e.startDate<=b&&e.endDate>=a;
 const dayLabel=(m,d)=>`${d} de ${months[m].toLowerCase()} de 2027`;
 const groups=[['Internacional','international'],['Nacional','national'],['Yucatán-Campeche-Q. Roo','peninsula']];
 let month=0,selection='all',selectedDay=null;
 function baseList(){const query=norm(search.value.trim());return events.filter(e=>(!scope.value||e.scope===scope.value)&&(!type.value||e.category===type.value)&&(!audience.value||e.audience===audience.value)&&(!region.value||e.source===region.value)&&(!date.value||e.dateStatus===date.value)&&(!query||norm([e.name,e.place,e.type,e.state,e.organizer,e.date].join(' ')).includes(query)));}
 function drawCalendar(list){
   monthSelect.value=String(month);prev.disabled=month===0;next.disabled=month===11;
   const monthEvents=list.filter(e=>overlaps(e,iso(month,1),iso(month,lastDay(month))));
   const pending=list.filter(e=>!e.startDate).length;
   get('calSummary').textContent=monthEvents.length+' '+(monthEvents.length===1?'evento':'eventos')+' en '+months[month].toLowerCase()+' · '+pending+' sin fecha con los filtros actuales';
   get('calShowPending').textContent='Sin fecha ('+pending+')';
   get('calShowMonth').setAttribute('aria-pressed',String(selection==='month'));
   get('calShowAll').setAttribute('aria-pressed',String(selection==='all'));
   get('calShowPending').setAttribute('aria-pressed',String(selection==='pending'));
   days.replaceChildren();const offset=(new Date(2027,month,1).getDay()+6)%7;
   for(let i=0;i<offset;i++){const blank=make('span','','cal-blank');blank.setAttribute('aria-hidden','true');days.append(blank);}
   for(let d=1;d<=lastDay(month);d++){
     const key=iso(month,d), matches=monthEvents.filter(e=>overlaps(e,key,key));
     const cell=make('button','','cal-day'+(matches.length?' has-events':''));cell.type='button';cell.dataset.date=key;cell.dataset.count=String(matches.length);
     cell.setAttribute('aria-label',dayLabel(month,d)+', '+matches.length+' '+(matches.length===1?'evento':'eventos'));
     cell.setAttribute('aria-pressed',String(selection==='day'&&selectedDay===key));
     cell.append(make('span',String(d),'cal-number'));
     if(matches.length){const markers=make('span','','cal-markers');markers.setAttribute('aria-hidden','true');for(const [source,cls] of groups){if(matches.some(e=>e.source===source))markers.append(make('i','','cal-dot '+cls));}cell.append(markers,make('span',String(matches.length),'cal-count'));}
     cell.addEventListener('click',()=>{selection='day';selectedDay=key;render();days.querySelector('[data-date="'+key+'"]').focus();});days.append(cell);
   }
 }
 function render(){const base=baseList();drawCalendar(base);let list=base;
   if(selection==='day')list=base.filter(e=>overlaps(e,selectedDay,selectedDay));
   if(selection==='month')list=base.filter(e=>overlaps(e,iso(month,1),iso(month,lastDay(month))));
   if(selection==='pending')list=base.filter(e=>!e.startDate);
   if(selection==='day'||selection==='month')list=[...list].sort((a,b)=>a.startDate.localeCompare(b.startDate)||a.id.localeCompare(b.id));
   get('calSelection').textContent=selection==='day'?dayLabel(month,Number(selectedDay.slice(-2))):selection==='month'?months[month]+' 2027':selection==='pending'?'Eventos sin fecha indicada':'Todas las fechas';
   get('eventCount').textContent=list.length+' '+(list.length===1?'evento':'eventos');results.replaceChildren();if(!list.length){const box=make('div','','panel empty');box.append(make('h2','No hay coincidencias'),make('p',['Estudiantes','Profesores','Investigadores'].includes(audience.value)?'El archivo no identifica el público de los eventos. Elige «Por verificar» o elimina ese filtro para consultar el catálogo.':'No hay eventos con esta selección. Cambia de día, mes o filtro, o consulta todos los eventos.'));results.append(box);}else results.append(...list.map(card));
 }
 function changeMonth(m){month=Math.max(0,Math.min(11,m));if(selection==='day'){selection='month';selectedDay=null;}render();}
 prev.addEventListener('click',()=>changeMonth(month-1));next.addEventListener('click',()=>changeMonth(month+1));monthSelect.addEventListener('change',()=>changeMonth(Number(monthSelect.value)));
 get('calShowMonth').addEventListener('click',()=>{selection='month';selectedDay=null;render();});
 get('calShowPending').addEventListener('click',()=>{selection='pending';selectedDay=null;render();});
 get('calShowAll').addEventListener('click',()=>{selection='all';selectedDay=null;render();});
 for(const input of [scope,type,audience,region,date])input.addEventListener('change',render);search.addEventListener('input',render);get('eventReset').addEventListener('click',()=>{for(const input of [scope,type,audience,region,date,search])input.value='';selection='all';selectedDay=null;month=0;render();});render();
})();
