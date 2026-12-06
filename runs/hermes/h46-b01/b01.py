from fractions import Fraction as F
from collections import Counter
import hashlib,zipfile,sys,json
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

def sign(x):return int(x>0)-int(x<0)

def displacement(n0,e0,n,e):
    n0,e0,n,e=map(F,(n0,e0,n,e))
    if min(n0,e0,n,e)<=0:raise ValueError('nonpositive')
    return n/n0-e/e0

def summarize(ds):
    if not ds:raise ValueError('empty')
    ds=list(map(F,ds)); total=sum(ds); gross=sum(map(abs,ds))
    return sign(ds[-1]),sign(total),1-abs(total)/gross if gross else F(0)

def snapshot(s,t):
    i=s.index.searchsorted(t,side='left')-1
    if i<0 or t.value-s.index[i].value>2_000_000_000:return None
    return F(str(s.iloc[i])),s.index[i]

def paired(n,e,t,max_skew_ns=2_000_000_000):
    a,b=snapshot(n,t),snapshot(e,t)
    if a is None or b is None or abs(a[1].value-b[1].value)>max_skew_ns:return None
    return a[0],b[0]

def sample(n,e,t,step,duration):
    if step<=0 or duration<=0 or duration%step:raise ValueError('invalid grid')
    anchor=paired(n,e,t)
    if anchor is None:return None
    ds=[]
    for k in range(step,duration+1,step):
        x=paired(n,e,t+pd.Timedelta(seconds=k))
        if x is None:return None
        ds.append(displacement(*anchor,*x))
    return ds

def load(z,symbol):
    m=next(n for n in z.namelist() if n.endswith(symbol+'Z6_2026-11-09_ticks.parquet'))
    x=pq.read_table(pa.BufferReader(z.read(m))).to_pandas()
    assert x.symbol.nunique()==1 and x.symbol.iloc[0]==symbol+'Z6'
    assert x.ts.is_monotonic_increasing and not x.ts.duplicated().any()
    assert x[['ts','price']].notna().all().all() and ((x.price*4)%1==0).all()
    return x.set_index('ts').price

def run(path):
    with open(path,'rb') as f:
        sha=hashlib.sha256(f.read()).hexdigest()
    assert sha=='0393ec579d453d016b5a838392349a0e6f21f3ddd211f3e7c24bb5c8cb63fc72'
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        n,e=load(z,'NQ'),load(z,'ES')
    starts=[pd.Timestamp('2026-11-09T14:30:00Z')+pd.Timedelta(seconds=1350*i) for i in range(16)]
    c=Counter(); canc={30:[],90:[]}
    for t in starts:
        x,y=[sample(n,e,t,k,1350) for k in (30,90)]
        for k,d in [(30,x),(90,y)]:
            if d is None:c[f'missing_{k}']+=1;continue
            term,mean,can=summarize(d); canc[k].append(can)
            c[f'eligible_{k}']+=1
            c[f'discordant_{k}']+=term!=mean
            c[f'opposite_{k}']+=term*mean==-1
            c[f'zero_terminal_{k}']+=term==0
            c[f'zero_mean_{k}']+=mean==0
        if x is not None and y is not None:
            assert y==x[2::3]
            a,b=summarize(x),summarize(y)
            assert a[0]==b[0]
            c['matched']+=1
            c['matched_path_sign_disagree']+=a[1]!=b[1]
            c['matched_discordance_class_disagree']+=(a[0]!=a[1])!=(b[0]!=b[1])
    assert c['eligible_30']+c['missing_30']==16 and c['eligible_90']+c['missing_90']==16
    print('archive_sha256',sha,'NQ_records',len(n),'ES_records',len(e))
    print('counts',json.dumps(dict(c),sort_keys=True))
    for k,vals in canc.items():
        if vals:
            a=sorted(vals); m=(a[(len(a)-1)//2]+a[len(a)//2])/2
            print('cancellation',k,'min median max',*[round(float(v),6) for v in [a[0],m,a[-1]]])
    print('research_only no outcome scoring')
if __name__=='__main__':run(sys.argv[1])
