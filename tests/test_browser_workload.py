"""Compare the standalone browser workload with the owning Python estimator."""
import json
import shutil
import subprocess
import unittest
from decimal import Decimal
from pathlib import Path

from maxwell_toolkit.estimator import QuoteRequest, estimate_quote, load_policy

ROOT = Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which("node"), "Node.js required for browser parity test")
class BrowserWorkloadParity(unittest.TestCase):
    def test_browser_policy_parity(self):
        policy = load_policy(ROOT / "config" / "demo_policy.json")
        cases = [[c, s, n, special] for c, s in [(1,1),(70,1),(200,5),(800,20),(10000,100),(1000000,1000000)] for n in [1,3,4,20] for special in [False,True]]
        script = """import {workload} from './public/workload.mjs';
const cases=JSON.parse(process.argv[1]);
console.log(JSON.stringify(cases.map(c=>workload(...c))));
"""
        result = subprocess.run(["node", "--input-type=module", "-e", script, json.dumps(cases)], cwd=ROOT, capture_output=True, text=True, check=True, timeout=20)
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual), len(cases))
        for (c,s,n,special), row in zip(cases, actual):
            with self.subTest(case=(c,s,n,special)):
                expected = estimate_quote(QuoteRequest("stuff","20ft",c,s,n,special), policy)
                self.assertEqual(Decimal(row["workerHours"]), expected.estimated_worker_hours)
                self.assertEqual(Decimal(row["plannedHours"]), expected.planned_hours_per_worker)
                self.assertEqual(Decimal(row["billableHours"]), expected.billable_worker_hours)


    def test_crew_comparison_python_browser_parity(self):
        from maxwell_toolkit.estimator import compare_crews
        policy = load_policy(ROOT / "config" / "demo_policy.json")
        cases = [[c, s, n, target, special] for c, s in [(1, 1), (70, 1), (800, 20), (1000000, 1000000)] for n in [1, 8, 64] for target in ["0.5", "4", "168"] for special in [False, True]]
        script = """import {compareCrews} from './public/workload.mjs';
const cases=JSON.parse(process.argv[1]);
console.log(JSON.stringify(cases.map(c=>compareCrews(...c))));
"""
        actual = json.loads(subprocess.run(["node", "--input-type=module", "-e", script, json.dumps(cases)], cwd=ROOT, capture_output=True, text=True, check=True, timeout=20).stdout)
        for (c, s, n, target, special), observed in zip(cases, actual):
            with self.subTest(case=(c, s, n, target, special)):
                expected = compare_crews(QuoteRequest("stuff", "20ft", c, s, 1, special), policy, n, target)
                self.assertEqual(observed["recommendedCrew"], expected["recommendedCrew"])
                self.assertEqual(len(observed["rows"]), len(expected["rows"]))
                for a, e in zip(observed["rows"], expected["rows"]):
                    self.assertEqual((a["crew"], Decimal(a["plannedHours"]), Decimal(a["billableHours"]), a["meetsTarget"]), (e["crew"], Decimal(e["plannedHours"]), Decimal(e["billableHours"]), e["meetsTarget"]))
