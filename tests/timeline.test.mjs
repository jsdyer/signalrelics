import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {eligible,samplePairs,decode,address,outcome,clue,surprise} from '../web/timeline-model.mjs';

const load = path => JSON.parse(readFileSync(new URL(path, import.meta.url)));
const data = load('../web/data/objects.json');
const config = load('../web/config.json');
const records = eligible(data.records);
const samples = samplePairs(records,config.timelinePairs);

test('only single catalogue years qualify, including future additions',()=>{
  const extra={id:'new',start:2027,end:2027,title:'Tomorrow’s radio, 2027'};
  const bad=[{start:null,end:null},{start:1923,end:1907},{start:1890,end:1899},
    {start:1923,end:1923,sourceYears:{from:1923,to:1907}}];
  const more=eligible([...bad,...records,extra]);
  assert.equal(more.length,records.length+1);
  const pair=[records[0],extra];
  assert.deepEqual(decode(more,samples,address(pair,false)).pair,pair);
  assert.deepEqual(samplePairs(more,[['new','missing'],['new','new'],[records[0].id,'new']]),[pair]);
});

test('catalogue clues mask dates while keeping non-date model numbers',()=>{
  assert.equal(clue({title:'Nokia 3310, c. 2000'}),'Nokia 3310');
  assert.equal(clue({title:'1984',terms:['terminal']}),'terminal');
  assert.equal(clue({title:'ACE simulator, 1950'}),'ACE simulator');
});

test('every eligible object is shareable with or without revealing the answer',()=>{
  if (data.sourceEdition==='2025-04-09') {
    assert.equal(records.length,706);
    assert.equal(samples.length,6);
    assert.deepEqual(samples[0].map(r=>[r.id,r.start]),[['co8098279',1982],['co459306',1984]]);
    assert.deepEqual(outcome(samples[0]),{win:'left',gap:2});
    assert.deepEqual(outcome(samples[0].slice().reverse()),{win:'right',gap:2});
    assert.deepEqual(outcome(samples[3]),{win:'tie',gap:0});
  }
  records.forEach((record,i)=>{
    const pair=[record,records[(i+1)%records.length]];
    for (const shown of [true,false]) {
      assert.deepEqual(decode(records,samples,address(pair,shown)),{pair,shown,stale:false});
    }
  });
});

test('old or malformed links leave the fallback round unanswered',()=>{
  const id=records[0].id;
  for (const hash of ['#first=missing&second='+id,'#first='+id+'&second='+id,'#second='+id]) {
    assert.deepEqual(decode(records,[],hash+'&view=answer'),{pair:records.slice(0,2),shown:false,stale:true});
  }
  assert.equal(decode(records,samples,'#explore').stale,false);
});

test('shuffle avoids immediate repeats and works with a tiny collection',()=>{
  const previous=records.slice(0,2);
  const pair=surprise(records,previous,()=>0);
  assert.equal(new Set([...previous,...pair]).size,4);
  assert.deepEqual(surprise(previous,previous,()=>0),previous);
});
