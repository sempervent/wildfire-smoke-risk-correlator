---
search:
  boost: 3
---

# Calibrate smoke risk (workflow)

Use this page when you need to **calibrate smoke risk** outputs against **open-data observations and engineering labels** in a **no-secrets, fixture-first** environment. This is **evaluation scaffolding** — correlation-style metrics and qualitative **`evidence_label`** / **`confidence_label`** fields — **not** peer-reviewed validation, epidemiology, or operational forecast skill.

!!! warning "Non-claims"

    Calibration steps here **do not** establish public-health effects, regulatory compliance, or emergency guidance. Sparse panels and **insufficient data** labels are expected on small fixtures.

## What “calibration” means here

| Term | Meaning | Units / encoding |
|------|---------|------------------|
| **Smoke risk score** | Engineering index from FIRMS, AQ, wind/plume/dispersion heuristics | **0–100** dimensionless index; bands in **[Risk models](../reference/risk-models.md)** |
| **Risk observation** | Row in **`analytics.risk_observations`** (fixture or external load) | **`observed_value`** per **`observation_type`**; **`observed_at`** UTC |
| **Model evaluation** | **`make evaluate-risk`** → **`analytics.risk_model_evaluations`** | Correlation / PR-style counts above **`RISK_EVAL_MIN_MATCH_COUNT`** |
| **Dispersion vs AQ** | **`compare-dispersion-aq`** → **`analytics.dispersion_aq_comparisons`** | PM₂.₅ in **µg/m³** when AQ present; lag windows from **`CALIBRATION_LAG_WINDOWS_HOURS`** |

**Missing data:** exits **0** when there is nothing to compare; SQL views surface **insufficient** / **no data** wording instead of implying skill.

**Uncertainty:** default thresholds are **heuristic** (see **`.env.example`**). Treat correlation below the min-match gate as **omitted**, not “zero skill.”

## Workflow (no-secrets demo)

Reproducible path using checked-in fixtures — no FIRMS or OpenAQ API keys.

### 1 — Publish fixture inputs (Kafka)

```bash
export FIRMS_DRY_RUN=1 OPENAQ_DRY_RUN=1 WIND_DRY_RUN=1
export FIXTURE_TIME_MODE=relative
make ingest-once
# or full replay:
make replay-fixtures
```

See **[No-secrets demo](no-secrets-demo.md)** for paths and time modes.

### 2 — Normalize, plume, dispersion, risk

```bash
make normalize normalize-wind
make match-fire-weather compute-plume compute-dispersion compare-dispersion-aq compute-risk
```

For a single scripted chain (Spark-heavy): **`make calibration-demo`**.

### 3 — Load observation labels (held-out style fixtures)

```bash
make load-risk-observation-fixtures
```

Fixtures live at **`tests/fixtures/risk_observations_sample.jsonl`** — synthetic proxy labels, not ground-truth health outcomes.

### 4 — Evaluate risk scores vs observations

```bash
make evaluate-risk
```

Configure **`RISK_EVAL_MODEL_VERSION`**, **`RISK_EVAL_MIN_MATCH_COUNT`**, and high-risk thresholds via **[Environment](../reference/environment.md)**. Review **`analytics.v_risk_calibration_summary`** and Grafana **Risk calibration summary** panels.

### 5 — Summarize and export evidence

```bash
make calibration-summary
make export-calibration
```

Exports land under **`artifacts/calibration/<UTC-stamp>/`** with redacted **`metadata.json`** — see **[Calibration exports](exports.md)**.

```mermaid
flowchart LR
  F[Fixtures Kafka]
  N[Normalize]
  R[Risk scores]
  O[risk_observations]
  E[evaluate-risk]
  D[dispersion_aq_comparisons]
  X[export-calibration]
  F --> N --> R
  O --> E
  R --> E
  N --> D
  E --> X
  D --> X
```

## Timestamp matching and coverage

- Risk windows come from the latest **`analytics.smoke_risk_scores`** row for the evaluated **`model_version`**; observations match on **`geoid`**, **`geography_type`**, and **`observed_at`** within the evaluation window logic in **`wildfire_smoke.evaluate_risk`**.
- **Coverage** on minimal Census fixtures is **intentionally tiny** — see **[Synthetic map and timeline example](../research/synthetic-map-timeline-example.md)** for geography scope.
- **Held-out** in the demo sense: observation fixtures are **not** inputs to score computation; they are loaded **after** the pipeline runs.

## Per-model calibration links

| Model | What you are comparing | Calibration focus |
|-------|-------------------------|-------------------|
| **v1–v2** | Base fire + AQ composite | **`evaluate-risk`** on county/tract **`geoid`** |
| **v3–v4** | Plume-augmented scores | Same + plume component in **`explanation` JSON** |
| **v5** | Plume + dispersion proxy blend | Add **`compare-dispersion-aq`** evidence labels |
| **Plume / dispersion** | Proxies vs AQ | **`analytics.v_dispersion_aq_evidence_summary`**, not risk index alone |

Details: **[Risk models](../reference/risk-models.md)**, **[Plume and dispersion](../models/plume-dispersion.md)**.

## Strict integration asserts

**`STRICT_CALIBRATION_ASSERTS=1`** tightens checks in integration scripts — optional for local/regression use.

## Related

- **[Synthetic map / timeline exhibit](../research/synthetic-map-timeline-example.md)** — provenance, units, missing-data rules for geography layers.
- **[Limitations](../reference/limitations.md)** — scope and non-claims.