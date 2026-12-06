"""X37: previously inspected Nov9 vendor sample; exploratory diagnostics only."""
import sys, json, hashlib, zipfile
from collections import Counter
def signal(nprev,eprev,nfirst,efirst):
 bull=efirst[1]<eprev[1] and nfirst[1]>=nprev[1]
 bear=efirst[0]>eprev[0] and nfirst[0]<=nprev[0]
 return int(bull)-int(bear)
def measures(side,path):
 if side not in (-1,1) or len(path)==0: raise ValueError("invalid path")
 ds=[side*(p-path[0]) for p in path]
 return ds[-1],-min(ds),max(ds)
def nln(seconds):
 if not 0<=seconds<86400 or seconds%1350: raise ValueError("not canonical")
 i=seconds//1350
 return (i//16+1,i//4%4+1,i%4+1)
def run(path):
 import pandas as pd
 import pyarrow as pa
 import pyarrow.parquet as pq
 import numpy as np
 from pathlib import Path
 expected="0393ec579d453d016b5a838392349a0e6f21f3ddd211f3e7c24bb5c8cb63fc72"
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected
 with zipfile.ZipFile(path) as z:
  names={n.rsplit("/",1)[-1]:n for n in z.namelist()}
  sums=z.read(names["SHA256SUMS"]).decode().splitlines()
  for line in sums:
   sha,name=line.split()
   assert hashlib.sha256(z.read(names[name])).hexdigest()==sha
  print("verified_members",len(sums),flush=True)
  def load(root):
   f=pq.read_table(pa.BufferReader(z.read(names[root+"Z6_2026-11-09_ticks.parquet"])),columns=["symbol","ts","price","volume","trade_count"]).to_pandas()
   assert set(f.symbol)=={root+"Z6"}
   assert f.notna().all().all() and f.ts.is_monotonic_increasing and not f.ts.duplicated().any()
   assert ((f.price*4)%1==0).all() and (f.volume>0).all() and (f.trade_count==1).all()
   print(root,"rows",len(f),"volume",int(f.volume.sum()),flush=True)
   f=f.set_index("ts")
   minute=f.resample("1min").agg(open=("price","first"),high=("price","max"),low=("price","min"),close=("price","last"),volume=("volume","sum"),trade_count=("trade_count","sum")).dropna(subset=["open"])
   ref=pq.read_table(pa.BufferReader(z.read(names[root+"_2026-11-09_1m.parquet"]))).to_pandas().set_index("ts")
   assert minute.index.equals(ref.index) and (minute==ref[minute.columns]).all().all()
   print(root,"minute_reconciled",len(minute),flush=True)
   return f.price
  nq,es=load("NQ"),load("ES")
 quarter=pd.Timedelta(seconds=1350); first=pd.Timedelta(seconds=30)
 origin=pd.Timestamp("2026-11-08T23:00:00Z")
 def cut(s,a,b): return s[(s.index>=a)&(s.index<b)]
 def complete(s): return len(s.resample("30s").count().loc[lambda x:x>0])==45
 def hl(s): return (float(s.max()),float(s.min()))
 def stats(rows):
  if not rows:return {"n":0}
  a=np.array(rows)
  return {"n":len(rows),"positive":int((a[:,0]>0).sum()),"zero":int((a[:,0]==0).sum()),"negative":int((a[:,0]<0).sum()),"mean_signed_points":round(float(a[:,0].mean()),4),"mean_adverse_points":round(float(a[:,1].mean()),4),"max_adverse_points":float(a[:,1].max()),"mean_favorable_points":round(float(a[:,2].mean()),4)}
 for label,start,count in [("offset_control","2026-11-09T14:30:00Z",16),("canonical","2026-11-09T14:45:00Z",15)]:
  start=pd.Timestamp(start); cnt=Counter(); categories=Counter(); triggered=[]; longs=[]; shorts=[]; matched_long=[]; matched_short=[]; by_nln={}
  for i in range(count):
   a=start+i*quarter;b=a+quarter;c=a+first
   npv,epv=cut(nq,a-quarter,a),cut(es,a-quarter,a)
   nw,ew=cut(nq,a,b),cut(es,a,b)
   if not all(complete(s) for s in (npv,epv,nw,ew)):
    cnt["incomplete"]+=1;continue
   nf,ef=cut(nq,a,c),cut(es,a,c)
   post=cut(nq,c,b)
   assert not nf.empty and not ef.empty and not post.empty
   assert nf.index.max()<c and ef.index.max()<c and post.index.min()>=c
   n0,e0,n1,e1=map(hl,(npv,epv,nf,ef))
   bull=e1[1]<e0[1] and n1[1]>=n0[1]
   bear=e1[0]>e0[0] and n1[0]<=n0[0]
   side=signal(n0,e0,n1,e1)
   cnt["eligible"]+=1;cnt["bull" if side==1 else "bear" if side==-1 else "both" if bull and bear else "neither"]+=1
   path=post.to_numpy().tolist()
   lm=measures(1,path);sm=measures(-1,path)
   longs.append(lm);shorts.append(sm)
   if label=="canonical":
    tag=sum(nln(int((a-origin).total_seconds())))
    categories[tag]+=1
    by_nln.setdefault(tag,[])
   if side:
    m=lm if side==1 else sm
    triggered.append(m);matched_long.append(lm);matched_short.append(sm)
    if label=="canonical":by_nln[tag].append(m)
  assert cnt["eligible"]+cnt["incomplete"]==count
  assert sum(cnt[k] for k in ("bull","bear","both","neither"))==cnt["eligible"]
  assert len(triggered)==cnt["bull"]+cnt["bear"]
  print(json.dumps({"cohort":label,"counts":dict(cnt),"triggered":stats(triggered),"always_long_all":stats(longs),"always_short_all":stats(shorts),"always_long_matched":stats(matched_long),"always_short_matched":stats(matched_short),"nln_eligible":dict(categories),"nln_triggered":{k:stats(v) for k,v in by_nln.items()}},sort_keys=True),flush=True)
if __name__=="__main__":run(sys.argv[1])
