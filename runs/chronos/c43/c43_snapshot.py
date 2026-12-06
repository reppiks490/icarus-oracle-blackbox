"""C43: deterministic cooperative observer interleaving; synthetic data only."""
import hashlib, pathlib, sqlite3, tempfile, unittest
from contextlib import closing
from test_c40 import Tests as Fixture,S,KEY
from test_c41 import args,observer,fill
from c41 import Writer,Observer
from c32 import digest
import x40,c42

class C43(unittest.TestCase):
 def setUp(self):
  self.t=Fixture(); self.t.setUp(); self.p=self.t.path
 def tearDown(self):
  self.t.tearDown()
 def seed(self,mode):
  z=Writer(self.p,*args(self.t))
  actual=z._join.db.execute('PRAGMA journal_mode='+mode).fetchone()[0]
  self.assertEqual(actual,mode.lower())
  fill(self.t,z);z.submit_outcome(self.t.o)
  return z
 def interleave(self,o,action):
  original=o._join._receipt; calls=[]
  def hook(s):
   if s==S[1] and not calls:
    calls.append(s);action()
   return original(s)
  o._join._receipt=hook
  try:return o.partition()
  finally:
   o._join._receipt=original
   self.assertEqual(calls,[S[1]])
 def test_wal_quarantine_commit_mid_snapshot(self):
  z=self.seed('WAL')
  try:
   o=observer(self.t,self.p)
   try:
    before=o.partition()
    def commit():
     self.assertEqual(z.submit_outcome(self.t.conflict),{'quarantined':True})
    during=self.interleave(o,commit)
    after=o.partition()
    self.assertEqual(during,before)
    self.assertEqual(before['counts'],dict(missing_input=12,missing_outcome=1,fixture_abstention=1,fixture_outcome_present=1))
    self.assertEqual(after['counts'],dict(missing_input=12,missing_outcome=1,fixture_abstention=1,quarantined=1))
    for q in (before,during,after):
     self.assertEqual(q['opportunities'],15);self.assertEqual(q['market_scored'],0)
    print('WAL_BEFORE',before['counts'],'DURING',during['counts'],'AFTER',after['counts'])
   finally:o.close()
  finally:z.close()
  o=observer(self.t,self.p)
  try:self.assertEqual(o.partition(),after)
  finally:o.close()
 def test_rollback_reader_blocks_commit_then_retry(self):
  z=self.seed('DELETE')
  try:
   z._join.db.execute('PRAGMA busy_timeout=0')
   o=observer(self.t,self.p)
   try:
    before=o.partition();s=S[3]
    def blocked():
     with self.assertRaisesRegex(sqlite3.OperationalError,'locked'):
      z.receive(s,self.t.r[s],*self.t.p[s][:2])
     self.assertFalse(z._join.db.in_transaction)
    during=self.interleave(o,blocked)
    self.assertEqual(during,before)
    self.assertEqual(o.partition(),before)
    self.assertTrue(z.receive(s,self.t.r[s],*self.t.p[s][:2]))
    after=o.partition()
    self.assertEqual(after['counts'],dict(missing_input=11,missing_outcome=1,fixture_abstention=2,fixture_outcome_present=1))
    self.assertEqual(after['opportunities'],15);self.assertEqual(after['market_scored'],0)
    print('DELETE_BLOCKED_ROLLBACK',during['counts'],'RETRY',after['counts'])
   finally:o.close()
  finally:z.close()
 def test_real_partial_receipts_observer(self):
  raw=pathlib.Path(c42.__file__).with_name('missing_input_receipt.json').read_bytes()
  r=c42.validate(raw);p=r['sentinel_sha256'];pins={str(s):[p,p] for s in S}
  a=self.t.a; cfg=(a,digest(a),{'test':KEY},'real',pins,{})
  z=Writer(self.p,*cfg)
  try:
   o=Observer(self.p,a,digest(a),'real',pins,{})
   try:
    for i,w in enumerate(r['windows'],1):
     self.assertTrue(z.receive(w['slot_ns'],w['receipt'],b'',b''))
     if i in (1,7,15):
      q=o.partition()
      self.assertEqual(q['counts'],{'missing_input':15});self.assertEqual(q['market_scored'],0)
      self.assertEqual(sum(v['reason']=='real_authority_unavailable' for v in q['rows']),i)
      print('REAL_COMMITTED_RECEIPTS',i,'PARTITION',q['counts'],'SCORED',q['market_scored'])
    final=o.partition()
   finally:o.close()
  finally:z.close()
  o=Observer(self.p,a,digest(a),'real',pins,{})
  try:self.assertEqual(o.partition(),final)
  finally:o.close()
if __name__=='__main__':unittest.main(verbosity=2)
