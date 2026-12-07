# GENESIS MAXWELL synthetic commercial feasibility / 合成商业可行性

Candidate protocol, 7 December 2026. Independent of VELYQUA research and operational integrations. This is a teaching experiment, not an authorised commercial rate card or client-facing quotation system.

Four fixed seeds 20261215–20261218, each 120 independently generated fictional 20ft/40ft jobs, balanced ordinary, slow handling, site wait and crew congestion families. No real company data. Reuse the existing estimator and crew comparison. Compare a fixed four-person baseline, nominal minimum planned billable worker-hours meeting an invented 4/6/8-hour deadline (crew 2–8), and guarded planning with 25% workload allowance, 0.5-hour waiting allowance and a fictional crew interference allowance. Guarded and nominal may abstain if no feasible candidate; fixed always assigns. Do not interpret that as safety or actual site feasibility.

Outcome simulation is revealed only after allocation. Separate random productivity and waiting assumptions, stress families and crew-size effects are identical across arms. Report all-job deadline outcomes including unassigned, late and on-time counts; compare simulated paid worker-hours on commonly assigned jobs, not selected-only savings. Report family-level breakdowns. No commercial price, revenue, actual labour rate or savings assertion. No optimization against evaluation seeds, no guarantee of superiority, no live dispatch, hiring, procurement, client communication or production changes.

Use `python -m unittest discover -s tests -v`; capture MAXWELL_SYNTHETIC_SCREEN. If any candidate improves only by rejecting work, retain the baseline until a reviewed trade-off can be established. Synthetic assumptions are not empirical distributions. Permissioned anonymised historical job records and independent operational review remain necessary for commercial use.

中文：仅使用虚构集装箱作业数据，对比固定班组、名义优化和保守优化；不提供正式报价、不指派真实员工、不声称真实节省。

## First observed result and frozen follow-up
CI 47725462717: Python 3.10 and 3.12 both passed 33 tests, identical metrics. Across 480 fictional jobs fixed/nominal/guarded on-time counts 395/325/410, late 85/155/54, unassigned 0/0/16. On 464 common jobs worker-hours 7628/7275.5/7448.5. Guarded coverage is incomplete; nominal loses deadline performance. Neither is approved for live operation.

Fresh seeds 20261219–20261222 (480 new jobs). Compare guarded with a simulated fixed-four fallback on its abstentions. This only tests the impact of a fallback; real abstention requires human review and no forced allocation. Require zero unassigned, no worse all-job on-time count, and no higher simulated paid worker-hours than fixed on every seed. If any seed fails, retain fixed as synthetic comparator. No fitting or repeated tuning to observed seeds. No physical feasibility or real financial claim.
