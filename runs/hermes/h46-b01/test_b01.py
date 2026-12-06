import unittest
from fractions import Fraction as F
import pandas as pd
from b01 import displacement, summarize, snapshot, paired, sample
class TestB01(unittest.TestCase):
    def test_scale(self):
        self.assertEqual(displacement(100,200,103,204),F(1,100))
        self.assertEqual(displacement(1000,400,1030,408),F(1,100))
    def test_equal_returns(self):
        self.assertEqual(displacement(100,200,103,206),0)
    def test_cancel(self):
        self.assertEqual(summarize([F(2),F(-1),F(-1)]),( -1,0,F(1)))
    def test_disagreement(self):
        self.assertEqual(summarize([F(2),F(2),F(-1)]),(-1,1,F(2,5)))
    def test_flat(self):
        self.assertEqual(summarize([F(0),F(0)]),(0,0,F(0)))
    def test_strict_stale(self):
        t=pd.Timestamp('2026-11-09T14:30:00Z')
        s=pd.Series([1,2,99],index=[t-pd.Timedelta(seconds=3),t-pd.Timedelta(seconds=2),t])
        self.assertEqual(snapshot(s,t)[0],2)
        self.assertIsNone(snapshot(s,t-pd.Timedelta(seconds=4)))
        self.assertIsNone(snapshot(s,t+pd.Timedelta(seconds=3)))
    def test_skew(self):
        t=pd.Timestamp('2026-11-09T14:30:00Z')
        a=pd.Series([1],index=[t-pd.Timedelta(seconds=2)])
        b=pd.Series([2],index=[t-pd.Timedelta(seconds=1)])
        self.assertEqual(paired(a,b,t),(F(1),F(2)))
        self.assertIsNone(paired(a,b,t,max_skew_ns=500_000_000))
    def test_missing_grid(self):
        t=pd.Timestamp('2026-11-09T14:30:00Z')
        a=pd.Series([100,101],index=[t-pd.Timedelta(seconds=1),t+pd.Timedelta(seconds=29)])
        b=pd.Series([100,100],index=a.index)
        self.assertEqual(sample(a,b,t,30,30),[F(1,100)])
        self.assertIsNone(sample(a,b,t,30,60))
if __name__=='__main__':unittest.main()
