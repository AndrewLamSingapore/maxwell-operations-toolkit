# AI application-builder comparison — MAXWELL classroom lab

Frozen reference: 0f9a8981fd8f774351214283a9f63de514aad794. Compare Base44, v0 and the existing custom-coded MAXWELL browser implementation; Lovable is an optional fourth arm. No deployment, paid subscription or new database required. This is a comparison protocol, not measured platform rankings.

## Identical builder brief (copy verbatim)

Build a responsive standalone teaching app titled MAXWELL Workload Lab. Use invented data only. Inputs: cartons, SKU count, crew size, special handling Boolean, maximum crew and deadline. Workload inputs must be whole numbers 1–1,000,000; SKU count cannot exceed cartons. Maximum crew 1–64; deadline 0.5–168 hours in half-hour increments. Reject invalid input without stale results. Compute worker-hours = 0.75 + cartons / 70 × (1 + (SKUs − 1) × 0.01) × (1.25 if special handling else 1). Display worker-hours rounded half-up to three decimals, planned hours per worker rounded UP to the next half-hour, and rounded total worker-hours = planned hours × crew. Use exact rational or integer arithmetic, not floating-point approximations at rounding boundaries. Compare every crew 1 through maximum; identify the minimum rounded worker-hours among those meeting the deadline; ties prefer smaller crew. If none meets the deadline, show no match. Show table of all alternatives. Accessible labels, keyboard interaction, mobile layout and meaningful errors. Clearly mark as fictional educational planning, not a quote or real dispatch advice. No accounts, storage, personal data, model calls, external API or commercial rates. Do not publish publicly without separate approval. Export source if available. Expose pure functions or a local test adapter for the supplied test fixtures; do not hard-code fixture outputs.

## Test and record

Use `tests/fixtures/application_builder_benchmark.json` for all platforms. The existing Python and browser implementations are the reference, verified by the repository test suite. Keep prompt, revisions, model/platform versions and test logs. Measure elapsed active build time from identical prompt to first passing version, correction count, visible credit or money consumption, fixture pass rate (all 23), mobile/keyboard/error checks, source export and independent local execution without credentials. Record untested as NOT_RUN, unavailable as BLOCKED; do not invent times, costs or scores. Separate initial and repaired results. Reference implementation is pre-existing, so its historical build time is not comparable; a fresh Codex trial would need the same brief and clock. Keep source and test outputs distinct from hosted deployment. No real-world productivity claim.

## Decision rule

All 23 fixtures must pass; no invalid-input bypass, hidden credentials or unexpected external traffic. Assess portability and cost only after functional correctness. A fast prototype is not evidence of production suitability. Do not introduce an additional platform dependency unless it offers a measured benefit.

## Classroom sequence

Show the same 800-carton example in each completed arm, then compare the underlying source and test receipts. Explain managed app builders versus custom engineering. Use the existing offline lab if cloud access fails.
