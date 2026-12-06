"""X40 row-bound preflight. Only synthetic fixture admission is enabled."""
import hashlib,json,re
from datetime import datetime,timezone
ROOTS=("NQ","ES","YM","RTY")
CONTRACTS=tuple(r+"Z26" for r in ROOTS)
Q=1350*10**9
FIRST=int(datetime(2026,12,7,14,45,tzinfo=timezone.utc).timestamp())*10**9
MAX_BYTES=32*1024*1024
ROW_KEYS={"contract","instrument","partition","ordinal","event_ns","available_ns","price_ticks"}
WITNESS_KEYS={"schema","slot_ns","artifact_sha256","clock","cost","coverage"}
COVER_KEYS={"contract","instrument","partition","start_ns","end_ns","complete","count","row_set_sha256"}
def slots():return tuple(FIRST+i*Q for i in range(15))
def enc(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False,ensure_ascii=True).encode("utf-8")
def sha(b):return hashlib.sha256(b).hexdigest()
def exact_int(x):return type(x) is int
def identifier(x):return type(x) is str and bool(re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}",x))
def valid_digest(x):return type(x) is str and bool(re.fullmatch("[0-9a-f]{64}",x))
class Rejection(ValueError):pass
def need(condition,reason):
 if not condition:raise Rejection(reason)
def unique_object(pairs):
 o={}
 for k,v in pairs:
  need(k not in o,"duplicate_json_key")
  o[k]=v
 return o
def invalid_constant(x):raise Rejection("nonfinite_json")
def parse(b):
 need(type(b) is bytes and 0<len(b)<=MAX_BYTES,"artifact_bytes")
 try:return json.loads(b.decode("utf-8","strict"),object_pairs_hook=unique_object,parse_constant=invalid_constant)
 except (UnicodeError,json.JSONDecodeError,RecursionError,ValueError) as e:
  if isinstance(e,Rejection):raise
  raise Rejection("invalid_json") from None
def record(base,reason=None,extrema=None,selected=None,signal=None):
 # Hash-bound, reproducible, not a signed or persisted authorization.
 out={**base,"status":"missing_input" if reason else "synthetic_admitted",
      "reason":reason,"signal":signal,"extrema":extrema or {},
      "selected":selected or {},"scoring_authorized":False}
 out["receipt_sha256"]=sha(enc(out))
 return out
def row_ref(i,r):
 return {**r,"row_index":i,"row_sha256":sha(enc(r))}
def admit(slot,raw,witness,expected_raw,expected_witness,*,mode="real"):
 base={"schema":"x40.admission.v1","cohort":"X38-2026-12-07","parent":"d625b45416f17d2661874bd784494783b1606a16",
       "mode":mode if mode in ("real","fixture") else "invalid",
       "slot_ns":slot if exact_int(slot) else None,
       "cutoff_ns":slot+30*10**9 if exact_int(slot) else None,
       "artifact_sha256":sha(raw) if type(raw) is bytes and len(raw)<=MAX_BYTES else None,
       "witness_sha256":sha(witness) if type(witness) is bytes and len(witness)<=MAX_BYTES else None,
       "pinned_artifact_sha256":expected_raw if valid_digest(expected_raw) else None,
       "pinned_witness_sha256":expected_witness if valid_digest(expected_witness) else None}
 try:
  need(exact_int(slot) and slot in slots(),"not_frozen_slot")
  # Real activation needs separately authenticated entitlement, mapping, event and
  # consumer-availability provenance, coverage/sequence and trusted pin registry.
  # No real authority is registered by this research artifact.
  need(mode=="fixture","real_authority_unavailable")
  need(valid_digest(expected_raw) and base["artifact_sha256"]==expected_raw,"artifact_pin_mismatch")
  need(valid_digest(expected_witness) and base["witness_sha256"]==expected_witness,"witness_pin_mismatch")
  a,w=parse(raw),parse(witness);cut=slot+30*10**9;start=slot-Q
  need(type(a) is dict and set(a)=={"schema","rows"} and a["schema"]=="x40.rows.v1" and type(a["rows"]) is list,"row_schema")
  need(type(w) is dict and set(w)==WITNESS_KEYS and w["schema"]=="x40.witness.v1","witness_schema")
  need(exact_int(w["slot_ns"]) and w["slot_ns"]==slot and w["artifact_sha256"]==expected_raw,"witness_binding")
  need(w["clock"]=="exchange_event_and_consumer_availability_utc_ns" and w["cost"]=="zero_cash_zero_credit","clock_or_cost")
  coverage=w["coverage"]
  need(type(coverage) is list and len(coverage)==4,"missing_quartet_coverage")
  mappings={}
  for x in coverage:
   need(type(x) is dict and set(x)==COVER_KEYS,"coverage_schema")
   c=x["contract"]
   need(type(c) is str and c in CONTRACTS and c not in mappings,"contract_mapping")
   need(identifier(x["instrument"]) and identifier(x["partition"]),"identity")
   need(exact_int(x["start_ns"]) and exact_int(x["end_ns"]) and x["start_ns"]==start and x["end_ns"]==cut and x["complete"] is True,"coverage_incomplete")
   need(exact_int(x["count"]) and x["count"]>0 and valid_digest(x["row_set_sha256"]),"coverage_count_digest")
   mappings[c]=x
  need(len({x["instrument"] for x in mappings.values()})==4,"duplicate_instrument")
  # Fixture ordinals are per-contract normalized artifact ordinals, not venue sequences.
  # No inference of exchange coverage from contiguous filtered ordinals.
  groups={c:[] for c in CONTRACTS};ordinals={c:[] for c in CONTRACTS}
  for i,r in enumerate(a["rows"]):
   need(type(r) is dict and set(r)==ROW_KEYS,"row_schema")
   c=r["contract"]
   need(type(c) is str and c in mappings,"row_contract")
   x=mappings[c]
   need(r["instrument"]==x["instrument"] and r["partition"]==x["partition"],"row_identity")
   need(all(exact_int(r[k]) for k in ("ordinal","event_ns","available_ns","price_ticks")) and r["ordinal"]>0,"row_integer")
   e,v=r["event_ns"],r["available_ns"]
   need(v>=e,"availability_before_event")
   need(start<=e<=cut,"row_outside_artifact_scope")
   ordinals[c].append(r["ordinal"])
   if e==cut:continue
   need(e<cut and v<cut,"late_pre_cutoff_event")
   groups[c].append((i,r))
  extrema={};selected={}
  for c in CONTRACTS:
   g=groups[c];x=mappings[c]
   need(ordinals[c]==list(range(1,len(ordinals[c])+1)),"ordinal_gap_duplicate_order")
   need(len(g)==x["count"] and sha(enc([r for i,r in g]))==x["row_set_sha256"],"row_set_binding")
   prior=[z for z in g if z[1]["event_ns"]<slot]
   first=[z for z in g if z[1]["event_ns"]>=slot]
   need(bool(prior) and bool(first),"empty_segment")
   # Deterministic tie break: first artifact row. All selected rows retained by hash and index.
   def extremum(z,high):
    i,r=min(z,key=lambda t:((-1 if high else 1)*t[1]["price_ticks"],t[0]))
    return row_ref(i,r)
   extrema[c]={"priorHigh":extremum(prior,True),"priorLow":extremum(prior,False),
               "firstHigh":extremum(first,True),"firstLow":extremum(first,False)}
   selected[c]={"count":len(g),"row_set_sha256":x["row_set_sha256"],
                "rows":[row_ref(i,r) for i,r in g]}
  def p(c,k):return extrema[c][k]["price_ticks"]
  bull=p("NQZ26","firstLow")>=p("NQZ26","priorLow") and any(p(c,"firstLow")<p(c,"priorLow") for c in CONTRACTS[1:])
  bear=p("NQZ26","firstHigh")<=p("NQZ26","priorHigh") and any(p(c,"firstHigh")>p(c,"priorHigh") for c in CONTRACTS[1:])
  return record(base,extrema=extrema,selected=selected,signal="conflict" if bull and bear else "bull" if bull else "bear" if bear else "neither")
 except Rejection as e:return record(base,str(e))
def verify(receipt,slot,raw,witness,expected_raw,expected_witness,*,mode="real"):
 try:return enc(receipt)==enc(admit(slot,raw,witness,expected_raw,expected_witness,mode=mode))
 except (ValueError,TypeError,RecursionError):return False
