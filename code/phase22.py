"""Phase XXII: independent historical observations and causal candidate primitives.
No proprietary rules, forecast accuracy, trade signals or execution. Retrospective fits.
"""
from dataclasses import dataclass
from fractions import Fraction as F
import json
from phase20 import geometry, tick

def frac(x): return F(str(x))
@dataclass(frozen=True)
class Anchor:
    contract:str
    kind:str
    price:F
    observed:int
    available:int
    source:str
    def __post_init__(self):
        object.__setattr__(self,'price',frac(self.price))
        if not self.contract or self.contract.endswith('!') or not self.kind or not self.source or self.available<self.observed or self.price<=0 or self.price*4%1:
            raise ValueError('invalid or non-contract-specific anchor')

def choose_anchor(anchors, issue, contract, kind, max_age):
    """Latest confirmed anchor of fixed kind, contract and age; abstain on conflict."""
    if max_age<0 or not contract or contract.endswith('!') or not kind: raise ValueError('invalid policy')
    eligible=[a for a in anchors if a.contract==contract and a.kind==kind and a.available<=issue and 0<=issue-a.observed<=max_age]
    if not eligible:return None
    latest=max(a.observed for a in eligible)
    top=[a for a in eligible if a.observed==latest]
    if len({a.price for a in top})!=1:return None
    return min(top,key=lambda a:(a.available,a.source))

def angular_linear(anchor,step,angle):return frac(anchor)+frac(step)*frac(angle)/45

def inverse_linear(first,second):return 2*frac(first)-frac(second)

def mirrored_level(center,other):return 2*frac(center)-frac(other)

def classic_pivot(high,low,close):
    h,l,c=map(frac,(high,low,close))
    if not l<=c<=h or l>=h:raise ValueError('invalid completed range')
    p=(h+l+c)/3
    return p,2*p-l,2*p-h

def peer_value(target_reference,peers):
    """Equal-weight simple return baseline; not Market Law. Caller attests synchronized inputs."""
    if set(peers)!={'ES','YM','RTY'} or frac(target_reference)<=0:raise ValueError('missing or invalid peer basket')
    returns=[]
    for ref,now in peers.values():
        ref,now=frac(ref),frac(now)
        if ref<=0 or now<=0:raise ValueError('invalid prices')
        returns.append(now/ref-1)
    return frac(target_reference)*(1+sum(returns)/3)

def adverse_points(side,entry,prices):
    p=frac(entry); values=[frac(v) for v in prices]
    if not values or side not in ('long','short'):raise ValueError('missing path or side')
    return max(F(0),max(values)-p if side=='short' else p-min(values))

def audit():
    angles=(45,90,135); obs=(29062,29196.75,29331.5); a=inverse_linear(*obs[:2]); step=frac(obs[1])-frac(obs[0]);cmp={}
    for scale in (1,2.5,10,100):
        predicted=[geometry(float(a),t,scale) for t in angles];errors=[x-y for x,y in zip(predicted,obs)]
        cmp[str(scale)]={'predicted':predicted,'errors':errors,'max_error':max(map(abs,errors)),'mae':sum(map(abs,errors))/3}
    p=F('30794.5');r=F('30882.75');prelow=F('30705.75');prior=classic_pivot('30905.5','30591.25','30781.25')
    return {'status':'retrospective_reconstruction_not_forecast','september':{'angles':angles,'observed':obs,'linear_zero':float(a),'linear_step':float(step),'linear_predicted':[float(angular_linear(a,step,t)) for t in angles],'scale_comparison':cmp,'anchor_external':'September 2 low, NQU26; roll/continuous settings not verified','scale_2_5_is_retrofit':True},'october':{'P':float(p),'R1':float(r),'inferred_mirror_low':float(mirrored_level(p,r)),'reported_MNQ_premarket_low':float(prelow),'mirrored_R1':float(mirrored_level(p,prelow)),'mirror_abs_error':float(abs(mirrored_level(p,prelow)-r)),'prior_day_classic_pivot_MNQ':[float(tick(v)) for v in prior],'CE':30558.5,'chart_event_date':'likely 2026-10-14; publication 2026-10-15; not independently authenticated'},'november':{'entry_marker':27912,'displayed_price_spike':27997.5,'displayed_later_price':27800,'adverse_points_observed':float(adverse_points('short',27912,[27997.5,27800])),'adverse_ticks_observed':342,'displayed_loss':-15400,'hypothetical_nine_NQ_at_20_per_point':15390,'angle_270':27930.25,'spike_above_angle':67.25,'RTH_high_secondary':28090,'RTH_low_secondary':27516,'forecast_issue_time':None},'true_discount':{'label':28528,'prior_message_target':28500,'difference':28,'observed_below_label':28428,'distinct_lower_line':28275.25,'lower_line_breached_visually':True,'creation_time_verified':False},'hex_144':'Unidentified; no labeled formula in sampled footage or retrieved photo covers.'}
if __name__=='__main__':print(json.dumps(audit(),indent=2))
