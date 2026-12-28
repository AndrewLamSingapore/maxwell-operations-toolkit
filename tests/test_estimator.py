"""Unit and command-line tests. No real customer data."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal, ROUND_DOWN, localcontext
from pathlib import Path

from maxwell_toolkit.estimator import (
    EstimatorPolicy,
    QuoteRequest,
    QuoteValidationError,
    estimate_quote,
    load_policy,
)


ROOT = Path(__file__).resolve().parent.parent
POLICY = load_policy(ROOT / "maxwell_toolkit" / "demo_policy.json")


class RequestTests(unittest.TestCase):
    def test_standard_request(self):
        request = QuoteRequest("unstuff", "40ft", 800, 20, 4, True)
        self.assertEqual(request.cartons, 800)

    def test_both_container_sizes(self):
        for size in ("20ft", "40ft"):
            with self.subTest(size=size):
                self.assertEqual(QuoteRequest("stuff", size, 10, 2, 2).container_size, size)

    def test_invalid_operation(self):
        with self.assertRaisesRegex(QuoteValidationError, "Operation"):
            QuoteRequest("move", "20ft", 10, 2, 2)

    def test_invalid_size(self):
        with self.assertRaisesRegex(QuoteValidationError, "Container size"):
            QuoteRequest("stuff", "30ft", 10, 2, 2)

    def test_invalid_numeric_inputs(self):
        for field, data in [
            ("cartons", {"cartons": "abc"}),
            ("cartons", {"cartons": -1}),
            ("cartons", {"cartons": "2.5"}),
            ("cartons", {"cartons": True}),
            ("skus", {"skus": 0}),
            ("crew_size", {"crew_size": ""}),
        ]:
            with self.subTest(data=data), self.assertRaisesRegex(QuoteValidationError, field):
                base = dict(operation="stuff", container_size="20ft", cartons=10, skus=2, crew_size=2)
                base.update(data)
                QuoteRequest(**base)

    def test_sku_limit(self):
        with self.assertRaisesRegex(QuoteValidationError, "SKU count"):
            QuoteRequest("stuff", "20ft", 10, 11, 2)

    def test_handling_must_be_bool(self):
        with self.assertRaisesRegex(QuoteValidationError, "Special handling"):
            QuoteRequest("stuff", "20ft", 10, 2, 2, "yes")


class PolicyTests(unittest.TestCase):
    def test_cli_uses_single_packaged_demo_policy(self):
        from maxwell_toolkit.cli import DEMO_POLICY
        self.assertEqual(DEMO_POLICY, ROOT / "maxwell_toolkit" / "demo_policy.json")
        self.assertFalse((ROOT / "config" / "demo_policy.json").exists())
        self.assertEqual(load_policy(DEMO_POLICY), POLICY)

    def test_load_demo(self):
        self.assertEqual(POLICY.hourly_rate_sgd, Decimal("18.00"))

    def test_mapping_and_constructor_share_numeric_validation(self):
        values = dict(POLICY.__dict__, hourly_rate_sgd="18.00")
        self.assertEqual(EstimatorPolicy.from_mapping(values), EstimatorPolicy(**values))
        for value in (True, "NaN", "1e999", "0", "-1"):
            with self.subTest(value=value):
                invalid = dict(values, hourly_rate_sgd=value)
                for construct in (EstimatorPolicy.from_mapping, lambda fields: EstimatorPolicy(**fields)):
                    with self.assertRaisesRegex(QuoteValidationError, "hourly_rate_sgd"):
                        construct(invalid)

    def test_unknown_policy_field(self):
        values = json.loads((ROOT / "maxwell_toolkit" / "demo_policy.json").read_text())
        values["unknown"] = 1
        with self.assertRaisesRegex(QuoteValidationError, "unexpected"):
            EstimatorPolicy.from_mapping(values)

    def test_missing_policy_field(self):
        values = json.loads((ROOT / "maxwell_toolkit" / "demo_policy.json").read_text())
        del values["hourly_rate_sgd"]
        with self.assertRaisesRegex(QuoteValidationError, "missing"):
            EstimatorPolicy.from_mapping(values)

    def test_rejects_invalid_rates(self):
        values = json.loads((ROOT / "maxwell_toolkit" / "demo_policy.json").read_text())
        for name, bad in (("hourly_rate_sgd", "0"), ("markup_percent", "-1"), ("cartons_per_worker_hour", "NaN")):
            with self.subTest(name=name):
                copy = dict(values)
                copy[name] = bad
                with self.assertRaises(QuoteValidationError):
                    EstimatorPolicy.from_mapping(copy)


class CalculationTests(unittest.TestCase):
    def test_breakdown_is_consistent(self):
        result = estimate_quote(QuoteRequest("unstuff", "40ft", 800, 20, 4, True), POLICY)
        self.assertEqual(result.estimated_total_sgd, result.labour_cost_sgd + result.mobilisation_fee_sgd + result.markup_sgd)
        self.assertGreater(result.estimated_total_sgd, Decimal("0"))
        self.assertEqual(result.planned_hours_per_worker % Decimal("0.5"), Decimal("0"))

    def test_special_handling_increases_hours(self):
        normal = estimate_quote(QuoteRequest("stuff", "20ft", 200, 5, 3, False), POLICY)
        special = estimate_quote(QuoteRequest("stuff", "20ft", 200, 5, 3, True), POLICY)
        # Billing increments can make two different workloads round to the same hours.
        self.assertGreater(special.estimated_worker_hours, normal.estimated_worker_hours)
        self.assertGreaterEqual(special.billable_worker_hours, normal.billable_worker_hours)

    def test_more_cartons_never_reduces_quote(self):
        small = estimate_quote(QuoteRequest("stuff", "20ft", 250, 5, 3), POLICY)
        big = estimate_quote(QuoteRequest("stuff", "20ft", 500, 5, 3), POLICY)
        self.assertGreaterEqual(big.estimated_total_sgd, small.estimated_total_sgd)

    def test_json_structure(self):
        result = estimate_quote(QuoteRequest("stuff", "20ft", 100, 4, 2), POLICY)
        payload = result.as_dict()
        self.assertEqual(payload["status"], "illustrative_non_binding_estimate")
        self.assertEqual(payload["cartons"], 100)
        json.dumps(payload)


class CLITests(unittest.TestCase):
    def run_cli(self, *arguments: str, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "maxwell_toolkit", *arguments],
            cwd=ROOT,
            input=input_text,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )

    def test_cli_json(self):
        result = self.run_cli("--operation", "unstuff", "--size", "40ft", "--cartons", "800", "--skus", "20", "--crew", "4", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["crew_size"], 4)

    def test_cli_json_requires_complete_inputs_without_prompts(self):
        result = self.run_cli("--json", input_text="")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Provide all five", result.stderr)

    def test_special_handling_flag_requires_job_inputs(self):
        result = self.run_cli("--special-handling", input_text="")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Provide all five", result.stderr)

    def test_cli_custom_policy_disclosure(self):
        with tempfile.TemporaryDirectory() as directory:
            policy = Path(directory) / "operator.json"
            policy.write_bytes((ROOT / "maxwell_toolkit" / "demo_policy.json").read_bytes())
            result = self.run_cli("--operation", "stuff", "--size", "20ft", "--cartons", "100", "--skus", "2", "--crew", "2", "--policy", str(policy))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Operator-supplied policy used", result.stdout)
        self.assertNotIn("Bundled demonstration policy used", result.stdout)

    def test_cli_error(self):
        result = self.run_cli("--operation", "stuff", "--size", "20ft", "--cartons", "bad", "--skus", "3", "--crew", "2")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Input error", result.stderr)

    def test_cli_missing_parameters(self):
        result = self.run_cli("--operation", "stuff")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Provide all five", result.stderr)

    def test_interactive_mode(self):
        result = self.run_cli(input_text="stuff\n20ft\n200\n5\n3\nno\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Preliminary total", result.stdout)

    def test_interactive_cancelled(self):
        result = self.run_cli(input_text="")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Input cancelled", result.stderr)

    def test_interactive_invalid_handling(self):
        result = self.run_cli(input_text="stuff\n20ft\n200\n5\n3\nmaybe\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be answered", result.stderr)


class BoundaryTests(unittest.TestCase):
    def test_policy_rejects_duplicate_fields_invalid_utf8_and_size(self):
        for raw in (b'{"hourly_rate_sgd":18,"hourly_rate_sgd":19}', b'\xff', b' ' * 16385, b'[' * 2000):
            with self.subTest(length=len(raw)), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "policy.json"
                path.write_bytes(raw)
                with self.assertRaises(QuoteValidationError):
                    load_policy(path)

    def test_policy_rejects_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(QuoteValidationError, "regular file"):
                load_policy(Path(directory))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFO support")
    def test_cli_rejects_fifo_without_waiting_for_writer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            os.mkfifo(path)
            result = subprocess.run(
                [sys.executable, "-m", "maxwell_toolkit", "--operation", "stuff", "--size", "20ft", "--cartons", "100", "--skus", "2", "--crew", "2", "--policy", str(path), "--json"],
                cwd=ROOT, capture_output=True, text=True, check=False, timeout=5,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertIn("regular file", result.stderr)

    def test_numeric_bounds(self):
        for value in ("1e999999", "1e-999999", "1.2345678901234567890", "9" * 65):
            with self.subTest(value=value):
                values = dict(POLICY.__dict__, hourly_rate_sgd=value)
                with self.assertRaises(QuoteValidationError):
                    EstimatorPolicy.from_mapping(values)
        with self.assertRaises(QuoteValidationError):
            QuoteRequest("stuff", "20ft", "1" * 13, 1, 1)

    def test_context_isolation(self):
        request = QuoteRequest("stuff", "20ft", 200, 5, 3)
        normal = estimate_quote(request, POLICY).as_dict()
        with localcontext() as context:
            context.prec = 3
            context.rounding = ROUND_DOWN
            self.assertEqual(estimate_quote(request, POLICY).as_dict(), normal)

    def test_large_arithmetic_fails_with_validation_error(self):
        policy = EstimatorPolicy.from_mapping(dict(POLICY.__dict__, cartons_per_worker_hour="1e-12", hourly_rate_sgd="1e12"))
        with self.assertRaises(QuoteValidationError):
            estimate_quote(QuoteRequest("stuff", "20ft", 999999999999, 1, 1), policy)


if __name__ == "__main__":
    unittest.main()


class CrewComparisonTests(unittest.TestCase):
    def test_allocation_uses_existing_estimator_and_explains_no_match(self):
        from maxwell_toolkit.estimator import compare_crews
        request = QuoteRequest("stuff", "20ft", 800, 20, 4)
        plan = compare_crews(request, POLICY, 8, "4")
        self.assertEqual(len(plan["rows"]), 8)
        eligible = [row for row in plan["rows"] if row["meetsTarget"]]
        self.assertTrue(eligible)
        self.assertEqual(plan["recommendedCrew"], min(eligible, key=lambda row: (Decimal(row["billableHours"]), row["crew"]))["crew"])
        self.assertIsNone(compare_crews(request, POLICY, 1, "0.5")["recommendedCrew"])
        for maximum, target in [(0, 4), (65, 4), (4, 0), (4, "4.25"), (4, 169)]:
            with self.subTest(maximum=maximum, target=target), self.assertRaises(QuoteValidationError):
                compare_crews(request, POLICY, maximum, target)

    def test_target_validation_is_independent_of_decimal_context(self):
        from decimal import Inexact, Rounded
        from maxwell_toolkit.estimator import compare_crews
        request = QuoteRequest("stuff", "20ft", 800, 20, 4)
        expected = compare_crews(request, POLICY, 8, "168")
        with localcontext() as context:
            context.prec = 1
            context.traps[Inexact] = True
            context.traps[Rounded] = True
            self.assertEqual(compare_crews(request, POLICY, 8, "168"), expected)
            with self.assertRaises(QuoteValidationError):
                compare_crews(request, POLICY, 8, "167.75")
