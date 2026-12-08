import json
import unittest

from phase22_benchmark import MODELS, TARGETS, load
from phase22_dashboard import benchmark_summary


class DashboardSummaryTests(unittest.TestCase):
    def test_frozen_population_and_known_results(self):
        receipt = benchmark_summary(load())
        self.assertEqual(receipt["target_dates"], list(TARGETS))
        self.assertEqual(receipt["scored_dates"], list(TARGETS))
        self.assertEqual(receipt["missing_dates"], [])
        self.assertEqual(set(receipt["policies"]), set(MODELS))
        self.assertEqual(receipt["policies"]["ON"]["combined"]["mae"], 107.46875)
        for policy in receipt["policies"].values():
            self.assertEqual(policy["combined"]["n"], 16)
            self.assertEqual(policy["combined"]["within_4_points"], 0)
        self.assertFalse(receipt["forecast_issue_time_authenticated"])
        self.assertFalse(receipt["execution_authorized"])
        self.assertNotIn("predictions", json.dumps(receipt))
        self.assertNotIn("rth_high", json.dumps(receipt))

    def test_missing_input_keeps_original_opportunities(self):
        rows = load()
        del rows["2026-09-21"]
        summary = benchmark_summary(rows)
        self.assertEqual(len(summary["target_dates"]), 8)
        self.assertEqual(summary["missing_dates"], ["2026-09-22"])
        self.assertEqual(len(summary["scored_dates"]), 7)
        self.assertEqual(summary["policies"]["PRIOR"]["combined"]["n"], 14)

    def test_empty_input_never_reports_zero_error(self):
        summary = benchmark_summary({})
        self.assertEqual(summary["missing_dates"], list(TARGETS))
        self.assertEqual(summary["scored_dates"], [])
        for policy in summary["policies"].values():
            for side in ("high", "low", "combined"):
                self.assertIsNone(policy[side]["mae"])
                self.assertEqual(policy[side]["n"], 0)
