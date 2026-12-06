// X38 protocol-only structural gate. Does not authenticate attestations or score markets.
const ROOTS=["NQ","ES","YM","RTY"], Q=1350000, FIRST=Date.parse("2026-12-07T14:45:00Z");
function slots(){return Array.from({length:15},(_,i)=>FIRST+i*Q)}
function admit(slot,m){
 const reasons=[];
 if(!slots().includes(slot))reasons.push("not_frozen_slot");
 if(!Array.isArray(m)||m.length!==4||new Set(m.map(x=>x?.root)).size!==4||!ROOTS.every(r=>m.some(x=>x?.root===r)))return {ok:false,reasons:[...reasons,"incomplete_or_duplicate_quartet"]};
 const ids=new Set();
 for(const x of m){
  const r=x.root, required=["instrumentId","mappingProof","source","licenseProof","coverageProof"];
  if(x.contract!==r+"Z26"||x.exactContract!==true)reasons.push(r+":contract");
  if(required.some(k=>typeof x[k]!=="string"||!x[k].trim())||!(/^[0-9a-f]{64}$/i.test(x.sha256??"")))reasons.push(r+":provenance");
  if(ids.has(x.instrumentId))reasons.push(r+":duplicate_instrument");ids.add(x.instrumentId);
  if(x.noAdditionalCost!==true)reasons.push(r+":cost");
  if(x.eventClock!=="exchange_utc"||x.sequenceVerified!==true)reasons.push(r+":clock_sequence");
  if(![x.start,x.end,x.lastAvailable].every(Number.isSafeInteger)||x.start>slot-Q||x.end<slot+30000||x.start>=x.end||x.lastAvailable<x.start||x.lastAvailable>=slot+30000)reasons.push(r+":coverage_availability");
 }
 return {ok:reasons.length===0,reasons};
}
function signal(b,peers=["ES","YM","RTY"]){
 if(!b||!Array.isArray(peers)||!peers.length||new Set(peers).size!==peers.length||peers.some(p=>!ROOTS.slice(1).includes(p)))return {side:null,reason:"invalid"};
 for(const r of ROOTS){const x=b[r];if(!x||![x.priorHigh,x.priorLow,x.firstHigh,x.firstLow].every(Number.isSafeInteger)||x.priorHigh<x.priorLow||x.firstHigh<x.firstLow)return {side:null,reason:"invalid"}}
 const n=b.NQ,bull=n.firstLow>=n.priorLow&&peers.some(r=>b[r].firstLow<b[r].priorLow),bear=n.firstHigh<=n.priorHigh&&peers.some(r=>b[r].firstHigh>b[r].priorHigh);
 return {side:Number(bull)-Number(bear),reason:bull&&bear?"conflict":bull?"bull":bear?"bear":"neither"};
}
function account(rows){
 const m=new Map();
 for(const r of rows){if(!slots().includes(r.slot)||m.has(r.slot)||!["invalid","neither","conflict","triggered"].includes(r.state))throw Error("invalid or duplicate slot");m.set(r.slot,r)}
 const a={total:15,missingInput:0,neither:0,conflict:0,triggered:0,missingOutcome:0,scored:0};
 for(const s of slots()){const r=m.get(s);if(!r||r.state==="invalid")a.missingInput++;else if(r.state==="triggered"){a.triggered++;if(r.outcomeAvailable===true)a.scored++;else a.missingOutcome++}else a[r.state]++}
 if(a.missingInput+a.neither+a.conflict+a.triggered!==15||a.scored+a.missingOutcome!==a.triggered)throw Error("denominator mismatch");
 return a;
}
if(typeof module!=="undefined")module.exports={slots,admit,signal,account};
