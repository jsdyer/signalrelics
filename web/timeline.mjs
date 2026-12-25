import {eligible,samplePairs,decode,address,outcome,clue,surprise} from './timeline-model.mjs';

const $=id=>document.getElementById(id);
const put=(id,text)=>{$(id).textContent=text;};
const sides=['left','right'];
function illustration(r) {
  if(r.id==='co8098279')return 'portable';
  if(r.groups.includes('telephones') && /mobile|cellular/i.test(r.title))return 'mobile';
  if(r.groups.includes('computing'))return /portable|laptop/i.test(r.title)?'portable':'desktop';
  return r.groups.find(g=>['telegraph','telephones','storage','modems','radio'].includes(g))||'desktop';
}
function focus(node){
  node.focus({preventScroll:true});
  node.scrollIntoView({block:'nearest'});
}

export function mountGame(data,config,{el,link,picture,details,credit}) {
  const records=eligible(data.records);
  if(records.length<2)return;
  const options=records.slice().sort((a,b)=>clue(a).localeCompare(clue(b)));
  const samples=samplePairs(records,config.timelinePairs);
  const byId=new Map(records.map(r=>[r.id,r]));
  const answers=new Map();
  let pair,shown;
  const key=()=>pair.map(r=>r.id).sort().join('/');
  const title=r=>config.timelineNames[r.id] || clue(r);
  const write=()=>history.replaceState(null,'',address(pair,shown));
  const buttons=sides.map(side=>$('relic-'+side));
  const sources=$('citations').querySelectorAll('a');
  const format=n=>n.toLocaleString('en-CA');
  put('choice-hint','Choose two different objects from '+format(records.length)+' records with a single catalogue year.');
  function evidence(open) {
    $('relic-evidence').hidden=!open;
    $('inspect-pair').setAttribute('aria-expanded',String(open));
    $('museum-files').replaceChildren();
    if(!open)return;
    for(const r of pair){
      const article=el('article');
      article.append(picture(r),credit(r),el('h3',r.title),details(r),el('p',r.description),
        link('Museum record · '+r.id+' ↗',r.source));
      $('museum-files').append(article);
    }
    $('prototype').hidden=!pair.some(r=>r.id==='co8098279');
    focus($('evidence-heading'));
  }
  function render(guess) {
    const {win,gap}=outcome(pair);
    if(guess && !answers.has(key()))answers.set(key(),guess===win);
    const total=answers.size;
    put('score',total?[...answers.values()].filter(Boolean).length+' / '+total+' correct':format(records.length)+' objects');
    put('clue',shown?'The museum dates, side by side':'Pick the object with the earlier museum date.');
    put('game-note','');
    $('copy-fallback').hidden=true;
    $('machine').classList.toggle('answered',shown);
    $('guess-row').hidden=shown;
    $('solution').hidden=!shown;
    $('replay-round').hidden=!shown;
    $('inspect-pair').hidden=!shown;
    $('object-chooser').hidden=true;
    $('customize').setAttribute('aria-expanded','false');
    evidence(false);
    const same=title(pair[0])===title(pair[1]);
    pair.forEach((r,i)=>{
      const button=buttons[i];
      const place=r.places[0]?.split(',')[0];
      const name=title(r)+(same?' · '+r.id:'');
      button.querySelector('use').setAttribute('href','./artifacts.svg#'+illustration(r));
      button.querySelector('.model').textContent=name;
      const year=String(r.start);
      const prompt=place && place.length<=20 ? place : 'Pick '+(i===0?'A':'B')+' →';
      button.querySelector('.choose').textContent=shown?year:prompt;
      button.setAttribute('aria-label',name+' · '+(shown?year:'Guess earlier'));
      button.setAttribute('aria-disabled',String(shown));
      button.classList.toggle('earlier',shown && (win==='tie' || sides[i]===win));
      button.title=shown?r.title:name;
      if(shown) {
        const source=link((i===0?'A':'B')+' · '+r.id+' ↗',r.source);
        sources[i].href=source.href;
        sources[i].textContent=source.textContent;
        sources[i].setAttribute('aria-label','Science Museum Group · '+r.title+' · '+r.id);
      }else sources[i].removeAttribute('href');
    });
    if(shown) {
      const earlier=pair[win==='left'?0:1];
      const distance=gap===0?'Same year':gap+' year'+(gap===1?'':'s')+' apart';
      const feedback=guess?(guess===win?'Correct! ':'Not quite. '):'';
      const result=gap===0?'Both records date to '+pair[0].start+'.':
        title(earlier)+' has the earlier date.';
      put('start-date',Math.min(...pair.map(r=>r.start)));
      put('end-date',Math.max(...pair.map(r=>r.start)));
      put('apart',distance);
      put('verdict',feedback+result);
      $('verdict').setAttribute('aria-label',feedback+result+' '+pair.map(r=>title(r)+' '+r.start).join(', ')+'. '+distance+'.');
    }
  }
  function reveal(guess) {
    if(shown)return;
    shown=true;
    render(guess);
    write();
    focus($('verdict'));
  }
  function play(next){
    pair=next;
    shown=false;
    render();
    write();
    focus($('round-title'));
  }
  buttons.forEach((b,i)=>b.onclick=()=>reveal(sides[i]));
  $('same').onclick=()=>reveal('tie');
  $('reveal-dates').onclick=()=>reveal();
  $('surprise').onclick=()=>play(surprise(records,pair));
  $('replay-round').onclick=()=>play(pair);
  $('new-round').onclick=()=>{
    const current=samples.findIndex(([a,b])=>a===pair[0] && b===pair[1]);
    play(current>=0 && current<samples.length-1 ? samples[current+1] : surprise(records,pair));
  };
  $('inspect-pair').onclick=()=>evidence($('relic-evidence').hidden);
  $('back-to-game').onclick=()=>{
    evidence(false);
    focus($('round-title'));
  };
  $('share-pair').onclick=async()=>{
    const url=new URL(address(pair,shown),location.href).href;
    try {
      await navigator.clipboard.writeText(url);
      put('game-note',shown?'Answer link copied without your score.':'Question link copied without your score.');
    } catch {
      $('copy-fallback').hidden=false;
      $('copy-fallback').value=url;
      $('copy-fallback').select();
    }
  };
  const fields=['a','b'];
  function validate() {
    const a=$('object-a').value,b=$('object-b').value;
    const error=!a || !b ? 'No match. Try a shorter search.' : a===b ? 'Choose two different objects.' : '';
    $('start-custom').disabled=Boolean(error);
    put('pair-error',error);
    return !error;
  }
  function search(side,id) {
    const select=$('object-'+side);
    const q=$('term-'+side).value.trim().toLowerCase().split(/\s+/);
    const matches=options.filter(r=>{
      const text=[r.id,r.title,...r.makers].join(' ').toLowerCase();
      return q.every(term=>text.includes(term));
    });
    select.replaceChildren(...matches.map(r=>new Option(title(r)+' · '+r.id,r.id)));
    if(matches.some(r=>r.id===id))select.value=id;
    validate();
  }
  $('customize').onclick=()=>{
    const opening=$('object-chooser').hidden;
    $('customize').setAttribute('aria-expanded',String(opening));
    $('object-chooser').hidden=!opening;
    if(!opening)return;
    fields.forEach((s,i)=>{
      $('term-'+s).value='';
      search(s,pair[i].id);
    });
    focus($('term-a'));
  };
  fields.forEach(side=>{
    $('term-'+side).oninput=()=>search(side,$('object-'+side).value);
    $('object-'+side).onchange=validate;
  });
  $('object-chooser').onsubmit=e=>{
    e.preventDefault();
    if(validate())play(fields.map(s=>byId.get($('object-'+s).value)));
  };
  function read() {
    const state=decode(records,samples,location.hash);
    ({pair,shown}=state);
    render();
    if(state.stale)put('game-note','This pair isn’t available in the current edition. Try the opening pair.');
  }
  read();
  $('relic-game').hidden=false;
  window.addEventListener('hashchange',()=>{
    if(!location.hash || /(?:#|&)first=/.test(location.hash))read();
  });
}
