# Technical assessment and independent reproduction

Repository: `maxwell-operations-toolkit` · Prepared 2026-12-09 · AI-assisted documentation, source/README inspection only; no fresh execution or independent interview certified.

## Technical description

Python workload learning estimator with configurable illustrative policy, input validation and CLI/JSON output. Demo policy sets throughput 70 cartons per worker-hour, base 0.75 worker-hours, incremental SKU factor 0.01, special handling multiplier 1.25, billing increment 0.5 hours.

## Source and architecture inspection

[Demo policy](config/demo_policy.json); [assumptions](docs/ASSUMPTIONS.md); [implementation](maxwell_toolkit); [tests](tests).

Trace inputs, transformations, outputs, state ownership, dependency boundaries and error handling in the linked implementation. Review the owning README for broader architecture and deployment context.

## Clean-environment reproduction exercise

Use a fresh disposable checkout, no owner secrets or production data. Record OS, architecture, tool versions and exact commit before executing. Use the repository's documented tool versions, lockfiles and setup requirements; if unavailable, record the blocker rather than silently substituting.

```sh
git clone https://github.com/AndrewLamSingapore/maxwell-operations-toolkit.git
cd maxwell-operations-toolkit
git rev-parse HEAD
python -m unittest discover -s tests -v
python -m maxwell_toolkit --operation unstuff --size 40ft --cartons 800 --skus 20 --crew 4 --json
python scripts/build_portable.py --output release/maxwell.pyz
python -I -S release/maxwell.pyz --operation unstuff --size 40ft --cartons 800 --skus 20 --crew 4 --json
```

Commands are proposed from existing documentation/manifests, not a report of commands executed by the author of this assessment. Record dependency versions, exit codes, test counts and actual outputs. Do not use live accounts or production services for destructive tests.

## Independent challenge and acceptance criteria

Compare source and isolated zipapp JSON for the same input; expect equivalent values. Derive each stage from source and policy, change only crew size and explain effects on elapsed and billable hours. Test zero or negative crew and malformed inputs; record rejection behavior. Compare browser workload parity tests with Python, not commercial quotes.

Pass only the exercised scope if observations match expectations; otherwise record discrepancies and reproduce failures. Preserve sanitized logs or screenshots and link the tested revision.

## Technical interview (suggested 30–45 minutes)

1. Distinguish worker-hours, elapsed hours and rounded billable hours.
2. Why use decimal strings and explicit rounding rather than binary floats for money?
3. Which policy parameters are assumptions rather than measured productivity?
4. How does the isolated zipapp avoid reliance on site-packages?

Require a live source walkthrough and a small modification in a disposable checkout; rerun relevant tests and explain the result. Score each answer 0 (unsupported), 1 (partial), or 2 (accurate and evidenced). Record the live exercise separately as pass/fail/not attempted. Do not use an AI-generated answer as proof of personal competence.

## Evidence and limitations

Invented teaching policy; not actual pricing, productivity measurement, savings or commercial quotation.

[Public CI history](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/actions) is separate from this assessment. Existing CI evidence must be tied to the exact tested revision. Owner self-test, AI-assisted review, independently reproduced code and independently assessed personal competency are distinct.

## Reviewer record (not yet completed)

| Field | Result |
| --- | --- |
| Reviewer and independence | Not recorded |
| Commit / OS / dependency versions | Not recorded |
| Commands / actual outcomes / artifact links | Not executed in this assessment |
| Reproduction verdict | Not assessed |
| Interview score / live modification | Not assessed |
| Authorship and AI assistance disclosure | Confirm with candidate and commit evidence |
| Discrepancies and follow-up | Not assessed |

