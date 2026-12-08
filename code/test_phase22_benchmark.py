import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fractions import Fraction as F
from phase22_benchmark import predictions,evaluate,load,TARGETS
class BenchmarkTests(unittest.TestCase):
    def test_fixed_models(self):
        p=predictions((110,90),(120,95));self.assertEqual(p['ON'],(F(120),F(95)));self.assertEqual(p['PRIOR'],(F(110),F(90)));self.assertEqual(p['ENVELOPE'],(F(120),F(90)));self.assertEqual(p['PRIOR_GANN45'],(F('115.25'),F('85.25')))
    def test_all_registered_targets(self):
        out=evaluate(load());self.assertEqual(out['scored_dates'],list(TARGETS));self.assertEqual(out['missing_dates'],[])
    def test_missing_prior_does_not_substitute(self):
        rows=load();del rows['2026-09-21'];out=evaluate(rows);self.assertIn('2026-09-22',out['missing_dates']);self.assertEqual(len(out['scored_dates']),7)
    def test_no_outcome_in_prediction(self):
        rows=load();a=evaluate(rows)['details'][0]['predictions'];rows['2026-09-22']['rth_high']=F(99999);b=evaluate(rows)['details'][0]['predictions'];self.assertEqual(a,b)
    def test_noncanonical_date_is_rejected(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sessions.csv'
            path.write_text('date,overnight_high,overnight_low,rth_high,rth_low\n'
                            '20260922,120,95,125,92\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'canonical session date'):
                load(path)

    def test_exact_count(self):self.assertTrue(all(v['combined']['n']==16 for v in evaluate(load())['summary'].values()))
if __name__=='__main__':unittest.main()
