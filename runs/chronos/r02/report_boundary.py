"""CHRONOS R02: read-only audit of exact X41 serialized reporting boundary.
No SQLite, provider, writer, admission or outcome calls.
"""
import ast, hashlib, json, sys
from pathlib import Path
from collections import Counter
PIN_REPORT="fa4a4f9adbc278b590fd72b9a725d95d4950e156064ab44db7e4dd027a5558ee"
PIN_C42="e5de657317246d6ad52104928a24dacc024052b8a613d0551d9f482b05cd0b89"
PIN_C40="ed9d6d835d2f5e304ae0dd21bd96bd894bc46e49c8f8fd790dbe1e7e97eb6030"
def need(ok,label):
    if not ok: raise AssertionError(label)
def exact(path,pin):
    b=path.read_bytes()
    need(hashlib.sha256(b).hexdigest()==pin,"byte pin "+path.name)
    return b
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def audit(root):
    report=exact(root/"missing_input_receipt.json",PIN_REPORT)
    source=exact(root/"c42.py",PIN_C42)
    core=exact(root/"c40.py",PIN_C40)
    # Inspect source without importing or executing C42/C40.
    tree=ast.parse(source)
    need(any(isinstance(n,ast.FunctionDef) and n.name=="run" for n in tree.body),"C42 source shape")
    ct=ast.parse(core)
    need(any(isinstance(n,ast.FunctionDef) and n.name=="partition" for n in ast.walk(ct)),"C40 reporting function")
    r=json.loads(report)
    b=dict(r); h=b.pop("report_sha256")
    need(hashlib.sha256(canonical(b)).hexdigest()==h,"canonical report digest")
    p=r["c40_partition"]; rows=p["rows"]; windows=r["windows"]
    frozen=tuple(1796654700000000000+i*1350*10**9 for i in range(15))
    need(tuple(row["slot_ns"] for row in rows)==frozen,"partition exact frozen slots")
    need(tuple(w["slot_ns"] for w in windows)==frozen,"window exact frozen slots")
    need(r["authorization"] is False and p["mode"]=="real","report mode")
    need(all(w["receipt"]["status"]=="missing_input" and w["receipt"]["scoring_authorized"] is False and w["receipt"]["signal"] is None and w["receipt"]["slot_ns"]==w["slot_ns"] and w["market_artifact_sha256"] is None for w in windows),"missing evidence receipt semantics")
    need(all(row["state"]=="missing_input" and row["signal"] is None and row["admitted_fixture"] is False and row["has_fixture_outcome"] is False and row["quarantined"] is False for row in rows),"partition flags")
    observed=Counter(row["state"] for row in rows)
    need(dict(observed)==p["counts"]=={"missing_input":15},"serialized partition reconciliation")
    need(r["counts"]=={"scheduled":15,"missing_input":15,"admitted":0,"scored":0,"contract_slots_missing":60},"published reporting totals")
    need(p["opportunities"]==len(rows)==15 and p["market_scored"]==0,"market score and denominator")
    # Independent read-only check; eligible/abstention are not published top-level fields.
    eligible=sum(w["receipt"]["mode"]=="real" and w["receipt"]["scoring_authorized"] is True and w["receipt"]["status"]!="missing_input" for w in windows)
    abstention=sum(row["state"] in ("abstention","fixture_abstention") for row in rows)
    scored=p["market_scored"]
    need((eligible,abstention,scored)==(0,0,0),"report boundary leak")
    need(sum(len(w["contracts"]) for w in windows)==60 and all(c["status"]=="missing_input" and c["source_artifact_sha256"] is None for w in windows for c in w["contracts"]),"contract-slot missing inventory")
    # Negative comparison: count existence or null signal instead of explicit state.
    naive={"receipt_presence_as_eligible":len(windows),"null_signal_as_abstention":sum(w["receipt"]["signal"] is None for w in windows),"receipt_presence_as_scored":len(windows)}
    need(set(naive.values())=={15},"negative control must disagree")
    print("PINS_VERIFIED=3/3")
    print("REPORT_SHA256="+h)
    print("PUBLISHED="+json.dumps(r["counts"],sort_keys=True))
    print("PARTITION="+json.dumps(p["counts"],sort_keys=True))
    print("DERIVED="+json.dumps(dict(opportunities=len(rows),eligible=eligible,abstention=abstention,scored=scored),sort_keys=True))
    print("NAIVE_NEGATIVE_CONTROL="+json.dumps(naive,sort_keys=True))
    print("REPORT_BOUNDARY_PASS")
if __name__=="__main__":
    audit(Path(sys.argv[1]))
