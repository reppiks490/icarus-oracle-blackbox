import unittest,json,hashlib
from pathlib import Path
import x40
from x41 import report,verify_source,scope
P=Path(__file__).resolve().parent
class TestPreflight(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=report(P)
 def test_exact_slots(self):
  self.assertEqual([x["slot_ns"] for x in self.r["windows"]],list(x40.slots()))
  self.assertEqual(len(self.r["windows"]),15)
 def test_scope(self):
  s=scope();self.assertEqual(s["start_ns"],x40.slots()[0]-x40.Q)
  self.assertEqual(s["end_ns"],x40.slots()[-1]+x40.Q)
  self.assertEqual(s["decision_ns"],30*10**9)
 def test_all_contracts(self):
  for w in self.r["windows"]:
   self.assertEqual([x["contract"] for x in w["contracts"]],list(x40.CONTRACTS))
 def test_no_authorization(self):
  self.assertEqual(self.r["counts"],{"scheduled":15,"missing_input":15,"admitted":0,"scored":0,"contract_slots_missing":60})
  self.assertFalse(self.r["authorization"])
 def test_missing_requirements(self):
  for w in self.r["windows"]:
   for x in w["contracts"]:
    self.assertEqual(x["status"],"missing_input")
    self.assertIn("account_entitlement",x["missing"])
    self.assertIn("actual_availability_evidence",x["missing"])
    self.assertIn("source_artifact_sha256",x["missing"])
    self.assertIn("independent_coverage_and_warnings",x["missing"])
    self.assertIsNone(x["source_artifact_sha256"])
 def test_empty_sentinel_not_market(self):
  for w in self.r["windows"]:
   self.assertEqual(w["input_kind"],"NO_ARTIFACT_EMPTY_BYTES")
   self.assertIsNone(w["market_artifact_sha256"])
   self.assertFalse(w["receipt"]["scoring_authorized"])
 def test_exact_receipt_recomputed(self):
  for w in self.r["windows"]:
   r=w["receipt"]; h=x40.sha(b"")
   self.assertTrue(x40.verify(r,w["slot_ns"],b"",b"",h,h,mode="real"))
   self.assertEqual(r["status"],"missing_input")
   self.assertEqual(r["reason"],"real_authority_unavailable")
   self.assertIsNone(r["signal"])
   self.assertFalse(r["selected"])
 def test_c40_real_partition(self):
  p=self.r["c40_partition"]
  self.assertEqual(p["mode"],"real")
  self.assertEqual(p["counts"],{"missing_input":15})
  self.assertEqual(p["opportunities"],15)
  self.assertEqual(p["market_scored"],0)
  self.assertEqual([r["slot_ns"] for r in p["rows"]],list(x40.slots()))
  self.assertTrue(all(not r["has_fixture_outcome"] and not r["admitted_fixture"] for r in p["rows"]))
 def test_matrix_hash(self):
  self.assertEqual(verify_source(P/"oracle02.json","5e011e05ff06d9d3ec04ade375a2fcc7ebf328ee69760e0c1903115fe501d7d0"),(P/"oracle02.json").read_bytes())
 def test_tamper(self):
  with self.assertRaises(ValueError):verify_source(P/"oracle02.json","0"*64)
 def test_original_unverified_unchanged(self):
  m=json.loads((P/"oracle02.json").read_bytes())
  self.assertFalse(m["exact_X39_source_verified"]); self.assertIsNone(m["exact_cutoff_utc_ns"])
  self.assertEqual(self.r["reconciliation"]["source_kind"],"DOCUMENTATION_REVIEW_NOT_AUTHORIZATION_RECEIPT")
  self.assertEqual(self.r["reconciliation"]["exact_scope_from"],"pinned_X39_X40")
 def test_provider_clock_not_arrival(self):
  self.assertEqual(self.r["availability_policy"],"independently_evidenced_consumer_availability_utc_ns")
  self.assertFalse(self.r["provider_capture_is_consumer_availability"])
if __name__=="__main__":unittest.main()
