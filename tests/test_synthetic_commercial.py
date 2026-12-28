import json
import unittest
from decimal import Decimal
from pathlib import Path

from maxwell_toolkit.estimator import load_policy
from maxwell_toolkit.synthetic_commercial import EVALUATION_SEEDS, FOLLOWUP_SEEDS, run_synthetic_benchmark

POLICY = load_policy(Path(__file__).resolve().parent.parent / "maxwell_toolkit" / "demo_policy.json")


class SyntheticCommercialTests(unittest.TestCase):
    def test_locked_comparison(self):
        reports = []
        for seed in EVALUATION_SEEDS:
            r = run_synthetic_benchmark(POLICY, seed)
            self.assertEqual(r["mode"], "synthetic_fixture")
            self.assertEqual(len(r["rows"]), 120)
            self.assertEqual(len({row["id"] for row in r["rows"]}), 120)
            for name, s in r["overall"].items():
                self.assertEqual(s["assigned"] + s["unassigned"], 120)
                self.assertEqual(s["on_time"] + s["late"], s["assigned"])
                self.assertGreaterEqual(Decimal(s["simulated_paid_worker_hours"]), 0)
            self.assertEqual(r["overall"]["fixed_four"]["assigned"], 120)
            self.assertGreater(r["common_assigned"]["fixed_four"]["jobs"], 0)
            for row in r["rows"]:
                for name, outcome in row["outcomes"].items():
                    if outcome is not None:
                        self.assertTrue(2 <= outcome["crew"] <= 8)
                        self.assertEqual(outcome["met_deadline"], Decimal(outcome["actual_hours"]) <= Decimal(row["deadline_hours"]))
            reports.append({k: v for k, v in r.items() if k != "rows"})
        print("MAXWELL_SYNTHETIC_SCREEN", json.dumps(reports, sort_keys=True))

    def test_reproducibility_and_input_bounds(self):
        self.assertEqual(run_synthetic_benchmark(POLICY, 10, 12), run_synthetic_benchmark(POLICY, 10, 12))
        self.assertNotEqual(run_synthetic_benchmark(POLICY, 10, 12)["rows"], run_synthetic_benchmark(POLICY, 11, 12)["rows"])
        for seed, jobs in ((-1, 1), (True, 1), (1, 0), (1, 1201)):
            with self.assertRaises(ValueError):
                run_synthetic_benchmark(POLICY, seed, jobs)


    def test_full_coverage_guarded_fallback_on_fresh_seeds(self):
        results = []
        for seed in FOLLOWUP_SEEDS:
            r = run_synthetic_benchmark(POLICY, seed, include_fallback=True)
            fixed, candidate = (r["overall"][n] for n in ("fixed_four", "guarded_fallback"))
            self.assertEqual(candidate["assigned"], 120)
            self.assertEqual(candidate["unassigned"], 0)
            for row in r["rows"]:
                o = row["outcomes"]
                self.assertEqual(o["guarded_fallback"], o["guarded"] if o["guarded"] is not None else o["fixed_four"])
            eligible = (candidate["on_time"] >= fixed["on_time"] and
                        Decimal(candidate["simulated_paid_worker_hours"]) <= Decimal(fixed["simulated_paid_worker_hours"]))
            results.append({"seed": seed, "fixed": fixed, "guarded": r["overall"]["guarded"],
                            "candidate": candidate, "eligible": eligible})
        print("MAXWELL_FALLBACK_SCREEN", json.dumps({"rows": results,
              "decision": "candidate_for_synthetic_review" if all(r["eligible"] for r in results) else "retain_fixed_baseline"}, sort_keys=True))
