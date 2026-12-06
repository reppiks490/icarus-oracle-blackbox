import unittest, tempfile, sqlite3, hashlib, copy
from pathlib import Path
from c32 import Ledger, digest, signed
KEY=b'public-synthetic-test-fixture-not-a-real-secret'
F=dict(contract='NQZ26',session='S',side='top',issue=0,start=10,end=20,target=400)
ROWS=[dict(contract='NQZ26',t=t,p=p,seq=s) for t,p,s in [(11,400,1),(12,420,2),(13,399,3)]]
INPUT=[dict(source='fixture',event=-3,published=-2,received=-1)]
def authority():
    return dict(sessions={'S':dict(id='S',start=0,end=30),'alias':dict(id='S',start=0,end=30)},instruments={'NQZ26':dict(listed=0,expiry=30),'NQH25':dict(listed=-100,expiry=9)},opportunities=[F,dict(F,side='bottom')],issuers={'test':hashlib.sha256(KEY).hexdigest()},input_sources=['fixture'],stream='epoch1')
def receipt(a,rs=ROWS,**kw):
    b=dict(contract='NQZ26',session='S',start=10,end=20,authority=digest(a),issuer='test',stream='epoch1',complete=True,gaps=[],published=21,received=22,count=len(rs),digest=digest(rs),first=rs[0]['seq'],last=rs[-1]['seq']); b.update(kw); return signed(b,KEY)
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'ledger.db'; self.a=authority(); self.pin=digest(self.a); self.l=self.open()
    def open(self): return Ledger(self.path,self.a,self.pin,{'test':KEY})
    def tearDown(self): self.l.close(); self.tmp.cleanup()
    def reg(self): self.l.register('x',F,INPUT)
    def test_full_path(self):
        self.reg(); self.assertEqual(self.l.evaluate('x',ROWS,receipt(self.a),23),dict(error=20,exact=False,touch=True,adverse=20))
    def test_authority_mutation(self):
        self.a['instruments']['NQH25']['expiry']=40; self.a['sessions']['S']['end']=40
        with self.assertRaisesRegex(ValueError,'instrument lifetime'): self.l.register('x',dict(F,contract='NQH25'),INPUT)
        with self.assertRaisesRegex(ValueError,'session'): self.l.register('x',dict(F,end=31),INPUT)
    def test_window_substitution(self):
        with self.assertRaisesRegex(ValueError,'exact window'): self.l.register('x',dict(F,start=11),INPUT)
    def test_late_publication(self):
        with self.assertRaisesRegex(ValueError,'as-of'): self.l.register('x',F,[dict(INPUT[0],published=1,received=2)])
    def test_unknown_input_source(self):
        with self.assertRaisesRegex(ValueError,'as-of'): self.l.register('x',F,[dict(INPUT[0],source='other')])
    def test_forged_manifest(self):
        self.reg(); bad=[ROWS[0],ROWS[2]]; r=receipt(self.a); r['body'].update(digest=digest(bad),count=2)
        with self.assertRaisesRegex(ValueError,'signature'): self.l.evaluate('x',bad,r,23)
        self.assertEqual(self.l.counts(),(2,1,0))
    def test_omitted_tick_original_receipt(self):
        self.reg()
        with self.assertRaisesRegex(ValueError,'row binding'): self.l.evaluate('x',[ROWS[0],ROWS[2]],receipt(self.a),23)
    def test_signed_gap(self):
        self.reg(); bad=[ROWS[0],ROWS[2]]
        with self.assertRaisesRegex(ValueError,'sequence or gap'): self.l.evaluate('x',bad,receipt(self.a,bad),23)
    def test_restart(self):
        self.reg(); self.l.evaluate('x',ROWS,receipt(self.a),23); self.l.close(); self.l=self.open()
        with self.assertRaisesRegex(ValueError,'already scored'): self.l.evaluate('x',ROWS,receipt(self.a),23)
        with self.assertRaises(sqlite3.IntegrityError): self.l.register('new',dict(F,session='alias'),INPUT)
        self.assertEqual(self.l.counts(),(2,1,1))
    def test_receipt_time(self):
        self.reg()
        with self.assertRaisesRegex(ValueError,'receipt time'): self.l.evaluate('x',ROWS,receipt(self.a,published=19),23)
    def test_receipt_scope(self):
        self.reg()
        with self.assertRaisesRegex(ValueError,'receipt scope'): self.l.evaluate('x',ROWS,receipt(self.a,start=9),23)
    def test_append_only(self):
        self.reg()
        with self.assertRaises(sqlite3.IntegrityError): self.l.db.execute("UPDATE forecasts SET body='{}'")
    def test_authority_pin(self):
        a=copy.deepcopy(self.a); a['stream']='other'
        with self.assertRaisesRegex(ValueError,'authority pin'): Ledger(self.path,a,self.pin,{'test':KEY})
    def test_two_sides_same_coverage(self):
        self.reg(); self.l.register("bottom",dict(F,side="bottom"),INPUT)
        r=receipt(self.a); self.l.evaluate("x",ROWS,r,23)
        self.assertEqual(self.l.evaluate("bottom",ROWS,r,23),dict(error=1,exact=False,touch=True,adverse=1))
        self.assertEqual(self.l.counts(),(2,2,2))
    def test_second_connection(self):
        other=self.open()
        try:
            self.reg()
            with self.assertRaises(sqlite3.IntegrityError): other.register("y",F,INPUT)
            other.evaluate("x",ROWS,receipt(self.a),23)
            with self.assertRaisesRegex(ValueError,"already scored"): self.l.evaluate("x",ROWS,receipt(self.a),23)
        finally: other.close()
    def test_authority_copy(self):
        self.l.a["instruments"]["NQH25"]["expiry"]=40
        with self.assertRaisesRegex(ValueError,"instrument lifetime"): self.l.register("x",dict(F,contract="NQH25"),INPUT)
    def test_invalid_opportunity(self):
        a=copy.deepcopy(self.a); a['opportunities']=[dict(F,contract='NQH25')]
        with self.assertRaisesRegex(ValueError,'instrument lifetime'): Ledger(Path(self.tmp.name)/'bad.db',a,digest(a),{'test':KEY})
if __name__=='__main__': unittest.main(verbosity=2)
