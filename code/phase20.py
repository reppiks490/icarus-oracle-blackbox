"""Phase XX: externally reported market anchors and frozen-rule falsification.
Research only. All formulas chosen after inspecting calibration chart; no trade execution.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import csv,json,math,statistics
ROOT=Path(__file__).resolve().parents[1]
@dataclass(frozen=True)
class Session:
    date:str
    on_high:F
    on_low:F
    high:F
    low:F
    source:str

def tick(p):return F(round(F(p)*4),4)
def shifted_grid(low,high,k):
    low,high=F(low),F(high)
    if high<=low:raise ValueError('invalid overnight range')
    return low+(F(k)+F(1,2))*(high-low)/6

def geometry(anchor,angle,scale):
    return round(scale*(math.sqrt(anchor/scale)+angle/180)**2*4)/4

def predict(low,high,model):
    low,high=F(low),F(high)
    if high<=low:raise ValueError('invalid overnight range')
    r=high-low
    if model=='overnight': h,l=high,low
    elif model=='offset':h,l=high+r/36,low+r/60
    elif model=='expand_sixth':h,l=high+r/6,low-r/6
    elif model=='gann45':h,l=geometry(float(high),45,1),geometry(float(low),-45,1)
    else:raise ValueError('unknown model')
    return tick(h),tick(l)

def score(row,model):
    h,l=predict(row.on_low,row.on_high,model)
    return dict(date=row.date,high_prediction=float(h),low_prediction=float(l),high_actual=float(row.high),low_actual=float(row.low),high_abs_error=float(abs(h-row.high)),low_abs_error=float(abs(l-row.low)))

def sessions():
    with (ROOT/'docs/PHASE20_SESSIONS.csv').open() as f:
        return [Session(r['date'],F(r['overnight_high']),F(r['overnight_low']),F(r['rth_high']),F(r['rth_low']),r['source']) for r in csv.DictReader(f)]

def audit():
    rows=sessions(); fit=next(r for r in rows if r.date=='2026-12-02'); hold=[r for r in rows if r.date!=fit.date]
    result={'status':'retrospective_hypothesis_test_not_prospective', 'calibration_date':fit.date,'holdout_count':len(hold),'holdout':{},'calibration':{},'cyan':{},'anchors':{}}
    for model in ('overnight','offset','expand_sixth','gann45'):
        scores=[score(r,model) for r in hold]; errors=[s[k] for s in scores for k in ('high_abs_error','low_abs_error')]
        result['holdout'][model]={'rows':scores,'mean_abs_error':statistics.mean(errors),'median_abs_error':statistics.median(errors),'exact_matches':sum(e==0 for e in errors),'within_1pt':sum(e<=1 for e in errors),'extremes':len(errors)}
        result['calibration'][model]=score(fit,model)
    j=json.loads((ROOT/'docs/PHASE17_RESULTS.json').read_text()); ns=[9,7,5,4,3,2,1,0]
    for view in ('desktop','mobile'):
        y=j[view]['estimated_prices']; result['cyan'][view]={}
        models={'overnight':[float(shifted_grid(fit.on_low,fit.on_high,n-5)) for n in ns], 'round_5_8':[27000+n*82.625*5/8 for n in ns], 'desktop_fitted_5_8':[j['desktop']['curvature_models'][0]['anchor']+n*82.625*5/8 for n in ns]}
        for name,p in models.items():
            e=[v-u for v,u in zip(y,p)];result['cyan'][view][name]={'predicted':p,'errors':e,'mae':statistics.mean(map(abs,e)),'max_abs_error':max(map(abs,e))}
    for name,anchor,scale,angles,obs in [('november',26366.5,10,list(range(135,361,45)),[27142,27404,27666,27930.25,28194.5,28461.5]),('december',27613.25,1,list(range(-360,1,45)),[26952.25,27034.75,27116.75,27199.25,27281.75,27364.25,27447.5,27530,27613.25]),('nov1',28500,100,[45],[29350.25])]:
        pred=[geometry(anchor,a,scale) for a in angles];errs=[abs(a-b) for a,b in zip(obs,pred)];result['anchors'][name]={'anchor':anchor,'scale':scale,'angles':angles,'observed':obs,'predicted':pred,'mae':statistics.mean(errs),'exact':sum(e==0 for e in errs),'max_error':max(errs)}
    result['observed_extreme_context']={'overnight_range':float(fit.on_high-fit.on_low),'high_overshoot':float(fit.high-fit.on_high),'low_retention':float(fit.low-fit.on_low),'red_zone_candidate':[float(fit.on_low),float(fit.on_low+(fit.on_high-fit.on_low)/36)],'true_discount_reported_close':28528.0,'alternative_close_types':['daily','weekly','monthly'],'source_disagreement':'Alternative reports for Dec 2 H/L differ by .75 points; primary archive and two recaps agree on 27553/27239.'}
    return result
if __name__=='__main__':print(json.dumps(audit(),indent=2))
