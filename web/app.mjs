import {mountGame} from './timeline.mjs';
import {filterRecords,csv,loadSaved,safeExternal} from './model.mjs?v=2';
const $=id=>document.getElementById(id),el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
const key='coolcode:signalrelics:saved:v1';let data,config,group='',saved=new Set(),savedOnly=false,selected=[],limit=48,visible=[];
const link=(title,url)=>{const a=el('a',title);a.href=safeExternal(url);a.target='_blank';a.rel='noopener noreferrer';return a;};
const button=(title,fn)=>{const b=el('button',title);b.type='button';b.addEventListener('click',fn);return b;};
function picture(r){const box=el('figure',undefined,'object-image');if(r.image&&safeExternal(r.image.url)){const img=el('img');img.alt=r.title;img.loading='lazy';img.referrerPolicy='no-referrer';img.src=r.image.url;img.addEventListener('error',()=>{img.remove();box.append(el('span','Preview unavailable · open museum record'));},{once:true});box.append(img);}else box.append(el('span','Museum record · no supported preview'));return box;}
function credit(r){const p=el('p',undefined,'credit');if(r.image){p.append(document.createTextNode(`${r.image.copyright||r.image.credit||'Science Museum Group'} · `),link(r.image.licence,r.image.licenceUrl));}else p.textContent='See the museum record for image rights.';return p;}
function details(r){const d=el('dl');for(const [name,value]of [['Museum date',r.date],['Maker',r.makers.join('; ')||'Not recorded'],['Place made',r.places.join('; ')||'Not recorded'],['Material',r.materials.join('; ')||'Not recorded'],['Object terms',r.terms.join('; ')],['Museum ID',r.id]])d.append(el('dt',name),el('dd',value));
 if(r.sourceYears){
  const note = r.start === null ? 'Year filters exclude this object.' : 'Year filters use ' + r.start + ' from the displayed date.';
  d.append(el('dt','Year filters'),el('dd','The catalogue lists an end year (' + r.sourceYears.to + ') before its start year (' + r.sourceYears.from + '). ' + note));
 }
 return d;
}

let inspecting = 0;
function showObject(index){
 if(index<0 || index>=visible.length) return;
 inspecting=index;
 const r=visible[index];
 const title=el('h2',r.title);
 title.id='object-title';
 $('detail-body').replaceChildren(picture(r),title,details(r),el('p',r.description),credit(r),link('Read the original museum record',r.source));
 $('position').textContent=(index+1)+' of '+visible.length;
 $('previous').disabled=index===0;
 $('next').disabled=index===visible.length-1;
 $('detail').scrollTop=0;
}
function inspect(index){
 showObject(index);
 $('detail').showModal();
 $('detail').scrollTop=0;
}
$('previous').addEventListener('click',()=>showObject(inspecting-1));
$('next').addEventListener('click',()=>showObject(inspecting+1));
$('detail').addEventListener('keydown',event=>{
 if(event.altKey||event.ctrlKey||event.metaKey||event.shiftKey) return;
 if(event.key==='ArrowLeft'||event.key==='ArrowRight'){
  event.preventDefault();
  showObject(inspecting+(event.key==='ArrowRight'?1:-1));
 }
});
$('close').addEventListener('click',()=>$('detail').close());

function updateSave(r,control){
 const active=saved.has(r.id);
 control.textContent=active?'Saved':'Save';
 control.setAttribute('aria-label',active?'Remove saved '+r.title:'Save '+r.title);
 control.setAttribute('aria-pressed',String(active));
}
function save(r,control){
 saved.has(r.id)?saved.delete(r.id):saved.add(r.id);
 $('saved-count').textContent=saved.size;
 if(savedOnly){
  const card=control.closest('.card');
  const index=Array.from($('gallery').children).indexOf(card);
  render();
  const buttons=$('gallery').querySelectorAll('.save-trigger');
  (buttons[Math.min(index,buttons.length-1)]||$('saved-toggle')).focus();
 }else updateSave(r,control);
 try{localStorage.setItem(key,JSON.stringify([...saved]));}
 catch{$('status').textContent='Browser storage is unavailable. Export your selection to keep it.';}
}
function updateCompared(control){
 const active=selected.some(x=>x.id===control.dataset.id);
 control.textContent=active?'Compared':'Compare';
 control.setAttribute('aria-pressed',String(active));
}
let lastChoice;
function comparison(){
 const target=$('comparison');
 const panel=$('compare');
 const count=selected.length;
 $('selection').hidden=count===0;
 $('pair-count').textContent=count===2?'2 of 2 selected':count+' of 2 selected';
 $('gallery').querySelectorAll('.comparison-trigger').forEach(updateCompared);
 target.replaceChildren();
 if(!count)panel.hidden=true;
 if(panel.hidden)return;
 for(const r of selected){
  const card=el('article');
  const remove=button('Remove',()=>{
   selected=selected.filter(x=>x!==r);
   comparison();
   (selected.length?$('compare-heading'):$('gallery')).focus();
  });
  remove.setAttribute('aria-label','Remove '+r.title+' from comparison');
  card.append(picture(r),el('h3',r.title),details(r),credit(r),remove,link('Museum record',r.source));
  target.append(card);
 }
 if(count===1)target.append(el('p','Choose Compare on a second object. Your first choice stays here while you search.','empty'));
}
function compare(r,control){
 lastChoice=control;
 selected=selected.some(x=>x.id===r.id)?selected.filter(x=>x.id!==r.id):[...selected.slice(-1),r];
 comparison();
}
$('review').addEventListener('click',()=>{
 $('compare').hidden=false;
 comparison();
 $('compare-heading').focus();
 $('compare-heading').scrollIntoView({block:'start'});
});
function backToGallery(){
 $('compare').hidden=true;
 $('comparison').replaceChildren();
 const destination=lastChoice?.isConnected?lastChoice:$('gallery');
 destination.focus({preventScroll:true});
 destination.scrollIntoView({block:'start'});
}
$('back-results').addEventListener('click',backToGallery);
$('clear-compare').addEventListener('click',()=>{
 selected=[];
 comparison();
 backToGallery();
});

function galleryCard(r,index){
 const card=el('article',undefined,'card');
 const copy=el('div',undefined,'card-copy');
 const actions=el('div',undefined,'actions');
 const c=button('Compare',()=>compare(r,c));
 c.className='comparison-trigger';
 c.dataset.id=r.id;
 updateCompared(c);
 const s=button('Save',()=>save(r,s));
 s.className='save-trigger';
 updateSave(r,s);
 actions.append(button('Inspect',()=>inspect(index)),c,s);
 copy.append(el('p',r.date,'date'),el('h3',r.title),el('p',r.makers.join(' · ')||'Maker not recorded','maker'),actions,credit(r));
 card.append(picture(r),copy);
 return card;
}
function appendPage(start){
 for(let i=start;i<Math.min(limit,visible.length);i++)$('gallery').append(galleryCard(visible[i],i));
 $('more').hidden=limit>=visible.length;
 $('status').textContent=visible.length.toLocaleString()+' matching objects · showing '+Math.min(limit,visible.length)+' · '+visible.filter(r=>r.start===null).length+' without a recorded start year';
}
function render(){
 if(!data)return;
 const from=$('from').value===''?null:Number($('from').value);
 const to=$('to').value===''?null:Number($('to').value);
 const reversed=from!==null&&to!==null&&from>to;
 const invalid=reversed||!$('from').validity.valid||!$('to').validity.valid;
 for(const id of ['from','to'])$(id).setAttribute('aria-invalid',String(reversed||!$(id).validity.valid));
 $('status').classList.toggle('error',invalid);
 $('saved-count').textContent=saved.size;
 $('saved-toggle').setAttribute('aria-pressed',String(savedOnly));
 $('gallery').replaceChildren();
 if(invalid){
  visible=[];
  $('status').textContent=reversed?'The first year must be no later than the last year.':'Enter whole years from −9999 to 9999.';
  $('export').disabled=true;
  $('more').hidden=true;
  return;
 }
 visible=filterRecords(data.records,{query:$('query').value,group,maker:$('maker').value,from,to,saved:savedOnly?saved:null,sort:$('sort').value});
 appendPage(0);
 if(!visible.length)$('gallery').append(el('p','No objects match. Try another term, clear the dates or leave your saved collection.','empty'));
 $('export').disabled=!visible.length;
}
function restart(){
 limit=48;
 $('compare').hidden=true;
 $('comparison').replaceChildren();
 render();
}
for(const id of ['query','maker','from','to','sort'])$(id).addEventListener('input',restart);
$('more').addEventListener('click',()=>{
 const start=limit;
 limit+=48;
 appendPage(start);
 $('gallery').children[start]?.querySelector('button')?.focus();
});
$('saved-toggle').addEventListener('click',()=>{savedOnly=!savedOnly;restart();});
function reset(query=''){
 for(const id of ['maker','from','to'])$(id).value='';
 $('query').value=query;
 group='';
 savedOnly=false;
 chips();
 restart();
 $('query').focus();
}
$('reset').addEventListener('click',()=>reset());
$('rotary').addEventListener('click',()=>{
 reset('rotary dial');
 $('query').scrollIntoView({block:'start'});
});
$('export').addEventListener('click',()=>{
 const url=URL.createObjectURL(new Blob([csv(visible)],{type:'text/csv;charset=utf-8'}));
 const a=el('a');
 a.href=url;
 a.download='signal-relics.csv';
 a.click();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
});
function chips(){
 if(!config)return;
 $('groups').replaceChildren();
 for(const c of [{id:'',label:'All objects'},...config.collections]){
  const count=c.id?data.records.filter(r=>r.groups.includes(c.id)).length:data.records.length;
  const b=button(c.label+' · '+count,()=>{
   group=c.id;
   for(const other of $('groups').children)other.setAttribute('aria-pressed',String(other===b));
   restart();
  });
  b.setAttribute('aria-pressed',String(group===c.id));
  $('groups').append(b);
 }
}
$('export').disabled=true;
try{
 const response=await Promise.all([fetch('./config.json'),fetch('./data/objects.json')]);
 if(response.some(r=>!r.ok))throw Error('Collection files unavailable');
 [config,data]=await Promise.all(response.map(r=>r.json()));
 if(!data.records?.length)throw Error('No validated objects');
 try{saved=loadSaved(localStorage.getItem(key),new Set(data.records.map(r=>r.id)));}catch{}
 for(const name of [...new Set(data.records.flatMap(r=>r.makers))].sort()){
  const o=el('option',name);
  o.value=name;
  $('maker').append(o);
 }
 $('total').textContent=data.count.toLocaleString();
 $('edition').textContent='Edition '+data.sourceEdition+' · Checked '+data.checkedAt.slice(0,10)+' UTC';
 $('rotary').hidden=!filterRecords(data.records,{query:'rotary dial'}).length;
 chips();
 comparison();
 render();
 mountGame(data,config,{el,link,picture,details,credit});
}catch(e){$('status').textContent='The collection could not load. Please reload or open the source repository.';}
