from fractions import Fraction as F
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib,zipfile,sys,json
import pandas as pd

def bounds(n0,e0,n,e,r):
    n0,e0,n,e,r=map(F,(n0,e0,n,e,r))
    if r<0 or min(n0,e0,n,e)<=r:raise ValueError('invalid radius or price')
    return ((n-r)/(n0+r)-(e+r)/(e0-r),
            (n+r)/(n0-r)-(e-r)/(e0+r))

def classify(interval):
    lo,hi=interval
    if lo>hi:raise ValueError('reversed interval')
    return 1 if lo>0 else -1 if hi<0 else 0

def possible_signs(interval):
    l,h=interval
    if l>h:raise ValueError('reversed interval')
    return ({-1} if l<0 else set())|({0} if l<=0<=h else set())|({1} if h>0 else set())

def aggregate(intervals,M):
    M=F(M)
    if M<0:raise ValueError('negative cap')
    lo=hi=F(0)
    for b in intervals:
        a,z=(-M,M) if b is None else b
        lo+=a;hi+=z
    return lo,hi

def order_metrics(ds):
    ds=list(map(F,ds))
    if not ds:raise ValueError('empty')
    total=sum(ds); gross=sum(map(abs,ds)); signs=[1 if x>0 else -1 for x in ds if x]
    changes=sum(a!=b for a,b in zip(signs,signs[1:]))
    return ds[-1],total,1-abs(total)/gross if gross else F(0),changes

def aliases():
    groups={}
    for x in product((-1,0,1),repeat=6):
        m=order_metrics(x)
        groups.setdefault(m[:3],set()).add(m[3])
    return {'paths':3**6,'summary_classes':len(groups),'order_ambiguous_classes':sum(len(v)>1 for v in groups.values()),'largest_switch_span':max(max(v)-min(v) for v in groups.values())}

def run(path,parent):
    b=Path(parent)
    assert hashlib.sha256(b.read_bytes()).hexdigest().upper()=='D422CA6475E3973DB478F6D469CDF0F582A63B6CC302F4EE82AACBAF11104364'
    sys.path.insert(0,str(b.parent))
    from b01 import load,paired,summarize,displacement
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()=='0393ec579d453d016b5a838392349a0e6f21f3ddd211f3e7c24bb5c8cb63fc72'
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        n,e=load(z,'NQ'),load(z,'ES')
    print('source records',len(n),len(e))
    caps=[F(1,400),F(1,200),F(1,100)]
    c=Counter()
    for i in range(16):
        t=pd.Timestamp('2026-11-09T14:30:00Z')+pd.Timedelta(seconds=1350*i)
        a=paired(n,e,t)
        if a is None:
            c['anchor_missing']+=1
            for M in caps:c[f'{M}_unavailable_anchor']+=1
            continue
        points=[paired(n,e,t+pd.Timedelta(seconds=k)) for k in range(30,1351,30)]
        c['observed_points']+=sum(x is not None for x in points)
        c['missing_points']+=sum(x is None for x in points)
        ints=[None if x is None else bounds(*a,*x,F(1,4)) for x in points]
        ds=[None if x is None else displacement(*a,*x) for x in points]
        complete=all(x is not None for x in ds)
        c['complete' if complete else 'partial']+=1
        if complete:
            term,mean,_=summarize(ds)
            cert=classify(aggregate(ints,0))
            assert cert in (0,mean)
            c['complete_certified']+=cert!=0
            c['complete_ambiguous']+=cert==0
            c['complete_nominal_opposite']+=term*mean==-1
            terminal=classify(ints[-1])
            assert terminal in (0,term)
            c['complete_robust_opposite']+=terminal*cert==-1
        prior=None
        for M in caps:
            key=str(M)
            iv=aggregate(ints,M)
            if prior is not None:assert iv[0]<=prior[0]<=prior[1]<=iv[1]
            prior=iv
            # Cap is conditional only on unobserved samples; check observed compatibility separately.
            c[f'{key}_observed_cap_violation_windows']+=any(x is not None and abs(x)>M for x in ds)
            s=classify(iv)
            c[f'{key}_certified']+=s!=0
            c[f'{key}_ambiguous']+=s==0
            c[f'{key}_partial_certified']+=(not complete and s!=0)
            if complete:assert s in (0,summarize(ds)[1])
    assert c['complete']+c['partial']+c['anchor_missing']==16
    for M in caps:assert sum(c[f'{M}_{k}'] for k in ('certified','ambiguous','unavailable_anchor'))==16
    print('counts',json.dumps(dict(c),sort_keys=True))
    print('synthetic aliases',json.dumps(aliases(),sort_keys=True))
    print('no market outcomes, no imputation, conditional bounds only')
if __name__=='__main__':run(*sys.argv[1:])
