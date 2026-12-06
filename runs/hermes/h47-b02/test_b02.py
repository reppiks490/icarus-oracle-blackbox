import unittest
from fractions import Fraction as F
from b02 import bounds, classify, aggregate, order_metrics, possible_signs
class TestB02(unittest.TestCase):
    def test_exact_zero_radius(self):
        self.assertEqual(bounds(100,200,101,202,0),(F(0),F(0)))
    def test_tick_bounds(self):
        lo,hi=bounds(100,200,101,202,F(1,4))
        self.assertLess(lo,0);self.assertGreater(hi,0)
        for a in [-1,1]:
            for b in [-1,1]:
                for c in [-1,1]:
                    for d in [-1,1]:
                        v=(F(101)+F(c,4))/(F(100)+F(a,4))-(F(202)+F(d,4))/(F(200)+F(b,4))
                        self.assertTrue(lo<=v<=hi)
    def test_strict_sign(self):
        self.assertEqual(classify((0,1)),0)
        self.assertEqual(classify((1,2)),1)
        self.assertEqual(classify((-2,-1)),-1)
    def test_missing(self):
        self.assertEqual(aggregate([(F(2),F(3)),None],F(1)),(F(1),F(4)))
        self.assertEqual(aggregate([None,None],F(1)),(F(-2),F(2)))
    def test_missing_monotonic(self):
        a=aggregate([(F(2),F(3)),None],F(1))
        b=aggregate([(F(2),F(3)),None],F(2))
        self.assertTrue(b[0]<=a[0]<=a[1]<=b[1])
    def test_order_alias(self):
        a=[1,1,-1,-1,1];b=[1,-1,1,-1,1]
        x,y=order_metrics(a),order_metrics(b)
        self.assertEqual(x[:3],y[:3]);self.assertNotEqual(x[3:],y[3:])
    def test_zero_sign_skip(self):
        self.assertEqual(order_metrics([1,0,-1,0,1])[3],2)
    def test_possible_signs(self):
        self.assertEqual(possible_signs((-1,0)),{-1,0})
        self.assertEqual(possible_signs((0,0)),{0})
    def test_nonpositive(self):
        with self.assertRaises(ValueError):bounds(F(1,4),200,100,200,F(1,4))
if __name__=='__main__':unittest.main()
