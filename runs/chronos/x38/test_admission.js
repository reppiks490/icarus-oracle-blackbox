// X38 standalone synthetic tests. No market outcomes.
function runTests(api){
const {slots,admit,signal,account}=api;let n=0,failed=[];
function t(name,f){try{if(!f())throw Error("assertion failed");n++}catch(e){failed.push(name+": "+e.message)}}
const s=Date.parse("2026-12-07T14:45:00Z"),q=1350000,c=s+30000;
const roots=["NQ","ES","YM","RTY"];
const manifest=()=>roots.map((r,i)=>({root:r,contract:r+"Z26",instrumentId:"fixture-"+i,mappingProof:"fixture-map",source:"fixture-feed",licenseProof:"fixture-license",sha256:"a".repeat(64),noAdditionalCost:true,eventClock:"exchange_utc",sequenceVerified:true,coverageProof:"fixture-coverage",start:s-q,end:c,lastAvailable:c-1,exactContract:true}));
const bounds=()=>Object.fromEntries(roots.map(r=>[r,{priorHigh:100,priorLow:90,firstHigh:99,firstLow:91}]));
t("15 fixed slots and exact final expiry",()=>slots().length===15&&slots()[0]===s&&slots()[14]+q===Date.parse("2026-12-07T20:22:30Z"));
t("complete synthetic manifest structurally admitted",()=>admit(s,manifest()).ok===true);
t("missing YM rejects",()=>!admit(s,manifest().filter(x=>x.root!=="YM")).ok);
t("duplicate root rejects",()=>!admit(s,[...manifest(),manifest()[0]]).ok);
t("wrong month rejects",()=>{let m=manifest();m[1].contract="ESH27";return !admit(s,m).ok});
t("continuous alias rejects",()=>{let m=manifest();m[0].contract="NQ1!";return !admit(s,m).ok});
t("missing license rejects",()=>{let m=manifest();m[1].licenseProof="";return !admit(s,m).ok});
t("unverified free access rejects",()=>{let m=manifest();m[1].noAdditionalCost=false;return !admit(s,m).ok});
t("receipt clock rejects",()=>{let m=manifest();m[1].eventClock="receive_utc";return !admit(s,m).ok});
t("sequence unverified rejects",()=>{let m=manifest();m[1].sequenceVerified=false;return !admit(s,m).ok});
t("missing coverage proof rejects",()=>{let m=manifest();m[1].coverageProof="";return !admit(s,m).ok});
t("one ms prior coverage gap rejects",()=>{let m=manifest();m[2].start++;return !admit(s,m).ok});
t("one ms decision coverage gap rejects",()=>{let m=manifest();m[3].end--;return !admit(s,m).ok});
t("cutoff equality rejected",()=>{let m=manifest();m[1].lastAvailable=c;return !admit(s,m).ok});
t("alias instrument identity rejects",()=>{let m=manifest();m[1].instrumentId=m[0].instrumentId;return !admit(s,m).ok});
t("offset 09:30 slot rejected",()=>!admit(s-900000,manifest()).ok);
t("YM alone low sweep",()=>{let b=bounds();b.YM.firstLow=89;return signal(b).side===1});
t("RTY alone high sweep",()=>{let b=bounds();b.RTY.firstHigh=101;return signal(b).side===-1});
t("opposite peer sweeps conflict",()=>{let b=bounds();b.YM.firstLow=89;b.RTY.firstHigh=101;return signal(b).reason==="conflict"});
t("NQ same low sweep suppresses bullish",()=>{let b=bounds();b.YM.firstLow=89;b.NQ.firstLow=89;return signal(b).reason==="neither"});
t("equal level is not sweep",()=>{let b=bounds();b.YM.firstLow=90;return signal(b).side===0});
t("missing peer is invalid not abstention",()=>{let b=bounds();delete b.RTY;return signal(b).reason==="invalid"});
t("ES-only baseline unchanged on quartet input",()=>{let b=bounds();b.YM.firstLow=89;return signal(b,["ES"]).side===0});
t("malformed numeric bounds reject",()=>{let b=bounds();b.RTY.firstHigh=NaN;return signal(b).reason==="invalid"});
t("no outcome not scored",()=>{let a=account([{slot:s,state:"triggered",outcomeAvailable:false}]);return a.missingOutcome===1&&a.scored===0&&a.missingInput===14});
t("all slots explicitly counted",()=>{let a=account([{slot:s,state:"neither"},{slot:s+q,state:"conflict"},{slot:s+2*q,state:"triggered",outcomeAvailable:true}]);return a.missingInput===12&&a.neither===1&&a.conflict===1&&a.scored===1&&a.total===15});
t("duplicate slot rejected",()=>{try{account([{slot:s,state:"neither"},{slot:s,state:"neither"}]);return false}catch{return true}});
return {passed:n,failed,total:n+failed.length};
}
if(typeof module!=="undefined")module.exports=runTests;

if(require.main===module){const r=runTests(require('./admission.js')); console.log(JSON.stringify(r)); if(r.failed.length)process.exitCode=1;}
