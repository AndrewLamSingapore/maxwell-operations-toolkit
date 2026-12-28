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
        policy = load_policy(ROOT / "maxwell_toolkit" / "demo_policy.json")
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
        policy = load_policy(ROOT / "maxwell_toolkit" / "demo_policy.json")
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


    def test_chinese_interface_copy_and_shared_calculation(self):
        script = """import {workload,compareCrews,workloadCopy} from './public/workload.mjs';
const en=workloadCopy('en'),zh=workloadCopy('zh-CN'),v=workload(800,20,4);
let message;
try {workload(1,2,4)} catch(e) {message=zh.error(e)}
console.log(JSON.stringify({en:en.result(v),zh:zh.result(v),error:message,
status:zh.status(true),none:zh.comparison(null),recommended:zh.comparison(compareCrews(800,20,8,4).recommendedCrew)}));
"""
        row=json.loads(subprocess.run(["node","--input-type=module","-e",script],cwd=ROOT,capture_output=True,text=True,check=True,timeout=20).stdout)
        self.assertIn("14.350",row["en"])
        self.assertIn("14.350",row["zh"])
        self.assertIn("预计总工时",row["zh"])
        self.assertIn("不得超过",row["error"])
        self.assertEqual(row["status"],"满足目标")
        self.assertIn("均无法满足",row["none"])
        self.assertIn("方案",row["recommended"])
        page=(ROOT/"public"/"workload-zh.html").read_text(encoding="utf-8")
        self.assertIn('lang="zh-CN"',page)
        self.assertIn('src="./workload.mjs"',page)
        self.assertIn('href="./workload.html"',page)
        self.assertIn('aria-live="polite"',page)


    def test_workload_stays_visible_when_comparison_input_is_invalid(self):
        script = """import assert from 'node:assert/strict';
for (const lang of ['en', 'zh-CN']) {
  const nodes = { result: {textContent:''}, comparison: {textContent:''},
    tbody: {children:[], replaceChildren(){this.children=[];}, append(child){this.children.push(child);}} };
  const fields = {cartons:{value:'800'},skus:{value:'20'},crew:{value:'4'},special:{checked:false},maximum:{value:'8'},target:{value:'4'}};
  const events = {};
  const form = {elements:fields,addEventListener(type,fn){events[type]=fn;}};
  globalThis.document = {
    documentElement:{lang},
    querySelector(id){return {'#workload-form':form,'#workload-result':nodes.result,'#crew-comparison':nodes.comparison,'#crew-rows':nodes.tbody}[id];},
    createElement(){return {textContent:'',children:[],append(child){this.children.push(child);}};}
  };
  const {workloadCopy,workload} = await import('./public/workload.mjs?lang='+lang);
  const copy = workloadCopy(lang);
  const valid = copy.result(workload(800,20,4));
  assert.equal(nodes.result.textContent,valid);
  assert.equal(nodes.tbody.children.length,8);
  fields.target.value = '';
  events.input();
  assert.equal(nodes.result.textContent,valid);
  assert.equal(nodes.tbody.children.length,0);
  assert.match(nodes.comparison.textContent,lang==='en'?/Target must be/:/目标时长/);
  fields.target.value='4';
  events.input();
  assert.equal(nodes.tbody.children.length,8);
  fields.cartons.value='';
  events.input();
  assert.notEqual(nodes.result.textContent,valid);
  assert.equal(nodes.comparison.textContent,copy.unavailable);
  assert.equal(nodes.tbody.children.length,0);
}
delete globalThis.document;
"""
        subprocess.run(["node", "--input-type=module", "-e", script],
                       cwd=ROOT, capture_output=True, text=True, check=True, timeout=20)
