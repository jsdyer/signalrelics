const $=id=>document.getElementById(id);
const form=$('search-form'), query=$('query'), status=$('status'), checked=$('checked'), results=$('results');
const paging=$('paging'), prev=$('prev'), next=$('next'), submit=$('submit');
const reviewed = new Set((results.dataset.reviewed || '').split(' ').filter(Boolean));
const profileURL = number => '../canadian-makers/objects/'+number+'/';
let term='', page=1, busy=false, pageCount=1;
const formatter=new Intl.NumberFormat('en-CA');
function element(tag,text,className){
  const node=document.createElement(tag); if(text!==undefined) node.textContent=text;
  if(className) node.className=className; return node;
}
function dated(record){
  const a=record.from,b=record.to;
  if(a===null&&b===null) return record.qualifier||'Not stated';
  const label=a!==null&&b!==null&&a!==b?`${a} – ${b}`:String(a??b);
  return record.qualifier?`${record.qualifier} ${label}`:label;
}
function card(record){
  const node=element('article',undefined,'ingenium-card'), title=element('h3'), link=element('a',record.title);
  link.href=record.url;
  title.append(link);node.append(title,element('p',dated(record)));
  const details=element('dl');
  for(const [label,value] of [['Maker',record.maker],['Model',record.model],['Maker location',record.location]]){
    details.append(element('dt',label),element('dd',value||'Not stated'));
  }
  node.append(details,element('p','Ingenium · artifact '+record.accession+(record.accession!==record.number?' · record '+record.number:''),'credit'));
  if(reviewed.has(record.number)){
    const local=element('a','Explore related objects');
    local.href=profileURL(record.number);
    node.append(local);
  }
  return node;
}
function normalize(value){
  return value.normalize('NFC').replace(/[-’']/g,' ').replace(/\s+/g,' ').trim();
}
function updateButtons(){
  submit.disabled=busy;
  for(const b of document.querySelectorAll('[data-query]')) b.disabled=busy;
  prev.disabled=busy||page<=1;next.disabled=busy||page>=pageCount;
}
async function search(value,requestedPage=1){
  if(busy)return;
  const cleaned=normalize(value);
  if(reviewed.has(cleaned)){
    location.assign(profileURL(cleaned));
    return;
  }
  if(/^\d{4}\.\d+\.\d+$/.test(cleaned)){
    status.textContent='This record ID is outside the reviewed selection. Search by maker or model, or check the full catalogue at Ingenium.';
    results.replaceChildren();paging.hidden=true;checked.hidden=true;
    return;
  }
  if(cleaned.length<2||cleaned.length>100||!/^[\p{L}\p{N}]+(?: [\p{L}\p{N}]+)*$/u.test(cleaned)){
    status.textContent='Enter 2–100 letters, numbers and spaces. Hyphens and apostrophes are treated as spaces.'; return;
  }
  busy=true;updateButtons();status.textContent='Searching the Ingenium catalogue…';results.replaceChildren();paging.hidden=true;checked.hidden=true;
  try{
    const response=await fetch('https://coolcode-visitor-api.jeffdyer.workers.dev/api/signalrelics/ingenium',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:cleaned,page:requestedPage}),cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(18000)});
    const payload=await response.json();
    if(!response.ok){
      if(response.status===503&&payload?.error?.code==='not_configured') status.textContent='Live Ingenium search is not connected yet. Browse the reviewed collection or visit Ingenium directly.';
      else if(response.status===429) status.textContent='Please wait before searching again. You can also search at Ingenium directly.';
      else status.textContent='Live search is temporarily unavailable. Try again later or use the museum catalogue.';
      return;
    }
    const data=payload.data;
    if(!data||!Array.isArray(data.records)||!Number.isSafeInteger(data.total)||data.total<0||data.limit!==20||data.offset!==(requestedPage-1)*20||
      !data.records.every(r=>r&&typeof r.number==='string'&&/^\d{4}\.\d{1,12}\.\d{1,12}(?:\.\d{1,12})*$/.test(r.number)&&r.number.length<=80&&typeof r.accession==='string'&&r.url==='https://collections.ingenium.ca/en/id/'+encodeURIComponent(r.number)+'/'&&typeof r.title==='string')) throw new Error('Bad response');
    term=cleaned;page=requestedPage;pageCount=Math.min(10,Math.max(1,Math.ceil(data.total/20)));
    status.textContent=data.total&&data.records.length?`${formatter.format(data.total)} catalogue matches for “${term}”. Showing ${formatter.format(data.offset+1)}–${formatter.format(data.offset+data.records.length)}.`:`No objects on this page for “${term}”. Try a broader term.`;
    results.append(...data.records.map(card));
    if(Number.isFinite(Date.parse(payload.fetched_at))){checked.textContent='Retrieved '+new Date(payload.fetched_at).toLocaleString('en-CA');checked.hidden=false;}
    $('page-label').textContent=`Page ${page} of ${pageCount}`+(data.total>200?' · first 200 matches only':'');
    paging.hidden=pageCount<=1;
  }catch{status.textContent='Live search is temporarily unavailable. Try again later or use the museum catalogue.';}
  finally{busy=false;updateButtons();}
}
form.addEventListener('submit',event=>{event.preventDefault();search(query.value);});
for(const b of document.querySelectorAll('[data-query]')) b.addEventListener('click',()=>{query.value=b.dataset.query;search(query.value);});
prev.addEventListener('click',()=>{if(page>1)search(term,page-1);});
next.addEventListener('click',()=>{if(page<pageCount)search(term,page+1);});
