"""Frozen synthetic regression tests; C33_BASELINE=1 runs against pinned C32."""
import os, hashlib, sqlite3, tempfile, unittest
from pathlib import Path
from c32 import Ledger as Baseline, digest, signed
if os.environ.get('C33_BASELINE') == '1':
    Ledger = Baseline
else:
    from c33 import Ledger
KEY=b'C33 public synthetic fixture only'
F=dict(contract='NQZ26',session='S',side='top',issue=0,start=10,end=20,target=400)
I=dict(source='fixture',inputId='i1',contentHash='a'*64,event=-3,published=-2,received=-1)
R=[dict(contract='NQZ26',t=t,p=p,seq=s) for t,p,s in [(11,400,1),(12,420,2),(13,399,3)]]
A=dict(sessions={'S':dict(id='S',start=0,end=30)},instruments={'NQZ26':dict(listed=0,expiry=30)},opportunities=[dict(F,inputIds=['i1']),dict(F,side='bottom',inputIds=['i1'])],issuers={'test':hashlib.sha256(KEY).hexdigest()},input_sources=['fixture'],inputs={'i1':I},stream='epoch1')
def rec(rows=R,**kw):
    b=dict(contract='NQZ26',session='S',start=10,end=20,authority=digest(A),issuer='test',stream='epoch1',complete=True,gaps=[],published=21,received=22,count=len(rows),digest=digest(rows),first=rows[0]['seq'],last=rows[-1]['seq']); b.update(kw); return signed(b,KEY)
class Regression(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'ledger.db'; self.l=self.open()
    def open(self): return Ledger(self.path,A,digest(A),{'test':KEY})
    def tearDown(self): self.l.close(); self.tmp.cleanup()
    def reg(self,g=F,inputs=None,id='x'): self.l.register(id,g,[dict(I)] if inputs is None else inputs)
    def score(self,id='x',rows=R,receipt=None): return self.l.evaluate(id,rows,rec(rows) if receipt is None else receipt,23)
    def test_full_path(self):
        self.reg(); self.assertEqual(self.score(),dict(error=20,exact=False,touch=True,adverse=20))
    def test_shift_cutoff(self):
        with self.assertRaises(ValueError): self.reg(dict(F,issue=9),[dict(I,event=6,published=7,received=8)])
    def test_missing_identity(self):
        with self.assertRaises(ValueError): self.reg(inputs=[{k:v for k,v in I.items() if k!='inputId'}])
    def test_wrong_content_hash(self):
        with self.assertRaises(ValueError): self.reg(inputs=[dict(I,contentHash='b'*64)])
    def test_mutable_slot(self):
        with self.assertRaises((TypeError,ValueError,AttributeError)):
            self.l.slots[self.l.slot(F)]=(10,12); self.reg(dict(F,end=12))
    def test_sql_replace(self):
        self.reg(); self.score(); self.l.db.execute('PRAGMA recursive_triggers=OFF')
        with self.assertRaises(sqlite3.IntegrityError): self.l.db.execute("INSERT OR REPLACE INTO scores VALUES ('x','fake','{}')")
    def test_conflicting_receipt(self):
        self.reg(); self.reg(dict(F,side='bottom'),id='y'); self.score()
        altered=[dict(r) for r in R]; altered[1]['p']=400
        with self.assertRaises(ValueError): self.score('y',altered)
    def test_same_receipt_both_sides(self):
        self.reg(); self.reg(dict(F,side='bottom'),id='y'); self.score(); self.assertEqual(self.score('y')['error'],1)
    def test_durable_rejected_attempt(self):
        self.reg(); altered=[R[0],R[2]]
        with self.assertRaises(ValueError): self.score(rows=altered,receipt=rec())
        self.l.close(); self.l=self.open()
        row=self.l.db.execute('SELECT forecast_id,reason FROM rejections').fetchone(); self.assertEqual(row,('x','row binding'))
        self.assertEqual(self.l.counts(),(2,1,0)); self.assertEqual(self.score()['error'],20)
    def test_duplicate_input(self):
        with self.assertRaises(ValueError): self.reg(inputs=[dict(I),dict(I)])
    def test_restart(self):
        self.reg(); self.score(); self.l.close(); self.l=self.open()
        with self.assertRaises(ValueError): self.score()
    def test_forged_receipt(self):
        self.reg(); bad=rec(); bad['body']['digest']='b'*64
        with self.assertRaises(ValueError): self.score(receipt=bad)
if __name__=='__main__': unittest.main(verbosity=2)
