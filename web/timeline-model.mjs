// The game compares museum dates only. The full explorer keeps its date ranges.
export function eligible(records) {
  return records.filter(r => Number.isInteger(r.start) && r.start === r.end && !r.sourceYears);
}

export function samplePairs(records, pairs) {
  const byId = new Map(records.map(r => [r.id, r]));
  return pairs.map(ids => ids.map(id => byId.get(id)))
    .filter(([a,b]) => a && b && a.id !== b.id);
}

export function decode(records, samples, hash) {
  const params = new URLSearchParams(hash.replace(/^#/,''));
  const [a,b] = ['first','second'].map(key => records.find(r => r.id === params.get(key)));
  const valid = a && b && a.id !== b.id;
  return {
    pair: valid ? [a,b] : samples[0] || records.slice(0,2),
    shown: Boolean(valid && params.get('view') === 'answer'),
    stale: !valid && (params.has('first') || params.has('second'))
  };
}

export function address([a,b],shown) {
  return '#' + new URLSearchParams({first:a.id,second:b.id,view:shown ? 'answer' : 'play'});
}

export function outcome([a,b]) {
  return {win:a.start===b.start ? 'tie' : a.start<b.start ? 'left' : 'right',
    gap:Math.abs(a.start-b.start)};
}

// Hide catalogue years in the clue, retaining model numbers such as 3310.
export function clue(record) {
  const text = record.title.replace(/\b(?:(?:c\.?\s*|circa |of |in ))?(?:17|18|19|20)\d{2}(?:[-–]\d{1,4})?\b/g,'')
    .replace(/\(\s*\)/g,'').replace(/^[, –-]+|[ ,.–-]+$/g,'').replace(/\s+/g,' ');
  return text || record.terms?.[0] || record.id;
}

export function surprise(records,previous,random=Math.random) {
  const pick = options => options[Math.floor(random()*options.length)];
  const available = records.filter(r => !previous.includes(r));
  const a = pick(available.length>=2 ? available : records);
  const rest = records.filter(r => a!==r);
  const different = rest.filter(r => !previous.includes(r) && clue(r)!==clue(a));
  return [a,pick(different.length ? different : rest)];
}
