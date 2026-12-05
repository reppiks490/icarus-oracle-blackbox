// Exact pinned C26 plus independent synthetic audit; run node on this file.
// C25 synthetic controls; no market data or execution.
// Integer quarter-point ticks, integer UTC milliseconds. Window [activation, expiry).
// Coverage must be independently attested; no inference from first/last trade.
function score(f, rows, covered) {
  if (!['top','bottom'].includes(f.side) || ![f.issue,f.start,f.end,f.target].every(Number.isSafeInteger) || f.issue>=f.start || f.start>=f.end) throw Error('invalid frozen forecast');
  if (!covered) return {status:'unscorable'};
  const a=rows.filter(x=>x.t>=f.start&&x.t<f.end);
  if (!a.length) return {status:'unscorable'};
  if(a.some(x=>!Number.isSafeInteger(x.p)||!Number.isSafeInteger(x.t))) throw Error('invalid tick');
  const extreme=f.side==='top'?Math.max(...a.map(x=>x.p)):Math.min(...a.map(x=>x.p));
  const hit=a.findIndex(x=>x.p===f.target);
  const adverse=hit<0?null:Math.max(0,...a.slice(hit).map(x=>f.side==='top'?x.p-f.target:f.target-x.p));
  return {status:'scored',error:Math.abs(extreme-f.target),exact:extreme===f.target,touch:hit>=0,adverse};
}
function freeze(fs) {
  const keys=new Set();
  for(const f of fs){const k=JSON.stringify([f.contract,f.session,f.side,f.start,f.end]);if(keys.has(k))throw Error('duplicate target');keys.add(k);}
  return Object.freeze(fs.map(f=>Object.freeze({...f})));
}
const f={contract:'NQZ26',session:'synthetic',side:'top',issue:0,start:10,end:20,target:400};
const rows=[{t:9,p:500},{t:10,p:400},{t:11,p:420},{t:19,p:390},{t:20,p:600}];
let n=0;function eq(a,b){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(JSON.stringify([a,b]));n++;}
function rejects(fn){let ok=false;try{fn()}catch(e){ok=true}eq(ok,true);}
eq(score(f,rows,true),{status:'scored',error:20,exact:false,touch:true,adverse:20});
eq(score(f,rows,false),{status:'unscorable'});
eq(score(f,[{t:20,p:400}],true),{status:'unscorable'});
eq(score(f,[{t:10,p:399}],true),{status:'scored',error:1,exact:false,touch:false,adverse:null});
eq(score(f,[{t:10,p:400},{t:20,p:500}],true),{status:'scored',error:0,exact:true,touch:true,adverse:0});
eq(score(f,[{t:10,p:399},{t:11,p:401}],true),{status:'scored',error:1,exact:false,touch:false,adverse:null});
eq(score({...f,side:'bottom'},[{t:10,p:400},{t:11,p:380}],true),{status:'scored',error:20,exact:false,touch:true,adverse:20});
rejects(()=>score({...f,issue:10},rows,true));
rejects(()=>score({...f,end:10},rows,true));
rejects(()=>freeze([f,{...f,target:401}]));
eq(freeze([f,{...f,side:'bottom'}]).length,2);
eq(Object.isFrozen(freeze([f])[0]),true);
console.log(n+' synthetic assertions passed');

// C26 isolated pre-score gate; synthetic fixture only. No orders.
// Explicit manifest is an attestation input, not proof of source completeness.
const canonicalContract=x=>typeof x==='string'&&/^(NQ|ES|YM|RTY)[HMUZ][0-9]{2}$/.test(x);
function validateForecast(g) {
  if(!g||!canonicalContract(g.contract)||typeof g.session!=='string'||!g.session.trim()||!['top','bottom'].includes(g.side)||![g.issue,g.start,g.end,g.target].every(Number.isSafeInteger)||g.issue>=g.start||g.start>=g.end||g.target<=0)throw Error('invalid forecast');
}
function freezeStrict(gs){
 const seen=new Set();
 for(const g of gs){validateForecast(g);const key=JSON.stringify([g.contract,g.session,g.side]);if(seen.has(key))throw Error('one target per contract/session/side');seen.add(key)}
 return freeze(gs);
}
function strictScore(g,rs,c){
 validateForecast(g);
 if(!Array.isArray(rs))throw Error('invalid rows');
 let prev=null;
 for(const r of rs){
   if(!r||r.contract!==g.contract||!Number.isSafeInteger(r.t)||!Number.isSafeInteger(r.p)||r.p<=0||!Number.isSafeInteger(r.seq)||r.seq<0)throw Error('invalid or mixed tick');
   if(prev&&(r.t<prev.t||(r.t===prev.t&&r.seq<=prev.seq)))throw Error('unordered or ambiguous tick');
   prev=r;
 }
 if(!c||c.contract!==g.contract||c.session!==g.session||c.attested!==true||typeof c.source!=='string'||!c.source.trim()||!Number.isSafeInteger(c.start)||!Number.isSafeInteger(c.end)||c.start>g.start||c.end<g.end||!Array.isArray(c.gaps)||c.gaps.length!==0)return {status:'unscorable'};
 return score(g,rs,true);
}
const mk=(t,p,seq,contract='NQZ26')=>({t,p,seq,contract});
const cov={contract:f.contract,session:f.session,attested:true,source:'synthetic-fixture-not-market',start:10,end:20,gaps:[]};
const ordered=[mk(11,420,1),mk(12,400,2)];
let before=n;
rejects(()=>strictScore(f,[...ordered].reverse(),cov));
rejects(()=>strictScore(f,[mk(11,399,1),mk(12,400,2,'ESZ26')],cov));
rejects(()=>strictScore(f,[mk(NaN,500,1),mk(12,400,2)],cov));
rejects(()=>freezeStrict([f,{...f,start:11,end:21,target:401}]));
rejects(()=>strictScore(f,[mk(11,399,2),mk(11,400,1)],cov));
rejects(()=>strictScore(f,[mk(11,399,1),mk(11,400,1)],cov));
rejects(()=>strictScore(f,[mk(11,400,undefined)],cov));
eq(strictScore(f,[mk(11,399,1),mk(11,400,2)],cov).exact,true);
eq(strictScore(f,ordered,cov),{status:'scored',error:20,exact:false,touch:true,adverse:0});
eq(strictScore(f,[mk(10,400,1),mk(20,500,2)],cov).exact,true);
eq(strictScore(f,[mk(10,399,1)],cov).touch,false);
eq(strictScore(f,[mk(10,400,1)],{...cov,end:19}),{status:'unscorable'});
eq(strictScore(f,[mk(10,400,1)],{...cov,gaps:[[12,13]]}),{status:'unscorable'});
eq(strictScore(f,[mk(10,400,1)],{...cov,contract:'ESZ26'}),{status:'unscorable'});
eq(strictScore(f,[mk(10,400,1)],{...cov,attested:false}),{status:'unscorable'});
eq(freezeStrict([f,{...f,side:'bottom'}]).length,2);
rejects(()=>strictScore({...f,contract:'NQ1!'},[],cov));
console.log((n-before)+' new pre-score guard assertions passed; '+n+' total including C25');

 // C30 synthetic registry. Exact canonical row serialization is a fixture binding,
 // not a cryptographic signature or proof of provider completeness.
 function registry(sessions,instruments,opportunities){
 const records=new Map(), used=new Set(), receipts=new Map();
 const canon=g=>{const s=sessions[g.session];if(!s||g.start<s.start||g.end>s.end)throw Error('session');return s.id};
 const key=g=>JSON.stringify([g.contract,canon(g),g.side]);
 const allowed=new Set(opportunities.map(key));
 if(allowed.size!==opportunities.length)throw Error('duplicate opportunity');
 return Object.freeze({
 register(id,g,inputs){
 validateForecast(g);const k=key(g), inst=instruments[g.contract];
 if(!inst||g.start<inst.listed||g.end>inst.expiry)throw Error('instrument lifetime');
 if(!allowed.has(k)||used.has(k)||records.has(id)||typeof id!=='string'||!id)throw Error('registration');
 if(!Array.isArray(inputs)||!inputs.length||inputs.some(x=>!Number.isSafeInteger(x.available)||x.available>g.issue||!Number.isSafeInteger(x.event)||x.event>x.available))throw Error('input availability');
 records.set(id,Object.freeze({...g,session:canon(g)}));used.add(k);
 },
 evaluate(id,rs,c){
 const g=records.get(id);if(!g||receipts.has(id))throw Error('unknown or already scored');
 if(!Array.isArray(rs))throw Error('rows');
 for(let i=1;i<rs.length;i++)if(rs[i].seq<=rs[i-1].seq)throw Error('single stream sequence');
 const serialized=JSON.stringify(rs.map(x=>[x.contract,x.t,x.seq,x.p]));
 const result=(!c||c.rowCount!==rs.length||c.rows!==serialized||c.stream!=='fixture-single-epoch')?{status:'unscorable'}:strictScore(g,rs,c);
 receipts.set(id,result);return {...result};
 },
 counts(){const v=[...receipts.values()];return {opportunities:allowed.size,registered:records.size,scored:v.filter(x=>x.status==='scored').length,exact:v.filter(x=>x.exact===true).length}}
 });
 }
 const ss={synthetic:{id:'synthetic',start:0,end:30},alias:{id:'synthetic',start:0,end:30}};
 const ii={NQZ26:{listed:0,expiry:30},NQH25:{listed:-100,expiry:9}};
 const inputs=[{event:-2,available:-1}];
 const full=[mk(11,400,1),mk(12,420,2),mk(13,399,3)];
 const manifest=rs=>({...cov,stream:'fixture-single-epoch',rowCount:rs.length,rows:JSON.stringify(rs.map(x=>[x.contract,x.t,x.seq,x.p]))});
 const fresh=()=>registry(ss,ii,[f,{...f,side:'bottom'},{...f,contract:'NQH25'}]);
 const old=n;
 let q=fresh();q.register('a',f,inputs);
 rejects(()=>q.register('b',{...f,session:'alias',target:420},inputs));
 rejects(()=>q.register('b',{...f,contract:'NQH25'},inputs));
 rejects(()=>q.register('b',{...f,side:'bottom'},[{event:-1,available:1}]));
 rejects(()=>q.register('b',{...f,side:'bottom'},[{event:-1}]));
 rejects(()=>q.evaluate('unknown',full,manifest(full)));
 rejects(()=>q.evaluate('a',[mk(11,400,100),mk(12,420,1)],manifest([mk(11,400,100),mk(12,420,1)])));
 eq(q.evaluate('a',full,manifest(full)),{status:'scored',error:20,exact:false,touch:true,adverse:20});
 rejects(()=>q.evaluate('a',full,manifest(full)));
 eq(q.counts(),{opportunities:3,registered:1,scored:1,exact:0});
 q=fresh();q.register('a',f,inputs);eq(q.evaluate('a',[full[0],full[2]],manifest(full)),{status:'unscorable'});
 eq(q.counts(),{opportunities:3,registered:1,scored:0,exact:0});
 q=fresh();let mutable={...f};q.register('a',mutable,inputs);mutable.target=420;
 eq(q.evaluate('a',full,manifest(full)).exact,false);
 q=fresh();q.register('a',f,inputs);eq(q.evaluate('a',full,{...manifest(full),stream:'unknown'}),{status:'unscorable'});
 console.log((n-old)+' C30 assertions passed; '+n+' total');
