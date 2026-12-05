// T25 synthetic research controls; no market data or execution.
const assert = (ok, label) => { if (!ok) throw Error(label); results.push(label); };
const results=[];
const roots=['NQ','ES','YM','RTY'];
// Canonical internal format only; provider identity and expiry must be verified separately.
const valid=(root,id)=>roots.includes(root)&&typeof id==='string'&&new RegExp('^'+root+'[HMUZ][0-9]{2}$').test(id)&&id.trim()===id;
for(const root of roots) for(const month of 'HMUZ') assert(valid(root,root+month+'26'),root+month+'26 accepted');
for(const id of ['ESZ26','garbage','NQ1!','NQ=F','NQ','MNQZ26','NQF26','NQZ2026','NQZ6','NQZ26\n',' NQZ26','NQZ26-NQH27']) assert(!valid('NQ',id),'reject '+JSON.stringify(id));
const residual=(ref,now)=>now[0]-ref[0]*(1+now.slice(1).reduce((s,p,i)=>s+p/ref[i+1]-1,0)/3);
const near=(a,b)=>Math.abs(a-b)<1e-9;
assert(near(residual([100,100,100,100],[103,101,102,103]),1),'positive residual');
assert(near(residual([100,100,100,100],[98,101,102,103]),-4),'negative residual');
assert(near(residual([100,100,100,100],[102,102,102,102]),0),'common move zero');
assert(near(residual([100,100,100,100],[100,100,100,130]),-10),'single peer shock false discount possibility');
assert(near(residual([100,100,100,100],[100,100,100,100]),0),'unchanged zero');
assert(near(residual([100,200,300,400],[103,202,306,412]),1),'peer unit invariance');
console.log(JSON.stringify({passed:results.length,results}));
