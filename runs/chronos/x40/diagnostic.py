import json
from pathlib import Path
from test_x40 import S,C,fixture,add,pack
from x40 import admit,verify,slots,sha
def probe(name,mut,expected_status,expected_signal=None,expected_reason=None):
 a,m=fixture();mut(a);p=pack(a,m);r=admit(S,*p,mode="fixture")
 assert r["status"]==expected_status and r["signal"]==expected_signal and r["reason"]==expected_reason,(name,r["reason"])
 assert verify(r,S,*p,mode="fixture") and not r["scoring_authorized"]
 if expected_status=="missing_input":assert not r["selected"] and not r["extrema"]
 return {"case":name,"status":r["status"],"signal":r["signal"],"reason":r["reason"],"artifact_sha256":p[2],"witness_sha256":p[3],"receipt_sha256":r["receipt_sha256"]}
def early(a):add(a,"ES",S+3000,S+3001,89)
def late_nq(a):early(a);add(a,"NQ",S+4000,C+1,89)
def late_prior(a):early(a);add(a,"ES",S-500,C+1,88)
results=[
 probe("baseline",lambda a:None,"synthetic_admitted","neither"),
 probe("timely_ES",early,"synthetic_admitted","bull"),
 probe("late_ES_at_cutoff",lambda a:add(a,"ES",S+3000,C,89),"missing_input",expected_reason="late_pre_cutoff_event"),
 probe("late_ES_after_cutoff",lambda a:add(a,"ES",S+3000,C+1,89),"missing_input",expected_reason="late_pre_cutoff_event"),
 probe("late_NQ_masks_peer",late_nq,"missing_input",expected_reason="late_pre_cutoff_event"),
 probe("late_prior_quarter",late_prior,"missing_input",expected_reason="late_pre_cutoff_event"),
 probe("event_exactly_cutoff",lambda a:add(a,"ES",C,C+1,89),"synthetic_admitted","neither")]
a,m=fixture();early(a);p=pack(a,m);r=admit(S,*p,mode="fixture")
for filename,data in (("fixture_rows.json",p[0]),("fixture_witness.json",p[1])):
 Path(filename).write_bytes(data)
Path("fixture_receipt.json").write_text(json.dumps(r,indent=2,sort_keys=True)+"\n",encoding="utf-8")
# Verify the actual saved artifact bytes and round-tripped receipt.
saved=json.loads(Path("fixture_receipt.json").read_text(encoding="utf-8"))
assert verify(saved,S,Path("fixture_rows.json").read_bytes(),Path("fixture_witness.json").read_bytes(),p[2],p[3],mode="fixture")
real=[admit(s,b"",b"",None,None) for s in slots()]
assert all(x["status"]=="missing_input" and not x["scoring_authorized"] for x in real)
out={"schema":"x40.execution.v1","parent":"d625b45416f17d2661874bd784494783b1606a16","cases":results,"example":{"artifact_sha256":p[2],"witness_sha256":p[3],"receipt_sha256":r["receipt_sha256"]},"real":{"scheduled":len(real),"missing_input":len(real),"admitted":0,"scored":0,"reason":"real_authority_unavailable"}}
Path("execution.json").write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8")
print(json.dumps(out,sort_keys=True))
