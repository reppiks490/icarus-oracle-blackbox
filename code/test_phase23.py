import unittest
from dataclasses import replace
from datetime import datetime,timedelta,timezone
from fractions import Fraction as F
from phase23 import Quote, causal_peer_value, chord_level, shared_directions
T=datetime(2026,12,5,14,tzinfo=timezone.utc)
REF=T-timedelta(hours=1)
CONTRACTS={'NQ':'NQZ26','ES':'ESZ26','YM':'YMZ26','RTY':'RTYZ26'}
def q(sym,p,t,delay=0,source='fixture'):
    return Quote(sym,CONTRACTS[sym],F(str(p)),t,t+timedelta(seconds=delay),source)
def quotes():
    return [q(sym,100,REF) for sym in CONTRACTS]+[q('NQ',103,T),q('ES',101,T),q('YM',102,T),q('RTY',103,T)]
def value(rows):
    return causal_peer_value(rows,REF,T,CONTRACTS,timedelta(seconds=10),timedelta(seconds=2))
class Phase23Tests(unittest.TestCase):
    def test_exact_value_and_residual(self):
        v=value(quotes());self.assertEqual((v.fair,v.residual),(F(102),F(1)))
    def test_future_available_current_abstains(self):
        rows=quotes();rows[-1]=q('RTY',103,T,1);self.assertIsNone(value(rows))
    def test_late_reference_not_backfilled(self):
        rows=quotes();rows[0]=q('NQ',100,REF,1);self.assertIsNone(value(rows))
    def test_wrong_contract_abstains(self):
        rows=quotes();rows[-1]=replace(rows[-1],contract='RTYH27');self.assertIsNone(value(rows))
    def test_stale_quote_abstains(self):
        rows=quotes();rows[-1]=q('RTY',103,T-timedelta(seconds=11));self.assertIsNone(value(rows))
    def test_skew_abstains(self):
        rows=quotes();rows[-1]=q('RTY',103,T-timedelta(seconds=3));self.assertIsNone(value(rows))
    def test_conflicting_latest_quote_abstains(self):self.assertIsNone(value(quotes()+[q('RTY',105,T,source='other')]))
    def test_future_quote_does_not_change_value(self):self.assertEqual(value(quotes()+[q('RTY',999,T+timedelta(seconds=1))]),value(quotes()))
    def test_naive_timestamp_rejected(self):
        with self.assertRaises(ValueError):q('ES',100,T.replace(tzinfo=None))
    def test_continuous_symbol_rejected(self):
        with self.assertRaises(ValueError):replace(q('ES',100,T),contract='ES1!')
    def test_missing_peer_abstains(self):self.assertIsNone(value([r for r in quotes() if r.symbol!='YM']))
    def test_chord_candidate_three_exact_prices(self):
        self.assertEqual([chord_level('28927.25',10,a) for a in (45,90,135)],[F('29062'),F('29196.75'),F('29331.5')])
    def test_shared_direction_alias(self):self.assertEqual(shared_directions(6,144),6)
if __name__=='__main__':unittest.main()
