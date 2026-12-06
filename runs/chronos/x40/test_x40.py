import unittest,json,hashlib,copy
from x40 import admit,verify,slots
S=1796654700000000000
# Compute fixture slot independently from UTC date.
from datetime import datetime,timezone
S=int(datetime(2026,12,7,14,45,tzinfo=timezone.utc).timestamp())*10**9
Q=1350*10**9; C=S+30*10**9
ROOTS=("NQ","ES","YM","RTY")
def enc(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def fixture():
 rows=[]; maps=[]
 for r in ROOTS:
  maps.append(dict(contract=r+"Z26",instrument=r+"-fixture",partition=r+"-fixture"))
  for i,(t,p) in enumerate(((S-2000,100),(S-1000,90),(S+1000,99),(S+2000,91))):
   rows.append(dict(contract=r+"Z26",instrument=r+"-fixture",partition=r+"-fixture",ordinal=i+1,event_ns=t,available_ns=t+1,price_ticks=p))
 return dict(schema="x40.rows.v1",rows=rows),maps
def add(a,r,e,v,p):
 a["rows"].append(dict(contract=r+"Z26",instrument=r+"-fixture",partition=r+"-fixture",ordinal=5,event_ns=e,available_ns=v,price_ticks=p))
def pack(a,m,mut=None):
 raw=enc(a); coverage=[]
 for x in m:
  rr=[r for r in a["rows"] if r["contract"]==x["contract"] and S-Q<=r["event_ns"]<C]
  coverage.append(dict(**x,start_ns=S-Q,end_ns=C,complete=True,count=len(rr),row_set_sha256=sha(enc(rr))))
 w=dict(schema="x40.witness.v1",slot_ns=S,artifact_sha256=sha(raw),clock="exchange_event_and_consumer_availability_utc_ns",cost="zero_cash_zero_credit",coverage=coverage)
 if mut:mut(w)
 wb=enc(w)
 return raw,wb,sha(raw),sha(wb)
def go(a,m,mut=None,mode="fixture"):return admit(S,*pack(a,m,mut),mode=mode)
class X40(unittest.TestCase):
 def test_cohort(self):self.assertEqual(slots(),tuple(S+i*Q for i in range(15)))
 def test_neither(self):
  a,m=fixture();r=go(a,m);self.assertEqual((r["status"],r["signal"]),( "synthetic_admitted","neither"))
 def test_early_es(self):
  a,m=fixture();add(a,"ES",S+3000,S+3001,89);r=go(a,m);self.assertEqual(r["signal"],"bull");self.assertEqual(r["extrema"]["ESZ26"]["firstLow"]["price_ticks"],89)
 def test_late_es_equal(self):
  a,m=fixture();add(a,"ES",S+3000,C,89);self.assertEqual(go(a,m)["status"],"missing_input")
 def test_late_es_after(self):
  a,m=fixture();add(a,"ES",S+3000,C+1,89);self.assertEqual(go(a,m)["status"],"missing_input")
 def test_late_nq(self):
  a,m=fixture();add(a,"ES",S+3000,S+3001,89);add(a,"NQ",S+4000,C+1,89);self.assertEqual(go(a,m)["status"],"missing_input")
 def test_late_prior(self):
  a,m=fixture();add(a,"ES",S+3000,S+3001,89);add(a,"ES",S-500,C+1,88);self.assertEqual(go(a,m)["status"],"missing_input")
 def test_event_equal(self):
  a,m=fixture();add(a,"ES",C,C+1,89);self.assertEqual(go(a,m)["signal"],"neither")
 def test_availability_before_event(self):
  a,m=fixture();a["rows"][0]["available_ns"]-=2;self.assertEqual(go(a,m)["status"],"missing_input")
 def test_missing_peer(self):
  a,m=fixture();a["rows"]=[r for r in a["rows"] if r["contract"]!="YMZ26"];self.assertEqual(go(a,m)["status"],"missing_input")
 def test_missing_prior(self):
  a,m=fixture();a["rows"]=[r for r in a["rows"] if r["contract"]!="NQZ26" or r["event_ns"]>=S];self.assertEqual(go(a,m)["status"],"missing_input")
 def test_missing_first(self):
  a,m=fixture();a["rows"]=[r for r in a["rows"] if r["contract"]!="ESZ26" or r["event_ns"]<S];self.assertEqual(go(a,m)["status"],"missing_input")
 def test_wrong_id(self):
  a,m=fixture();a["rows"][0]["instrument"]="wrong";self.assertEqual(go(a,m)["status"],"missing_input")
 def test_wrong_contract(self):
  a,m=fixture();a["rows"][0]["contract"]="NQ1!";self.assertEqual(go(a,m)["status"],"missing_input")
 def test_duplicate(self):
  a,m=fixture();a["rows"].append(copy.deepcopy(a["rows"][0]));self.assertEqual(go(a,m)["status"],"missing_input")
 def test_ordinal_gap(self):
  a,m=fixture();a["rows"][0]["ordinal"]=20;self.assertEqual(go(a,m)["status"],"missing_input")
 def test_no_coverage(self):
  a,m=fixture();self.assertEqual(go(a,m,lambda w:w["coverage"][0].update(complete=False))["status"],"missing_input")
 def test_short_coverage(self):
  a,m=fixture();self.assertEqual(go(a,m,lambda w:w["coverage"][0].update(end_ns=C-1))["status"],"missing_input")
 def test_count_mismatch(self):
  a,m=fixture();self.assertEqual(go(a,m,lambda w:w["coverage"][0].update(count=9))["status"],"missing_input")
 def test_row_digest_mismatch(self):
  a,m=fixture();self.assertEqual(go(a,m,lambda w:w["coverage"][0].update(row_set_sha256="0"*64))["status"],"missing_input")
 def test_unpinned_raw(self):
  a,m=fixture();raw,w,h,k=pack(a,m);self.assertEqual(admit(S,raw+b" ",w,h,k,mode="fixture")["status"],"missing_input")
 def test_unpinned_witness(self):
  a,m=fixture();raw,w,h,k=pack(a,m);self.assertEqual(admit(S,raw,w+b" ",h,k,mode="fixture")["status"],"missing_input")
 def test_forged_artifact_witness(self):
  a,m=fixture();self.assertEqual(go(a,m,lambda w:w.update(artifact_sha256="0"*64))["status"],"missing_input")
 def test_real_closed(self):
  a,m=fixture();self.assertEqual(go(a,m,mode="real")["status"],"missing_input")
 def test_invalid_slot(self):
  a,m=fixture();self.assertEqual(admit(S-1,*pack(a,m),mode="fixture")["status"],"missing_input")
 def test_tampered_receipt(self):
  a,m=fixture();p=pack(a,m);r=admit(S,*p,mode="fixture");self.assertTrue(verify(r,S,*p,mode="fixture"));r["signal"]="bull";self.assertFalse(verify(r,S,*p,mode="fixture"))
 def test_row_binding(self):
  a,m=fixture();r=go(a,m);x=r["extrema"]["NQZ26"]["priorHigh"];self.assertEqual((x["event_ns"],x["available_ns"],x["row_sha256"]),(S-2000,S-1999,sha(enc(a["rows"][0]))))
 def test_conflict(self):
  a,m=fixture();add(a,"ES",S+3000,S+3001,89);add(a,"YM",S+3000,S+3001,101);self.assertEqual(go(a,m)["signal"],"conflict")
 def test_strict_equal_price(self):
  a,m=fixture();add(a,"ES",S+3000,S+3001,90);self.assertEqual(go(a,m)["signal"],"neither")
 def test_non_integer_time(self):
  a,m=fixture();a["rows"][0]["available_ns"]=float(a["rows"][0]["available_ns"]);self.assertEqual(go(a,m)["status"],"missing_input")
 def test_duplicate_json_keys(self):
  a,m=fixture();raw,w,h,k=pack(a,m);raw=b'{"schema":"x40.rows.v1","schema":"x40.rows.v1","rows":[]}';self.assertEqual(admit(S,raw,w,sha(raw),k,mode="fixture")["status"],"missing_input")
 def test_receipt_no_score(self):
  a,m=fixture();r=go(a,m);self.assertFalse(r["scoring_authorized"]);self.assertEqual(r["schema"],"x40.admission.v1")
if __name__=="__main__":unittest.main()
