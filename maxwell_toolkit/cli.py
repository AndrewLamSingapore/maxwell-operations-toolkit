"""Interactive and scriptable terminal interface for the estimator."""

from __future__ import annotations

import argparse
import json
import sys
from importlib.resources import files
from pathlib import Path

from .estimator import QuoteRequest, QuoteValidationError, estimate_quote, load_policy


DEMO_POLICY = files("maxwell_toolkit").joinpath("demo_policy.json")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Maxwell Operations Toolkit — illustrative container quote estimator")
    parser.add_argument("--operation", choices=("stuff", "unstuff"))
    parser.add_argument("--size", choices=("20ft", "40ft"))
    parser.add_argument("--cartons")
    parser.add_argument("--skus")
    parser.add_argument("--crew")
    parser.add_argument("--special-handling", action="store_true")
    parser.add_argument("--policy", type=Path, default=DEMO_POLICY, help="Path to operator-controlled JSON policy; default is DEMO ONLY")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable result")
    return parser


def _ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt) as exc:
        raise QuoteValidationError("Input cancelled.") from exc


def _ask_handling() -> bool:
    answer = _ask("Special handling? (yes/no): ").lower()
    if answer in {"yes", "y"}:
        return True
    if answer in {"no", "n"}:
        return False
    raise QuoteValidationError("Special handling must be answered 'yes' or 'no'.")


def _interactive_request() -> QuoteRequest:
    print("Maxwell Operations Toolkit — learning prototype (not a commercial quotation)")
    return QuoteRequest(
        operation=_ask("Operation (stuff/unstuff): ").lower(),
        container_size=_ask("Container size (20ft/40ft): ").lower(),
        cartons=_ask("Carton count: "),
        skus=_ask("SKU count: "),
        crew_size=_ask("Crew size: "),
        special_handling=_ask_handling(),
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    parameters = (args.operation, args.size, args.cartons, args.skus, args.crew)
    if (args.json or args.special_handling or any(value is not None for value in parameters)) and not all(value is not None for value in parameters):
        parser.error("Provide all five inputs: --operation, --size, --cartons, --skus, and --crew.")

    try:
        request = (
            QuoteRequest(args.operation, args.size, args.cartons, args.skus, args.crew, args.special_handling)
            if all(value is not None for value in parameters)
            else _interactive_request()
        )
        estimate = estimate_quote(request, load_policy(args.policy))
    except QuoteValidationError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(estimate.as_dict(), indent=2))
    else:
        print("\nILLUSTRATIVE ESTIMATE — NOT A CUSTOMER QUOTATION")
        print(f"Job: {request.operation} / {request.container_size} / {request.cartons} cartons / {request.skus} SKUs")
        print(f"Crew: {request.crew_size} | Special handling: {'yes' if request.special_handling else 'no'}")
        print(f"Planned hours per worker: {estimate.planned_hours_per_worker}")
        print(f"Billable worker hours: {estimate.billable_worker_hours}")
        print(f"Labour cost: SGD {estimate.labour_cost_sgd:.2f}")
        print(f"Mobilisation: SGD {estimate.mobilisation_fee_sgd:.2f}")
        print(f"Markup: SGD {estimate.markup_sgd:.2f}")
        print(f"Preliminary total: SGD {estimate.estimated_total_sgd:.2f} (excludes GST and other charges)")
        print("Bundled demonstration policy used." if args.policy == DEMO_POLICY else "Operator-supplied policy used; rates are not independently verified.")
        print("Operator review required before any quotation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

