import unittest
from fractions import Fraction as F
from phase22 import (Anchor, choose_anchor, angular_linear, inverse_linear, mirrored_level, classic_pivot, peer_value, adverse_points, audit)
class Phase22Tests(unittest.TestCase):
    def a(self,price=100,observed=10,available=11,kind='swing_low',contract='NQU26',source='x'):
        return Anchor(contract,kind,F(price),observed,available,source)
    def test_exact_september_zero(self):self.assertEqual(inverse_linear(29062,F('29196.75')),F('28927.25'))
    def test_exact_september_third(self):self.assertEqual(angular_linear('28927.25','134.75',135),F('29331.50'))
    def test_non_multiple_angle(self):self.assertEqual(angular_linear(100,12,22.5),106)
    def test_reject_future_availability(self):self.assertIsNone(choose_anchor([self.a(available=21)],20,'NQU26','swing_low',20))
    def test_wrong_contract_and_kind(self):self.assertIsNone(choose_anchor([self.a(contract='NQZ26'),self.a(kind='swing_high')],20,'NQU26','swing_low',20))
    def test_expired_anchor(self):self.assertIsNone(choose_anchor([self.a()],20,'NQU26','swing_low',9))
    def test_latest_eligible(self):self.assertEqual(choose_anchor([self.a(),self.a(101,12,13),self.a(102,15,21)],20,'NQU26','swing_low',20).price,101)
    def test_conflicting_same_event_abstains(self):self.assertIsNone(choose_anchor([self.a(),self.a(101,source='y')],20,'NQU26','swing_low',20))
    def test_invalid_chronology(self):
        with self.assertRaises(ValueError):self.a(available=9)
    def test_open_symmetry(self):self.assertEqual(mirrored_level('30794.5','30705.75'),F('30883.25'))
    def test_classic_pivot(self):self.assertEqual(classic_pivot(120,90,105),(F(105),F(120),F(90)))
    def test_peer_value(self):self.assertEqual(peer_value(100,{'ES':(100,101),'YM':(100,102),'RTY':(100,103)}),102)
    def test_peer_missing(self):
        with self.assertRaises(ValueError):peer_value(100,{'ES':(100,101),'YM':(100,102)})
    def test_adverse_short(self):self.assertEqual(adverse_points('short',27912,['27997.5',27800]),F('85.5'))
    def test_adverse_long(self):self.assertEqual(adverse_points('long',100,[98,110]),2)
    def test_audit_scope(self):self.assertEqual(audit()['status'],'retrospective_reconstruction_not_forecast')
    def test_scale_comparison(self):self.assertEqual(audit()['september']['scale_comparison']['2.5']['max_error'],0.5)
if __name__=='__main__':unittest.main()
