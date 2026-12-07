"""Synthetic crew-planning benchmark. No live jobs, rates, dispatch or quotations."""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal, Context, ROUND_CEILING, localcontext
from random import Random

from .estimator import EstimatorPolicy, QuoteRequest, compare_crews, estimate_quote

REVISION = "genesis-maxwell-synthetic-crew-v1"
EVALUATION_SEEDS = (20261215, 20261216, 20261217, 20261218)
FOLLOWUP_SEEDS = (20261219, 20261220, 20261221, 20261222)
FAMILIES = ("ordinary", "slow_handling", "site_wait", "crew_congestion")
D = Decimal


def _ceil_half(value: Decimal) -> Decimal:
    return (value * 2).to_integral_value(rounding=ROUND_CEILING) / 2


def _guarded(request: QuoteRequest, policy: EstimatorPolicy, deadline: Decimal) -> int | None:
    # Declared fictional stress assumptions, not learned from held-out outcomes.
    candidates = []
    for crew in range(2, 9):
        nominal = estimate_quote(replace(request, crew_size=crew), policy).estimated_worker_hours
        congestion = 1 + D(".04") * max(0, crew - 4)
        planned = _ceil_half(nominal * D("1.25") * congestion / crew + D(".5"))
        if planned <= deadline:
            candidates.append((planned * crew, crew))
    return min(candidates)[1] if candidates else None


def run_synthetic_benchmark(policy: EstimatorPolicy, seed: int, jobs: int = 120, *, include_fallback: bool = False) -> dict:
    """Same fictional jobs and latent conditions for all strategies; no optimization on labels."""
    if type(seed) is not int or not 0 <= seed <= 2**32 - 1:
        raise ValueError("Invalid seed")
    if type(jobs) is not int or not 1 <= jobs <= 1200:
        raise ValueError("Invalid job count")
    with localcontext(Context(prec=28)):
        random = Random(seed)
        names = ("fixed_four", "nominal", "guarded", "guarded_fallback") if include_fallback else ("fixed_four", "nominal", "guarded")
        rows = []
        for index in range(jobs):
            family = FAMILIES[index % len(FAMILIES)]
            size = random.choice(("20ft", "40ft"))
            cartons = random.randint(160, 700) if size == "20ft" else random.randint(400, 1300)
            request = QuoteRequest(random.choice(("stuff", "unstuff")), size, cartons,
                                   random.randint(1, 35), 4, random.randrange(4) == 0)
            deadline = D(random.choice((4, 6, 8)))
            nominal = compare_crews(request, policy, 8, deadline)
            # Same admissible crew range for both optimized strategies.
            eligible = [r for r in nominal["rows"] if r["crew"] >= 2 and r["meetsTarget"]]
            selected = {
                "fixed_four": 4,
                "nominal": min(eligible, key=lambda r: (D(r["billableHours"]), r["crew"]))["crew"] if eligible else None,
                "guarded": _guarded(request, policy, deadline),
            }
            if include_fallback:
                # A simulated review fallback, not an assertion that a real job is feasible.
                selected['guarded_fallback'] = selected['guarded'] if selected['guarded'] is not None else 4
            # Outcomes become available only AFTER crew selection. All parameters invented.
            multiplier = D(random.randint(90, 115)) / 100
            wait = D(random.randint(0, 2)) / 4
            congestion = D(".02")
            if family == "slow_handling":
                multiplier *= D("1.35")
            elif family == "site_wait":
                wait += D("1.5")
            elif family == "crew_congestion":
                congestion = D(".10")
            outcomes = {}
            for name, crew in selected.items():
                if crew is None:
                    outcomes[name] = None
                    continue
                estimate = estimate_quote(replace(request, crew_size=crew), policy)
                actual = estimate.estimated_worker_hours * multiplier * (1 + congestion * max(0, crew - 4)) / crew + wait
                paid_hours = _ceil_half(actual) * crew
                outcomes[name] = {"crew": crew, "met_deadline": actual <= deadline,
                                  "actual_hours": str(actual), "simulated_paid_worker_hours": str(paid_hours)}
            rows.append({"id": f"fictional-{seed}-{index}", "family": family,
                         "deadline_hours": str(deadline), "outcomes": outcomes})
        def summarize(subset):
            return {name: {
                "jobs": len(subset),
                "assigned": sum(r["outcomes"][name] is not None for r in subset),
                "unassigned": sum(r["outcomes"][name] is None for r in subset),
                "on_time": sum(r["outcomes"][name] is not None and r["outcomes"][name]["met_deadline"] for r in subset),
                "late": sum(r["outcomes"][name] is not None and not r["outcomes"][name]["met_deadline"] for r in subset),
                "simulated_paid_worker_hours": str(sum((D(r["outcomes"][name]["simulated_paid_worker_hours"])
                    for r in subset if r["outcomes"][name] is not None), D(0))),
            } for name in names}
        paired = [r for r in rows if all(r["outcomes"][n] is not None for n in names)]
        return {"revision": REVISION, "mode": "synthetic_fixture", "seed": seed, "jobs": jobs,
                "overall": summarize(rows), "common_assigned": summarize(paired),
                "by_family": {f: summarize([r for r in rows if r["family"] == f]) for f in FAMILIES},
                "rows": rows,
                "limitations": "Invented workloads, productivity, crew interference and waiting; no real cost savings, site feasibility, commercial quote, safety or dispatch authority."}
