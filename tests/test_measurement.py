import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maxwell_toolkit import estimator, measurement

ROOT = Path(__file__).resolve().parents[1]
HEADER = ",".join(measurement.FIELDS) + "\n"
FIRST = "0000000000000001,unstuff,40ft,800,20,4,true,16,4\n"
SECOND = "0000000000000002,stuff,20ft,200,5,3,false,4,2\n"


class MeasurementTests(unittest.TestCase):
    def setUp(self):
        self.policy = estimator.load_policy(ROOT / "maxwell_toolkit/demo_policy.json")

    def test_known_synthetic_metrics(self):
        result = measurement.evaluate((HEADER + FIRST + SECOND).encode(), self.policy)
        self.assertEqual(result["worker_hours"], {"count": 2,
            "mean_absolute_error_hours": "1.014", "mean_signed_error_hours": "0.736"})
        self.assertEqual(result["planned_elapsed_hours"], {"count": 2,
            "mean_absolute_error_hours": "0.500", "mean_signed_error_hours": "0.000"})
        self.assertFalse(result["commercial_acceptance"])
        self.assertNotIn("job_token", json.dumps(result))

    def test_rejects_invalid_batches(self):
        for raw in (HEADER, HEADER + FIRST + FIRST,
                    HEADER + FIRST.replace(",16,4", ",17,4"),
                    HEADER + FIRST.replace(",800,20,", ",1,20,"),
                    HEADER + FIRST.replace(",true,", ",yes,"),
                    HEADER + FIRST.replace(",16,4", ",NaN,4"),
                    HEADER.rstrip() + ",customer\n" + FIRST.rstrip() + ",x\n",
                    HEADER + FIRST.rstrip() + ",extra\n"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                measurement.evaluate(raw.encode(), self.policy)

    def test_cli_checks_frozen_digests(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "synthetic.csv"
            p.write_text(HEADER + FIRST, encoding="utf-8")
            source = hashlib.sha256(Path(estimator.__file__).read_bytes()).hexdigest()
            policy = hashlib.sha256((ROOT / "maxwell_toolkit/demo_policy.json").read_bytes()).hexdigest()
            cmd = [sys.executable, "-S", "-m", "maxwell_toolkit.measurement", str(p),
                   "--estimator-sha256", source, "--policy-sha256", policy]
            valid = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(valid.stdout)["worker_hours"]["count"], 1)
            cmd[-1] = "0" * 64
            invalid = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertEqual(invalid.stdout, "")


if __name__ == "__main__":
    unittest.main()
