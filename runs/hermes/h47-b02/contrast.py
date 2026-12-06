from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import hashlib,sys,json,zipfile
import pandas as pd
from b02 import bounds,classify

def ratio_range(center,radius,anchor,r):
    center,radius,anchor,r=map(F,(center,radius,anchor,r))
    if min(radius,r)<0 or anchor<=r:raise ValueError('invalid denominator or radius')
    corners=[v/a for v in (center-radius,center+radius) for a in (anchor-r,anchor+r)]
    return min(corners),max(corners)

def weights(m):
    if m<1:raise ValueError('empty')
    return [-F(1,m)]*(m-1)+[F(m-1,m)]

def nominal_contrast(anchor,rows):
    n0,e0=map(F,anchor)
    w=weights(len(rows))
    return sum(v*(F(n)/n0-F(e)/e0) for v,(n,e) in zip(w,rows))

def contrast_range(anchor,rows,r):
    r=F(r)
    n0,e0=map(F,anchor)
    w=weights(len(rows))
    if r<0 or min(n0,e0,*[F(p) for row in rows for p in row])<=r:raise ValueError('invalid radius or price')
    rad=r*sum(map(abs,w))
    n=sum(v*F(row[0]) for v,row in zip(w,rows))
    e=sum(v*F(row[1]) for v,row in zip(w,rows))
    a,b=ratio_range(n,rad,n0,r)
    c,d=ratio_range(e,rad,e0,r)
    return a-d,b-c

def independent_range(anchor,rows,r):
    l=h=F(0)
    for w,row in zip(weights(len(rows)),rows):
        a,b=bounds(*anchor,*row,r)
        l+=min(w*a,w*b);h+=max(w*a,w*b)
    return l,h

def run(path,parent):
    p=Path(parent)
    assert hashlib.sha256(p.read_bytes()).hexdigest().upper()=='D422CA6475E3973DB478F6D469CDF0F582A63B6CC302F4EE82AACBAF11104364'
    sys.path.insert(0,str(p.parent))
    from b01 import load,paired
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()=='0393ec579d453d016b5a838392349a0e6f21f3ddd211f3e7c24bb5c8cb63fc72'
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        n,e=load(z,'NQ'),load(z,'ES')
    c=Counter(); ratios=[]
    for i in range(16):
        t=pd.Timestamp('2026-11-09T14:30:00Z')+pd.Timedelta(seconds=1350*i)
        a=paired(n,e,t); rows=[paired(n,e,t+pd.Timedelta(seconds=k)) for k in range(30,1351,30)]
        if a is None or any(x is None for x in rows):
            c['missing']+=1;continue
        c['complete']+=1
        v=nominal_contrast(a,rows)
        s=contrast_range(a,rows,F(1,4)); u=independent_range(a,rows,F(1,4))
        assert u[0]<=s[0]<=v<=s[1]<=u[1]
        c['shared_certified']+=classify(s)!=0
        c['independent_certified']+=classify(u)!=0
        c['newly_certified']+=classify(s)!=0 and classify(u)==0
        c['strictly_narrower']+=(s[1]-s[0])<(u[1]-u[0])
        c['nominal_positive']+=v>0;c['nominal_negative']+=v<0
        ratios.append((s[1]-s[0])/(u[1]-u[0]))
    assert c['complete']==10 and c['missing']==6
    print('counts',json.dumps(dict(c),sort_keys=True))
    a=sorted(ratios)
    med=(a[(len(a)-1)//2]+a[len(a)//2])/2
    print('shared/independent width ratio min median max',*[round(float(x),6) for x in (a[0],med,a[-1])])
    print('conditional perturbation contrast only; no scores')
if __name__=='__main__':run(*sys.argv[1:])
