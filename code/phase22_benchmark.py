"""Frozen aggregate benchmark: no real tick or forecast-issue evidence."""
from fractions import Fraction as F
from datetime import date,timedelta
from pathlib import Path
from phase20 import geometry
import csv,json
TARGETS=tuple(f'2026-09-{d:02}' for d in range(22,26))+tuple(f'2026-10-{d:02}' for d in range(6,10))
MODELS=('ON','PRIOR','ENVELOPE','PRIOR_GANN45')
def load(path=None):
    path=path or Path(__file__).resolve().parents[1]/'docs'/'PHASE22_SESSIONS.csv'
    with open(path,newline='') as f:
        rows={}
        for row in csv.DictReader(f):
            d=row['date']
            if date.fromisoformat(d).isoformat()!=d:raise ValueError('expected canonical session date YYYY-MM-DD')
            if d in rows:raise ValueError('duplicate date')
            values={k:F(row[k]) for k in ('overnight_high','overnight_low','rth_high','rth_low')}
            if any(v<=0 or v*4%1 for v in values.values()) or values['overnight_high']<values['overnight_low'] or values['rth_high']<values['rth_low']:raise ValueError('invalid session')
            rows[d]=values
        return rows
def predictions(prior,on):
    ph,pl=map(F,prior);oh,ol=map(F,on)
    return {'ON':(oh,ol),'PRIOR':(ph,pl),'ENVELOPE':(max(ph,oh),min(pl,ol)),'PRIOR_GANN45':(F(geometry(float(ph),45,1)),F(geometry(float(pl),-45,1)))}
def previous(d):
    v=date.fromisoformat(d)-timedelta(days=1)
    while v.weekday()>4:v-=timedelta(days=1)
    return v.isoformat()
def stats(err):return {'n':len(err),'mae':float(sum(err)/len(err)) if err else None,'exact':sum(e==0 for e in err),'within_1_point':sum(e<=1 for e in err),'within_4_points':sum(e<=4 for e in err)}
def evaluate(rows):
    errors={m:[[],[]] for m in MODELS};details=[];missing=[]
    for d in TARGETS:
        p=previous(d)
        if d not in rows or p not in rows:missing.append(d);continue
        a,b=rows[p],rows[d];pred=predictions((a['rth_high'],a['rth_low']),(b['overnight_high'],b['overnight_low']));actual=(b['rth_high'],b['rth_low'])
        for m,pair in pred.items():
            for i in range(2):errors[m][i].append(abs(pair[i]-actual[i]))
        details.append({'date':d,'previous':p,'actual':list(map(float,actual)),'predictions':{m:list(map(float,v)) for m,v in pred.items()}})
    return {'status':'retrospective_aggregate_falsification','scored_dates':[r['date'] for r in details],'missing_dates':missing,'summary':{m:{'high':stats(a),'low':stats(b),'combined':stats(a+b)} for m,(a,b) in errors.items()},'details':details}
if __name__=='__main__':print(json.dumps(evaluate(load()),indent=2))
