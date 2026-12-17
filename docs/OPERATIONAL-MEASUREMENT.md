# Operational measurement protocol — proposed, not a live pilot

The existing teaching estimator and its independently qualified ORQEVIA MCP
fixture are the baseline. Neither establishes actual productivity or customer
value. This local evaluator measures prediction error, not a change in crew
productivity. No operational dataset is included.

## Before collecting a holdout

Obtain the operational owner's written authority, agree on eligible jobs and
exclusions, timing definitions, minimum sample size, uncertainty assessment and
acceptable worker-hour and elapsed-time errors. Freeze and externally record the
clean source revision and SHA-256 digests of the estimator and bundled demo
policy before looking at the holdout. Do not tune on the holdout. Keep any future
calibration set disjoint by job and review site/time clustering. Do not use
results to assign crews without separate human approval.

Use only completed fixed-crew jobs with consistently recorded productive labour
hours (sum across workers) and elapsed duration on the same agreed clock. Record
site conditions and exclusions in a separate restricted review log; do not
quietly omit difficult jobs. Variable crew, missing observations and incompatible
timing definitions need a separate approved protocol. A quoted or billable
hour is not an observed labour hour. The elapsed prediction is the rounded
planned duration, not a measured completion guarantee.

## Local schema

Create a UTF-8 CSV outside the repository with the exact header below. Use
random local hexadecimal tokens, not hashes of customer or shipment IDs;
keep any re-identification mapping separate. Do not add names, addresses,
dates, commercial rates or free text. Restricted records and reports must
remain local; aggregate output alone does not guarantee anonymity.

```csv
job_token,operation,container_size,cartons,skus,crew_size,special_handling,actual_worker_hours,actual_elapsed_hours
0000000000000001,unstuff,40ft,800,20,4,true,16,4
0000000000000002,stuff,20ft,200,5,3,false,4,2
```

These two rows are invented examples only. The evaluator checks exact columns,
unique 16-character hexadecimal tokens, positive bounded inputs, fixed-crew
duration consistency, a maximum of 5,000 rows and a 1 MiB input limit. Invalid
batches are rejected rather than silently dropping rows.

## Execute locally from a clean checkout

```bash
python -m maxwell_toolkit.measurement /private/path/holdout.csv --estimator-sha256 APPROVED_SOURCE_DIGEST --policy-sha256 APPROVED_POLICY_DIGEST
```

Supply digests recorded before evaluation. The CLI checks the current source
file and demo policy bytes; this is a consistency check, not a cryptographic
attestation of runtime integrity or data collection. The report contains only
overall sample counts, mean absolute error, mean signed error (prediction minus
observation), baseline digests and explicit non-acceptance flags. It does not
include per-job data, prices, uploads or customer identifiers. Store the report
outside the repository. The example test suite uses synthetic data only.

## Acceptance remains separate

Report exclusions and uncertainty, assess error across agreed operational
strata in a restricted review, and obtain independent reviewer acceptance
against predeclared thresholds. Compare planning preparation time against the
existing process on equivalent tasks separately. Do not infer labour savings
from forecast error or compare selected crews as if they were observed
counterfactuals. No real holdout, approved thresholds, operational acceptance,
or commercial RaaS outcome has been established.
