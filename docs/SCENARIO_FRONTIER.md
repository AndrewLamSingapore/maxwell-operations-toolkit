# Multi-scenario crew frontier (candidate)

This local Python API extends the existing single-policy crew comparison. It does not replace the estimator, synthetic commercial benchmark or browser application. It uses the same owning estimator and evaluates 1–16 explicit fictional policies across 1–64 crew choices. A crew is eligible only if every specified scenario meets the time target. Among eligible choices, the nondominated frontier minimizes both worst-case planned duration and worst-case billable worker-hours. Equal objective points may remain tied. If no candidate meets the target, the frontier is empty. It retains each scenario result and the fixed original crew estimate; it never automatically selects or dispatches staff.

Example, from the repository root:

```python
from dataclasses import replace
from pathlib import Path
from maxwell_toolkit.estimator import QuoteRequest, load_policy
from maxwell_toolkit.scenario_frontier import scenario_frontier

policy = load_policy(Path("maxwell_toolkit/demo_policy.json"))
request = QuoteRequest("unstuff", "40ft", 800, 20, 4)
scenarios = {
    "nominal": policy,
    "fictional_slower_handling": replace(
        policy, cartons_per_worker_hour=policy.cartons_per_worker_hour / 2),
}
result = scenario_frontier(request, scenarios, 12, 8)
print(result["frontier_crews"])
```

Run `python -m unittest discover -s tests -p test_scenario_frontier.py -v`. All assumptions are illustrative. Scenario extremes are not confidence intervals; the model omits site capacity, worker safety, fatigue, waiting, congestion and real commercial conditions unless separately qualified. Before claiming improvement, preregister paired fictional fixtures and a fixed-crew or nominal comparator under [estate outcome validation #82](https://github.com/AndrewLamSingapore/AndrewLamSingapore/issues/82), report both deadline failures and resource trade-offs, and retain adverse cases. Real operational decisions require site-specific review and independently validated data. No commercial quotation, live dispatch, spending or savings claim.
