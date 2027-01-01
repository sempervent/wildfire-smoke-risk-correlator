# Risk models (engineering index)

Engineering smoke-risk model versions share calibration hooks — see **[Calibrate smoke risk (workflow)](../user-guide/calibration.md)** and the **[synthetic map/timeline exhibit](../research/synthetic-map-timeline-example.md)** for provenance and units. Calibration **does not** validate forecast skill or health outcomes.

Bands are consistent across models:

- **low**: \[0, 25)
- **moderate**: \[25, 50)
- **high**: \[50, 75)
- **severe**: \[75, 100\]

## v1

Legacy composite from fire counts/FRP and geography-linked AQ averages.

**Calibrate:** [`make evaluate-risk`](../user-guide/calibration.md#4-evaluate-risk-scores-vs-observations) with **`RISK_EVAL_MODEL_VERSION=v1`**.

## v2

Spatial signal: fires inside polygon vs nearby radius (**`SMOKE_RISK_NEARBY_KM`**), max FRP, AQ averages, recency. Stores **`explanation` JSONB**.

**Calibrate:** [`evaluate-risk`](../user-guide/calibration.md#4-evaluate-risk-scores-vs-observations) on tract/county **`geoid`**; inspect **`explanation`** alongside observation fixtures.

## v3

Blends **v2 base** with **`wind_v1`** plume exposure component.

**Calibrate:** same as v2; compare plume component in **`explanation`** when reviewing mismatches.

## v4

Uses **`wind_grid_v2`** plume when grid weather is available; humidity dampening from matched grid cells. Requires grid pipeline populated.

**Calibrate:** run grid + plume stages in **[workflow](../user-guide/calibration.md#workflow-no-secrets-demo)** before **`evaluate-risk`**; empty grid tables → missing derived rows (not “low risk”).

## v5

Blends base signals with plume + optional **`gaussian_v0`** dispersion proxy + capped humidity dampening — configuration-dependent.

**Calibrate:** add **`compare-dispersion-aq`** and review **`analytics.v_dispersion_aq_evidence_summary`** in addition to **`evaluate-risk`**.

## Plume models

- **`wind_v1`**: station-wind corridor heuristic.
- **`wind_grid_v2`**: prefers matched grid wind.

Not atmospheric CFD or regulatory dispersion.

## `gaussian_v0` (dispersion proxy)

A **bounded Gaussian-style kernel** along/adjacent to the downwind axis over census targets — **not** HYSPLIT, not EPA-grade dispersion, **not** a health model. Compare only as an engineering heuristic alongside plume corridors.

Configure via **`DISPERSION_*`** variables. See **`.env.example`**.
