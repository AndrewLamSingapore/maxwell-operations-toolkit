"""Transparent, non-binding container-labour quotation calculations.

This is a learning prototype. The bundled demo policy is *not* Maxwell's
commercial rate card and no customer or shipment data is stored.
"""

from __future__ import annotations

import json
import os
import stat
from dataclasses import dataclass, replace
from decimal import Context, Decimal, DecimalException, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP, localcontext
from pathlib import Path
from typing import Any, Mapping


MONEY = Decimal("0.01")
MAX_POLICY_BYTES = 16_384
MAX_INPUT_DIGITS = 12
MAX_DECIMAL_TEXT = 64
# Technical prototype bounds, not commercial rate or job capacity limits.
MAX_DECIMAL_DIGITS = 18
MAX_DECIMAL_EXPONENT = 12
SUPPORTED_OPERATIONS = frozenset({"stuff", "unstuff"})
SUPPORTED_SIZES = frozenset({"20ft", "40ft"})


class QuoteValidationError(ValueError):
    """Explain to an operator why an estimate cannot be prepared."""


def _decimal(value: object, field: str) -> Decimal:
    if isinstance(value, bool):
        raise QuoteValidationError(f"{field} must be a finite number.")
    try:
        text = str(value)
        if len(text) > MAX_DECIMAL_TEXT:
            raise ValueError("Numeric input too long")
        result = Decimal(text)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise QuoteValidationError(f"{field} must be a finite number.") from exc
    if not result.is_finite():
        raise QuoteValidationError(f"{field} must be a finite number.")
    if len(result.as_tuple().digits) > MAX_DECIMAL_DIGITS or abs(result.as_tuple().exponent) > MAX_DECIMAL_EXPONENT or abs(result.adjusted()) > MAX_DECIMAL_EXPONENT:
        raise QuoteValidationError(f"{field} exceeds prototype numeric precision or magnitude limits.")
    return result


def _positive_int(value: object, field: str) -> int:
    if isinstance(value, bool):
        raise QuoteValidationError(f"{field} must be a positive whole number.")
    try:
        text = str(value).strip()
        if not text or len(text) > MAX_INPUT_DIGITS or not text.isascii() or not text.isdecimal():
            raise ValueError
        result = int(text)
    except (ValueError, TypeError) as exc:
        raise QuoteValidationError(f"{field} must be a positive whole number.") from exc
    if result < 1:
        raise QuoteValidationError(f"{field} must be at least 1.")
    return result


@dataclass(frozen=True)
class QuoteRequest:
    operation: str
    container_size: str
    cartons: int
    skus: int
    crew_size: int
    special_handling: bool = False

    def __post_init__(self) -> None:
        if self.operation not in SUPPORTED_OPERATIONS:
            raise QuoteValidationError("Operation must be 'stuff' or 'unstuff'.")
        if self.container_size not in SUPPORTED_SIZES:
            raise QuoteValidationError("Container size must be '20ft' or '40ft'.")
        for name in ("cartons", "skus", "crew_size"):
            object.__setattr__(self, name, _positive_int(getattr(self, name), name))
        if self.skus > self.cartons:
            raise QuoteValidationError("SKU count cannot exceed carton count in this prototype.")
        if not isinstance(self.special_handling, bool):
            raise QuoteValidationError("Special handling must be true or false.")


@dataclass(frozen=True)
class EstimatorPolicy:
    cartons_per_worker_hour: Decimal
    base_worker_hours: Decimal
    per_additional_sku_factor: Decimal
    special_handling_multiplier: Decimal
    hourly_rate_sgd: Decimal
    mobilisation_fee_sgd: Decimal
    billing_increment_hours: Decimal
    markup_percent: Decimal

    @classmethod
    def from_mapping(cls, values: Mapping[str, Any]) -> EstimatorPolicy:
        if not isinstance(values, Mapping) or not all(isinstance(key, str) for key in values):
            raise QuoteValidationError("Policy must be a mapping with string field names.")
        field_names = tuple(cls.__dataclass_fields__)
        missing = sorted(set(field_names) - set(values))
        extra = sorted(set(values) - set(field_names))
        if missing or extra:
            raise QuoteValidationError(
                f"Policy fields mismatch: missing={missing}, unexpected={extra}."
            )
        # The dataclass constructor is the sole numeric normalization boundary.
        return cls(**{name: values[name] for name in field_names})

    def __post_init__(self) -> None:
        for name in self.__dataclass_fields__:
            value = _decimal(getattr(self, name), name)
            object.__setattr__(self, name, value)
            if name in {"cartons_per_worker_hour", "special_handling_multiplier", "hourly_rate_sgd", "billing_increment_hours"}:
                if value <= 0:
                    raise QuoteValidationError(f"{name} must be greater than zero.")
            elif value < 0:
                raise QuoteValidationError(f"{name} cannot be negative.")
        if self.special_handling_multiplier < Decimal("1"):
            raise QuoteValidationError("special_handling_multiplier must be at least 1.")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise QuoteValidationError(f"Duplicate policy field: {key}.")
        result[key] = value
    return result


def load_policy(path: Path) -> EstimatorPolicy:
    try:
        if isinstance(path, Path):
            # Reject special files before opening them; on POSIX a nonblocking
            # descriptor also prevents a swapped-in FIFO from hanging the CLI.
            if not stat.S_ISREG(path.stat().st_mode):
                raise QuoteValidationError("Policy must be a regular file.")
            flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
            descriptor = os.open(path, flags)
            try:
                if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                    raise QuoteValidationError("Policy must be a regular file.")
                with os.fdopen(descriptor, "rb", closefd=False) as file:
                    raw = file.read(MAX_POLICY_BYTES + 1)
            finally:
                os.close(descriptor)
        else:
            # importlib.resources may supply a ZIP-backed Traversable for the
            # bundled portable application rather than a filesystem Path.
            with path.open("rb") as file:
                raw = file.read(MAX_POLICY_BYTES + 1)
        if len(raw) > MAX_POLICY_BYTES:
            raise QuoteValidationError("Policy file exceeds prototype size limit.")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_float=Decimal)
    except QuoteValidationError:
        raise
    except (OSError, UnicodeError, ValueError, RecursionError, DecimalException) as exc:
        raise QuoteValidationError(f"Cannot read policy file: {path} ({exc}).") from exc
    if not isinstance(data, dict):
        raise QuoteValidationError("Policy file must contain a JSON object.")
    return EstimatorPolicy.from_mapping(data)


def _round_up_to_increment(value: Decimal, increment: Decimal) -> Decimal:
    units = (value / increment).to_integral_value(rounding=ROUND_CEILING)
    return units * increment


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class QuoteEstimate:
    request: QuoteRequest
    estimated_worker_hours: Decimal
    planned_hours_per_worker: Decimal
    billable_worker_hours: Decimal
    labour_cost_sgd: Decimal
    mobilisation_fee_sgd: Decimal
    markup_sgd: Decimal
    estimated_total_sgd: Decimal

    def as_dict(self) -> dict[str, object]:
        return {
            "status": "illustrative_non_binding_estimate",
            "operation": self.request.operation,
            "container_size": self.request.container_size,
            "cartons": self.request.cartons,
            "skus": self.request.skus,
            "crew_size": self.request.crew_size,
            "special_handling": self.request.special_handling,
            "estimated_worker_hours": str(self.estimated_worker_hours),
            "planned_hours_per_worker": str(self.planned_hours_per_worker),
            "billable_worker_hours": str(self.billable_worker_hours),
            "labour_cost_sgd": str(self.labour_cost_sgd),
            "mobilisation_fee_sgd": str(self.mobilisation_fee_sgd),
            "markup_sgd": str(self.markup_sgd),
            "estimated_total_sgd": str(self.estimated_total_sgd),
            "exclusions": ["GST", "waiting time", "site-specific surcharges", "final commercial approval"],
        }


def estimate_quote(request: QuoteRequest, policy: EstimatorPolicy) -> QuoteEstimate:
    """Estimate transparent worker-hour and cost components.

    The container size and operation are captured for job scoping, not used as
    untested hidden price multipliers. The operator chooses actual quantities.
    """
    # Do not inherit ambient precision, rounding or trap settings from callers.
    try:
        with localcontext(Context(prec=28, rounding=ROUND_HALF_UP)):
            return _estimate(request, policy)
    except DecimalException as exc:
        raise QuoteValidationError("Estimate exceeds supported arithmetic precision; review inputs.") from exc


def _estimate(request: QuoteRequest, policy: EstimatorPolicy) -> QuoteEstimate:
    sku_factor = Decimal("1") + Decimal(request.skus - 1) * policy.per_additional_sku_factor
    handling_factor = policy.special_handling_multiplier if request.special_handling else Decimal("1")
    worker_hours = (
        policy.base_worker_hours
        + Decimal(request.cartons) / policy.cartons_per_worker_hour * sku_factor * handling_factor
    )
    hours_per_worker = _round_up_to_increment(worker_hours / Decimal(request.crew_size), policy.billing_increment_hours)
    billable_worker_hours = hours_per_worker * request.crew_size
    labour_cost = _money(billable_worker_hours * policy.hourly_rate_sgd)
    mobilisation = _money(policy.mobilisation_fee_sgd)
    markup = _money((labour_cost + mobilisation) * policy.markup_percent / Decimal("100"))
    return QuoteEstimate(
        request=request,
        estimated_worker_hours=worker_hours.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP),
        planned_hours_per_worker=hours_per_worker,
        billable_worker_hours=billable_worker_hours,
        labour_cost_sgd=labour_cost,
        mobilisation_fee_sgd=mobilisation,
        markup_sgd=markup,
        estimated_total_sgd=_money(labour_cost + mobilisation + markup),
    )



def compare_crews(request: QuoteRequest, policy: EstimatorPolicy, max_crew: int, target_hours: object) -> dict[str, object]:
    """Enumerate a bounded teaching scenario; never assert site feasibility."""
    maximum = _positive_int(max_crew, "Maximum crew")
    target = _decimal(target_hours, "Target hours")
    # Target validation must not inherit a caller's precision or trap settings.
    with localcontext(Context(prec=28, rounding=ROUND_HALF_UP)):
        if maximum > 64 or not Decimal("0.5") <= target <= Decimal("168") or target % Decimal("0.5"):
            raise QuoteValidationError("Use 1–64 crew members and a target of 0.5–168 hours in half-hour steps.")
    rows = []
    for crew in range(1, maximum + 1):
        estimate = estimate_quote(replace(request, crew_size=crew), policy)
        rows.append({
            "crew": crew,
            "plannedHours": str(estimate.planned_hours_per_worker),
            "billableHours": str(estimate.billable_worker_hours),
            "meetsTarget": estimate.planned_hours_per_worker <= target,
        })
    eligible = [row for row in rows if row["meetsTarget"]]
    best = min(eligible, key=lambda row: (Decimal(row["billableHours"]), row["crew"]), default=None)
    return {"rows": rows, "recommendedCrew": best["crew"] if best else None}
