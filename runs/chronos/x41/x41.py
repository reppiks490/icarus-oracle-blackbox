"""X41 R05: blocked-evidence report only, using unchanged X40/C40.
No provider client, scoring, writer changes or authorization activation."""
from pathlib import Path
import json,hashlib,tempfile
import x40,c40
from test_c40 import authority,KEY
from c32 import digest
MATRIX="5e011e05ff06d9d3ec04ade375a2fcc7ebf328ee69760e0c1903115fe501d7d0"
X39="a2da847c8af5838d7acb50ec63768d89c4a2df4da13e9c1aae2fe65559a8b25d"
X40="0a9ec9c515f80ad334ab49f7608adbf0f29913ddcb6301c50febb82ff94651dc"
C40="ed9d6d835d2f5e304ae0dd21bd96bd894bc46e49c8f8fd790dbe1e7e97eb6030"
PINS={"x39":"6bc7f449ed7eaee3f3aba25efb1d66810429c367","x40":"17b50579837b03e1ac83dc809a27db723a138dbb","c40":"c753c26e9836f6059323418b8d8dbc486cf51c39"}
FIELDS=("provider_raw_symbol","provider_instrument_id","definition_evidence","required_schema","account_entitlement","zero_additional_cost_proven","authorization_receipt","source_artifact_sha256","actual_availability_evidence")
EXTRA=("effective_dated_outright_expiration_and_tick_definition","authorized_schema_and_utc_interval","zero_credit_and_license_scope","raw_bytes_acquisition_route_and_timestamp","row_level_event_availability_lineage","independent_coverage_and_warnings","provider_partition_sequence_and_corrections")
def need(ok,msg):
 if not ok:raise ValueError(msg)
def verify_source(path,pin):
 raw=Path(path).read_bytes()
 need(hashlib.sha256(raw).hexdigest()==pin,"source pin mismatch: "+str(path))
 return raw
def scope():
 s=x40.slots()
 return dict(start_ns=s[0]-x40.Q,end_ns=s[-1]+x40.Q,decision_ns=30*10**9,slot_ns=list(s))
def report(root):
 root=Path(root)
 raw=verify_source(root/"oracle02.json",MATRIX)
 old=json.loads(raw)
 x39=json.loads(verify_source(root/"x39.json",X39))
 verify_source(root/"x40.py",X40);verify_source(root/"c40.py",C40)
 s=scope();contracts=list(x40.CONTRACTS)
 need(old["kind"]=="DOCUMENTATION_REVIEW_NOT_AUTHORIZATION_RECEIPT","wrong source kind")
 need(old["artifact_version"]=="ORACLE-02-public-review-1.0" and old["frozen_cohort"]==contracts,"matrix scope")
 need(old["cohort_modified"] is False and old["exact_X39_source_verified"] is False and old["exact_cutoff_utc_ns"] is None and old["exact_request_interval_utc"] is None,"unexpected matrix changes")
 need(len(s["slot_ns"])==15 and s["slot_ns"]==list(range(1796654700000000000,1796673600000000001,1350*10**9)),"frozen slots")
 need([x["pinned"] for x in x39["contracts"]]==contracts and [x["frozen_symbol"] for x in old["contracts"]]==contracts,"contract list")
 need(x39["cohort"]=={"start":"2026-12-07T14:22:30Z","end_exclusive":"2026-12-07T20:22:30Z","slots":15,"first_slot":"2026-12-07T14:45:00Z","slot_seconds":1350,"decision_seconds":30},"X39 interval")
 for a,b in zip(old["contracts"],x39["contracts"]):
  need(a["admission"]=="BLOCKED" and all(a[k] is None for k in FIELDS),"unexpected evidence; requires new independent review")
  need(b["admitted"] is False and b["zero_additional_cost_entitlement_verified"] is False and b["exact_instrument_id"] is None,"unexpected entitlement")
 # Empty bytes are a pinned absence marker, not a market artifact or coverage proof.
 h=x40.sha(b"");pins={str(t):[h,h] for t in s["slot_ns"]}
 windows=[]
 for t in s["slot_ns"]:
  r=x40.admit(t,b"",b"",h,h,mode="real")
  need(x40.verify(r,t,b"",b"",h,h,mode="real") and r["status"]=="missing_input" and r["scoring_authorized"] is False and r["signal"] is None,"X40 fail closed")
  detail=[]
  for a,b in zip(old["contracts"],x39["contracts"]):
   detail.append(dict(contract=a["frozen_symbol"],candidate_provider=a["candidate_provider"],candidate_dataset=a["candidate_dataset"],candidate_raw_symbol=b["expected_raw_symbol"],candidate_symbol_verified=False,status="missing_input",source_artifact_sha256=None,missing=[k for k in FIELDS if a[k] is None]+list(EXTRA)))
  windows.append(dict(slot_ns=t,prior_start_ns=t-x40.Q,cutoff_ns=t+s["decision_ns"],expiry_ns=t+x40.Q,contracts=detail,input_kind="NO_ARTIFACT_EMPTY_BYTES",market_artifact_sha256=None,receipt=r))
 # Use exact owner-provided synthetic authority only as an isolated schema scaffold.
 # No forecast registration, outcome submission or real authorization.
 a=authority()
 with tempfile.TemporaryDirectory(prefix="x41_missing_preflight_") as td:
  z=c40.Join(Path(td)/"missing.db",a,digest(a),{"test":KEY},"real",pins,{})
  try:
   for w in windows:need(z.receive(w["slot_ns"],w["receipt"],b"",b""),"new missing receipt")
   partition=z.partition()
  finally:z.close()
 need(partition["counts"]=={"missing_input":15} and partition["opportunities"]==15 and partition["market_scored"]==0,"C40 partition")
 out=dict(schema="x41.missing-input.v1",parents=PINS,source_sha256=MATRIX,source_hashes={"x39.json":X39,"x40.py":X40,"c40.py":C40},scope=s,authorization=False,availability_policy="independently_evidenced_consumer_availability_utc_ns",provider_capture_is_consumer_availability=False,reconciliation={"source_kind":old["kind"],"exact_scope_from":"pinned_X39_X40","source_scope_was_unverified":True,"scope_verified_not_entitlement":True},counts={"scheduled":15,"missing_input":15,"admitted":0,"scored":0,"contract_slots_missing":60},windows=windows,c40_partition=partition,c40_authority_kind="public synthetic schema scaffold only, no forecast or outcome submission",sentinel_sha256=h,provider_requests=0,spend=0,credits_consumed=0)
 out["report_sha256"]=x40.sha(x40.enc(out))
 return out
if __name__=="__main__":
 r=report(Path(__file__).resolve().parent)
 Path("missing_input_receipt.json").write_bytes(json.dumps(r,indent=2,sort_keys=True).encode()+b"\n")
 print(json.dumps({"counts":r["counts"],"c40":r["c40_partition"]["counts"],"report_sha256":r["report_sha256"]},sort_keys=True))
