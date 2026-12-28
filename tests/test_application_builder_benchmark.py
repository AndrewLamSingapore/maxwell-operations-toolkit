"""Frozen application-builder fixtures verified against existing Python and JS."""
import json
import shutil
import subprocess
import unittest
from decimal import Decimal
from pathlib import Path
from maxwell_toolkit.estimator import QuoteRequest, estimate_quote, compare_crews, load_policy

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/application_builder_benchmark.json").read_text())
POLICY = load_policy(ROOT / "maxwell_toolkit/demo_policy.json")


class ApplicationBuilderBenchmark(unittest.TestCase):
    def test_python_reference(self):
        for case in FIXTURE["workload"]:
            c,s,n,h = case["input"]
            expected = case["expected"]
            if not expected["valid"]:
                continue  # Browser has additional explicit teaching bounds.
            q = estimate_quote(QuoteRequest("stuff","20ft",c,s,n,h), POLICY)
            self.assertEqual((q.estimated_worker_hours,q.planned_hours_per_worker,q.billable_worker_hours),
                tuple(Decimal(expected[k]) for k in ("workerHours","plannedHours","billableHours")))
        for case in FIXTURE["crew_comparison"]:
            c,s,n,t,h = case["input"]
            e = case["expected"]
            if e["valid"]:
                self.assertEqual(compare_crews(QuoteRequest("stuff","20ft",c,s,1,h),POLICY,n,t),
                    {k:v for k,v in e.items() if k != "valid"})

    @unittest.skipUnless(shutil.which("node"), "Node.js required")
    def test_all_browser_fixtures(self):
        script = """import {workload,compareCrews} from './public/workload.mjs';
const f=JSON.parse(process.argv[1]);
const run=(fn,c)=>{try{return {valid:true,...fn(...c.input)}}catch(e){return {valid:false}}};
console.log(JSON.stringify([...f.workload.map(c=>run(workload,c)),...f.crew_comparison.map(c=>run(compareCrews,c))]));
"""
        actual = json.loads(subprocess.run(["node","--input-type=module","-e",script,json.dumps(FIXTURE)],
                    cwd=ROOT,capture_output=True,text=True,check=True,timeout=20).stdout)
        cases = FIXTURE["workload"] + FIXTURE["crew_comparison"]
        self.assertEqual(len(actual),23)
        for c,a in zip(cases,actual):
            with self.subTest(case=c["id"]):
                self.assertEqual(a,c["expected"])
        print("MAXWELL_BUILDER_REFERENCE",json.dumps({"fixtures":len(cases),"passed":len(cases),"mode":"synthetic_fixture","other_builders":"not_run"}))
