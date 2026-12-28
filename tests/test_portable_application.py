import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from scripts.build_portable import FILES, build

ROOT = Path(__file__).resolve().parents[1]
ARGS = ["--operation", "unstuff", "--size", "40ft", "--cartons", "800",
        "--skus", "20", "--crew", "4", "--json"]


class PortableApplicationTests(unittest.TestCase):
    def test_package_reproducibility_and_isolated_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            first, second = folder / "one.pyz", folder / "two.pyz"
            receipt = build(first)
            build(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            self.assertEqual(receipt["sha256"], hashlib.sha256(first.read_bytes()).hexdigest())
            with zipfile.ZipFile(first) as archive:
                self.assertEqual(set(archive.namelist()), set(FILES) | {"__main__.py"})
                self.assertIsNone(archive.testzip())
                self.assertEqual(archive.read("maxwell_toolkit/demo_policy.json"),
                                 (ROOT / "maxwell_toolkit/demo_policy.json").read_bytes())
            # Run without site-packages, user environment or source checkout
            # on the module search path. No install or pip invocation.
            source = subprocess.run([sys.executable, "-S", "-m", "maxwell_toolkit", *ARGS],
                                    cwd=ROOT, capture_output=True, text=True, check=True, timeout=20)
            portable = subprocess.run([sys.executable, "-I", "-S", str(first), *ARGS],
                                      cwd=folder, capture_output=True, text=True, check=True, timeout=20)
            self.assertEqual(json.loads(source.stdout), json.loads(portable.stdout))
            self.assertEqual(json.loads(portable.stdout)["status"], "illustrative_non_binding_estimate")
            bad = subprocess.run([sys.executable, "-I", "-S", str(first), *ARGS[:-7],
                                  "--cartons", "bad", "--skus", "20", "--crew", "4", "--json"],
                                 cwd=folder, capture_output=True, text=True, timeout=20)
            self.assertEqual(bad.returncode, 2)
            self.assertIn("Input error:", bad.stderr)
            with self.assertRaises(FileExistsError):
                build(first)


if __name__ == "__main__":
    unittest.main()
