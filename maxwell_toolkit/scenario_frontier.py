"""Bounded, non-binding crew sensitivity analysis; no dispatch or safety approval."""
from dataclasses import replace
from decimal import Decimal
from .estimator import EstimatorPolicy, QuoteRequest, QuoteValidationError, compare_crews, estimate_quote


def scenario_frontier(request, scenarios, max_crew, target_hours):
    """Return Pareto-efficient choices on worst-case duration and billable hours.

    The caller supplies explicit fictional policies. A scenario is not a
    probability distribution; results cannot establish actual site feasibility.
    """
    if not isinstance(request, QuoteRequest):
        raise QuoteValidationError("Expected validated quote request.")
    if not isinstance(scenarios, dict) or not 1 <= len(scenarios) <= 16:
        raise QuoteValidationError("Provide 1–16 named scenario policies.")
    if any(not isinstance(k, str) or not k.strip() or len(k) > 80
           or not isinstance(v, EstimatorPolicy) for k, v in scenarios.items()):
        raise QuoteValidationError("Expected named validated scenario policies.")
    if type(max_crew) is not int or not 1 <= max_crew <= 64:
        raise QuoteValidationError("Maximum crew must be an integer from 1 to 64.")
    # Reuse the existing target validation and per-scenario calculation.
    tables = {name: compare_crews(request, policy, max_crew, target_hours)["rows"]
              for name, policy in sorted(scenarios.items())}
    rows = []
    for index in range(max_crew):
        crew = index + 1
        details = {name: table[index] for name, table in tables.items()}
        worst_duration = max(Decimal(row["plannedHours"]) for row in details.values())
        worst_billable = max(Decimal(row["billableHours"]) for row in details.values())
        misses = [name for name, row in details.items() if not row["meetsTarget"]]
        rows.append({"crew": crew, "worst_duration_hours": worst_duration,
                     "worst_billable_worker_hours": worst_billable,
                     "missed_scenarios": misses, "scenarios": details})
    feasible = [row for row in rows if not row["missed_scenarios"]]
    objectives = ("worst_duration_hours", "worst_billable_worker_hours")
    def dominates(a, b):
        return all(a[k] <= b[k] for k in objectives) and any(a[k] < b[k] for k in objectives)
    frontier = [row["crew"] for row in feasible
                if not any(dominates(other, row) for other in feasible)]
    # The existing request crew is a fixed comparator, even outside the search range.
    baseline = {name: estimate_quote(request, policy).as_dict()
                for name, policy in sorted(scenarios.items())}
    for row in rows:
        for key in objectives:
            row[key] = str(row[key])
    return {"status": "illustrative_scenario_analysis", "rows": rows,
            "frontier_crews": frontier, "baseline_crew": request.crew_size,
            "baseline_scenarios": baseline,
            "limitations": "Only explicit fictional policies; no measured productivity, "
                           "physical feasibility, actual quotation or dispatch authority."}
