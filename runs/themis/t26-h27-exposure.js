// T26-H27 retrospective scenario only; not creator P&L or prediction.
const nqQty=-9, esQty=14, nqMult=20, esMult=50, nqRef=27912, esRef=7579.25;
const pnl=(dn,de)=>nqQty*nqMult*dn+esQty*esMult*de;
const esBreakEven=dn=>-nqQty*nqMult*dn/(esQty*esMult);
const netNotional=nqQty*nqMult*nqRef+esQty*esMult*esRef;
const spreadRatio=-nqQty*nqMult*nqRef/(esQty*esMult*esRef);
const impliedNq=mark=>nqRef+mark/(nqQty*nqMult);
const eligible=x=>x.exactContracts===true&&x.synchronizedTicks===true&&x.positionOverlap===true&&x.verifiedQuantities===true&&x.coverage===true&&x.actualFills===true;
let n=0;
function check(a,b,label){if(typeof a==="number"&&typeof b==="number"?Math.abs(a-b)>1e-8:a!==b)throw Error(label+": "+a+" != "+b);n++}
check(pnl(85.5,0),-15390,"NQ spike alone");
check(pnl(0,-33.75),-23625,"ES one-minute change alone");
check(pnl(85.5,-33.75),-39015,"illustrative mismatched-time adverse scenario");
check(pnl(-112,-33.75),-3465,"illustrative later-price scenario");
check(pnl(-169,-33.75),6795,"illustrative deeper reversal scenario");
check(esBreakEven(85.5),21.985714285714286,"ES rise to offset NQ spike");
check(esBreakEven(-112),-28.8,"ES downside tolerance at NQ 27800");
check(esBreakEven(-169),-43.457142857142856,"ES downside tolerance at NQ 27743");
check(netNotional,281315,"conditional net notional");
check(pnl(0,0),0,"zero move");
check(eligible({}),false,"missing evidence rejected");
const verified={exactContracts:true,synchronizedTicks:true,positionOverlap:true,verifiedQuantities:true,coverage:true,actualFills:true};
check(eligible(verified),true,"synthetic complete attestation");
for(const k of Object.keys(verified))check(eligible({...verified,[k]:false}),false,"missing "+k);
check(impliedNq(-15400),27997.555555555555,"implied quote from loss");
check(impliedNq(20150),27800.055555555555,"implied quote from gain");
console.log(JSON.stringify({assertions:n,netNotional,spreadRatio,nqNotional:-nqQty*nqMult*nqRef,esNotional:esQty*esMult*esRef,esBreakEven:esBreakEven(85.5),scenario:[85.5,-112,-169].map(d=>({nqDelta:d,nqOnly:pnl(d,0),esOnly:pnl(0,-33.75),combined:pnl(d,-33.75)})),impliedNq:[-15400,20150,27980,26135].map(impliedNq),eligibleActual:false}));