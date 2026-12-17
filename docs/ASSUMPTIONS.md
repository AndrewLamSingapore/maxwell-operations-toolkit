# Calculation assumptions — demo only

The first milestone intentionally uses transparent, editable rules. It does **not** represent measured productivity or an authorised Maxwell rate card.

1. Estimated worker-hours = `base_worker_hours + (cartons / cartons_per_worker_hour) × (1 + (skus - 1) × per_additional_sku_factor) × handling_multiplier`.
2. Handling multiplier is 1 for standard cartons and `special_handling_multiplier` when selected.
3. Planned hours per worker = estimated worker-hours ÷ crew size, **rounded upward** to `billing_increment_hours`.
4. Labour cost = planned hours × crew size × hourly rate.
5. Preliminary total = (labour cost + mobilisation fee) × (1 + markup percent / 100), rounded to cents.

The inputs `operation` and `container_size` are displayed but do not alter the formula; an unverified multiplier would create false precision. The illustrative model treats every SKU as having at least one carton. Site-specific conditions and real labour productivity must be tested and reviewed before operational use.

To validate a future model, compare anonymised estimates against real jobs, record estimator error by job type and hold out test data. Do not publicly claim savings or improved accuracy before they have been measured.


See the [proposed local operational measurement protocol](OPERATIONAL-MEASUREMENT.md) for the bounded offline holdout evaluator and acceptance boundaries.
