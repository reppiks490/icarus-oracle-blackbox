// Frozen synthetic anchor discrimination; integer ticks, no market data.
const assert=require('node:assert/strict');
const step=40, offsets=[0,1,2], phases=Array.from({length:step},(_,i)=>i);
function predict(x){
 if(!Number.isSafeInteger(x.issue)||!x.complete||!x.contract||!/^(NQ|ES)[HMUZ][0-9]{2}$/.test(x.contract))throw Error('identity/coverage');
 for(const k of ['close','low','high']){const q=x[k];if(!q||!Number.isSafeInteger(q.p)||!Number.isSafeInteger(q.obs)||!Number.isSafeInteger(q.avail)||q.obs>q.avail||q.avail>x.issue||q.contract!==x.contract)throw Error('as-of');}
 if(x.low.p>x.high.p)throw Error('range');
 const grid=(a,p=0)=>offsets.map(k=>a+k*step+p);
 const A=grid(x.close.p),B=grid(x.low.p);
 return {A,B,naive:[x.close.p],pivot:[Math.round((x.high.p+x.low.p+x.close.p)/3)],equivalent:A.every((v,i)=>v===B[i]),sameLattice:(x.close.p-x.low.p)%step===0,rotations:phases.map(p=>grid(x.close.p,p))};
}
function score(pred,targets){if(!targets.length||targets.some(t=>!Number.isSafeInteger(t)))throw Error('targets');return targets.reduce((s,t)=>s+Math.min(...pred.map(p=>Math.abs(p-t))),0)/targets.length;}
const q=p=>({p,obs:10,avail:11,contract:'NQZ26'});
const x={issue:12,complete:true,contract:'NQZ26',close:q(1000),low:q(987),high:q(1040)};
const p=predict(x);const yA=[1000,1040,1080],yB=[987,1027,1067];
assert.equal(score(p.A,yA),0);assert.equal(score(p.B,yA),13);
assert.equal(score(p.B,yB),0);assert.equal(score(p.A,yB),13);
assert.equal(score(p.naive,yA),40);assert.equal(score(p.pivot,yA),31);
assert.equal(p.rotations.length,40);assert.ok(p.rotations.every(g=>g.length===3&&g[1]-g[0]===40&&g[2]-g[1]===40));
assert.equal(p.rotations.filter(g=>score(g,yA)===0).length,1);
assert.equal(predict({...x,low:q(1000)}).equivalent,true);
assert.equal(predict({...x,low:q(960)}).sameLattice,true);
assert.throws(()=>predict({...x,close:{...q(1000),avail:13}}),/as-of/);
assert.throws(()=>predict({...x,low:{...q(987),contract:'ESZ26'}}),/as-of/);
assert.throws(()=>predict({...x,complete:false}),/coverage/);
assert.throws(()=>score(p.A,[]),/targets/);
console.log(JSON.stringify({assertions:15,A:p.A,B:p.B,scoreA:[score(p.A,yA),score(p.B,yA)],scoreB:[score(p.A,yB),score(p.B,yB)],rotationExact:1/40,marketValidated:false}));
