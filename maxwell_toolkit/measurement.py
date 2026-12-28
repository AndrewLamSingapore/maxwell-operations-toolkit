"""Offline holdout evaluator for the teaching estimator, not operational approval."""
import argparse
import csv
import hashlib
import io
import json
import re
from decimal import Decimal, Context, localcontext
from pathlib import Path

from . import estimator

FIELDS = ("job_token", "operation", "container_size", "cartons", "skus",
          "crew_size", "special_handling", "actual_worker_hours", "actual_elapsed_hours")
MAX_BYTES = 1024 * 1024
MAX_ROWS = 5000


def bounded_read(path, limit=MAX_BYTES):
    with Path(path).open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Input exceeds size bound")
    return raw


def whole(value, maximum):
    if not re.fullmatch(r"[1-9][0-9]{0,5}", value) or int(value) > maximum:
        raise ValueError("Expected bounded positive whole number")
    return int(value)


def hours(value, maximum):
    if not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,3})?", value):
        raise ValueError("Expected decimal hours, at most three decimal places")
    result = Decimal(value)
    if not 0 < result <= maximum:
        raise ValueError("Measured hours outside bounds")
    return result


def metrics(errors):
    count = len(errors)
    return {"count": count,
            "mean_absolute_error_hours": str((sum(map(abs, errors)) / count).quantize(Decimal("0.001"))),
            "mean_signed_error_hours": str((sum(errors) / count).quantize(Decimal("0.001")))}


def evaluate(raw, policy):
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
        raise ValueError("Bounded CSV bytes required")
    tokens = set()
    worker_errors, elapsed_errors = [], []
    with localcontext(Context(prec=28)):
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected holdout columns")
        for index, row in enumerate(reader, 1):
            if index > MAX_ROWS:
                raise ValueError("Holdout exceeds row bound")
            try:
                if set(row) != set(FIELDS) or any(v is None for v in row.values()):
                    raise ValueError("Incomplete or extra fields")
                token = row["job_token"]
                if not re.fullmatch(r"[0-9a-f]{16}", token) or token in tokens:
                    raise ValueError("Invalid or repeated local job token")
                if row["special_handling"] not in ("true", "false"):
                    raise ValueError("Invalid handling flag")
                request = estimator.QuoteRequest(
                    row["operation"], row["container_size"], whole(row["cartons"], 100000),
                    whole(row["skus"], 1000), whole(row["crew_size"], 64),
                    row["special_handling"] == "true")
                actual_worker = hours(row["actual_worker_hours"], 10752)
                actual_elapsed = hours(row["actual_elapsed_hours"], 168)
                if actual_worker > actual_elapsed * request.crew_size:
                    raise ValueError("Worker-hours exceed fixed crew duration")
                prediction = estimator.estimate_quote(request, policy)
                worker_errors.append(prediction.estimated_worker_hours - actual_worker)
                elapsed_errors.append(prediction.planned_hours_per_worker - actual_elapsed)
                tokens.add(token)
            except (ValueError, ArithmeticError):
                raise ValueError(f"Invalid holdout row {index}") from None
        if not worker_errors:
            raise ValueError("No complete holdout jobs")
        return {"status": "LOCAL_DESCRIPTIVE_MEASUREMENT_ONLY",
                "worker_hours": metrics(worker_errors), "planned_elapsed_hours": metrics(elapsed_errors),
                "signed_error_definition": "predicted_minus_observed",
                "operational_acceptance": False, "commercial_acceptance": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("holdout", type=Path)
    parser.add_argument("--estimator-sha256", required=True)
    parser.add_argument("--policy-sha256", required=True)
    args = parser.parse_args()
    source = Path(estimator.__file__)
    policy_path = Path(__file__).resolve().parents[1] / "maxwell_toolkit" / "demo_policy.json"
    try:
        source_digest = hashlib.sha256(bounded_read(source)).hexdigest()
        policy_raw = bounded_read(policy_path, 16384)
        policy_digest = hashlib.sha256(policy_raw).hexdigest()
        if (source_digest != args.estimator_sha256 or policy_digest != args.policy_sha256):
            raise ValueError("Frozen baseline digest mismatch")
        policy = estimator.EstimatorPolicy.from_mapping(json.loads(policy_raw))
        result = evaluate(bounded_read(args.holdout), policy)
    except (ValueError, OSError, UnicodeError, csv.Error, ArithmeticError):
        parser.exit(2, "Measurement rejected: check input schema, bounds and frozen baseline.\n")
    result.update({"estimator_sha256": source_digest, "policy_sha256": policy_digest})
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
