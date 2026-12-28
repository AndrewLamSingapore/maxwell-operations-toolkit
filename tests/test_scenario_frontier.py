import json
import unittest
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from maxwell_toolkit.estimator import QuoteRequest, QuoteValidationError, load_policy
from maxwell_toolkit.scenario_frontier import scenario_frontier

POLICY = load_policy(Path(__file__).resolve().parents[1] / "maxwell_toolkit/demo_policy.json")


class ScenarioFrontierTests(unittest.TestCase):
    def setUp(self):
        self.request = QuoteRequest("unstuff", "40ft", 800, 20, 4)
        self.scenarios = {"nominal": POLICY, "slow": replace(
            POLICY, cartons_per_worker_hour=POLICY.cartons_per_worker_hour / 2)}

    def test_frontier_matches_exhaustive_comparison(self):
        result = scenario_frontier(self.request, self.scenarios, 12, 8)
        feasible = [r for r in result["rows"] if not r["missed_scenarios"]]
        self.assertTrue(feasible)
        def point(r):
            return tuple(Decimal(r[k]) for k in
                         ("worst_duration_hours", "worst_billable_worker_hours"))
        expected = []
        for row in feasible:
            x, y = point(row)
            if not any(a <= x and b <= y and (a < x or b < y)
                       for a, b in map(point, feasible)):
                expected.append(row["crew"])
        self.assertEqual(result["frontier_crews"], expected)
        self.assertTrue(expected)
        json.dumps(result)

    def test_misses_and_empty_frontier(self):
        result = scenario_frontier(self.request, self.scenarios, 1, "0.5")
        self.assertEqual(result["frontier_crews"], [])
        self.assertEqual(result["rows"][0]["missed_scenarios"], ["nominal", "slow"])

    def test_worst_case_and_baseline_trace(self):
        result = scenario_frontier(self.request, self.scenarios, 8, 8)
        for row in result["rows"]:
            self.assertEqual(Decimal(row["worst_duration_hours"]),
                             max(Decimal(r["plannedHours"]) for r in row["scenarios"].values()))
            self.assertEqual(Decimal(row["worst_billable_worker_hours"]),
                             max(Decimal(r["billableHours"]) for r in row["scenarios"].values()))
        self.assertEqual(result["baseline_crew"], 4)
        self.assertEqual(result["baseline_scenarios"]["slow"]["crew_size"], 4)

    def test_invalid_inputs(self):
        for scenarios, maximum, target in [
            ({}, 4, 4), ({"": POLICY}, 4, 4), ({"x": None}, 4, 4),
            ({str(i): POLICY for i in range(17)}, 4, 4),
            (self.scenarios, True, 4), (self.scenarios, 65, 4),
            (self.scenarios, 4, "4.25")]:
            with self.subTest(maximum=maximum, target=target), self.assertRaises(QuoteValidationError):
                scenario_frontier(self.request, scenarios, maximum, target)


if __name__ == "__main__":
    unittest.main()
