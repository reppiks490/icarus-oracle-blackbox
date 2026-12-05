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
