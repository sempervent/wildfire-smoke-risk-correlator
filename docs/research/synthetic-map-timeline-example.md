---
search:
  boost: 1.5
---

# Synthetic map and timeline example

This exhibit shows how to read **geography-linked smoke-risk outputs** with explicit **provenance**, **units**, **missing-data rules**, and **uncertainty** language. Geometries are **synthetic minimal Census boxes** used in CI (`tests/fixtures/census_minimal_*.geojson`), **not** operational TIGER boundaries. Metrics below are **illustrative** values aligned with the **no-secrets fixture** tract keys in **`tests/fixtures/risk_observations_sample.jsonl`** — they are **not** live NASA FIRMS or OpenAQ fetches.

!!! warning "Non-claims"

    Figures here are **documentation aids**. They **do not** imply validated smoke forecasts, health impacts, or emergency actions.

## Provenance

| Field | Value |
|-------|--------|
| **Repository revision** | Built from branch **`docs-portfolio-wave2-2027`** (see **`AGENT_REPORT.md`** at repo root for evidence stamp). |
| **Geography source** | Synthetic minimal counties **`47037`**, **`47189`** — boxes in WGS84 (EPSG:4326). |
| **Risk / observation stamps** | Example **`observed_at`**: `2026-05-09T18:30:00Z` (fixture JSONL). |
| **Pipeline views (when DB is populated)** | **`analytics.v_latest_smoke_risk_county_geojson`**, **`analytics.v_latest_smoke_risk_tract_geojson`** — see **`sql/views/zzz_phase3_geojson_views.sql`**. |
| **Checked-in exhibit files** | [`exhibit-county-risk-snapshot.geojson`](exhibits/exhibit-county-risk-snapshot.geojson), [`exhibit-timeline.csv`](exhibits/exhibit-timeline.csv) |

## Units and fields

| Layer | Field | Units | Interpretation |
|-------|-------|-------|----------------|
| County / tract risk | **`risk_score`** | **0–100** (dimensionless engineering index) | Higher = stronger combined heuristic signal, **not** AQI or mortality risk. |
| Risk band | **`risk_band`** | categorical | **`low`**, **`moderate`**, **`high`**, **`severe`** — see **[Risk models](../reference/risk-models.md)**. |
| AQ (when present) | **`value`** for **`pm25`** | **µg/m³** | OpenAQ-normalized measurements; may be **missing** outside fixture bbox/time. |
| Fire | **`frp`** | **MW** (FIRMS CSV) | Hotspot strength; **not** smoke mass emissions. |
| Model version | **`model_version`** | text | e.g. **`v5`** — must match **`RISK_EVAL_MODEL_VERSION`** for calibration. |

## Missing data and uncertainty

1. **No geometry linkage:** FIRMS/OpenAQ points outside loaded Census geographies → null **`county_geoid`** / **`tract_geoid`**; risk rollups exclude them.
2. **Empty windows:** Grid weather / dispersion prerequisites missing → legitimate zero-row derives; do not treat as “clear air.”
3. **Calibration sample size:** Below **`RISK_EVAL_MIN_MATCH_COUNT`** → correlation omitted; Grafana uses **insufficient sample** wording.
4. **Fixture time drift:** With **`FIXTURE_TIME_MODE=relative`**, Kafka timestamps move; freshness SLIs may look stale — use **`ALERTS_WARN_ONLY=1`** for demos.
5. **Observation fixtures:** **`risk_observation_fixture`** labels are **proxy scores** for plumbing tests, not independent verification.

## Map snapshot (example counties)

Synthetic **`risk_score`** on minimal county polygons (same geoids as CI fixtures):

```text
        36.28°N
          ┌──────────────────┐  Davidson (47037)  risk_score=61  band=high
          │                  │
 86.92°W  │                  │  86.72°W
          └──────────────────┘
          ┌──────────────────┐  County 47189      risk_score=54  band=moderate
          │                  │
          └──────────────────┘
        36.08°N
```

Downloadable GeoJSON (properties only differ by documentation labels): **[exhibit-county-risk-snapshot.geojson](exhibits/exhibit-county-risk-snapshot.geojson)**.

## Timeline (example fixture window)

| `observed_at` (UTC) | `geoid` | `metric` | `value` | `units` | `source` | `notes` |
|---------------------|---------|----------|---------|---------|----------|---------|
| 2026-05-09T18:30:00Z | 47037015609 | risk_observation | 62.0 | index | risk_observation_fixture | proxy label |
| 2026-05-09T18:30:00Z | 47189030310 | risk_observation | 58.0 | index | risk_observation_fixture | proxy label |
| 2026-05-09T18:30:00Z | 47037015622 | risk_observation | 55.0 | index | risk_observation_fixture | proxy label |

CSV mirror: **[exhibit-timeline.csv](exhibits/exhibit-timeline.csv)**.

```mermaid
timeline
  title Example fixture observation window (UTC)
  2026-05-09 : Tract observations loaded (3 rows)
  2026-05-09 : evaluate-risk compares latest model window
  2026-05-09 : export-calibration optional snapshot
```

## Reproduce the real map/timeline from your run

With Compose + bootstrap (minimal or full Census):

```bash
export FIRMS_DRY_RUN=1 OPENAQ_DRY_RUN=1 WIND_DRY_RUN=1
make replay-fixtures
make normalize compute-risk
make load-risk-observation-fixtures evaluate-risk
psql "$DATABASE_URL" -c "SELECT geoid, risk_score, risk_band, window_start, window_end FROM analytics.v_latest_smoke_risk_by_county;"
psql "$DATABASE_URL" -c "SELECT observed_at, geoid, observed_value FROM analytics.risk_observations ORDER BY observed_at;"
```

Export GeoJSON for Grafana or QGIS from **`analytics.v_latest_smoke_risk_county_geojson`** when populated.

## Calibrate against this exhibit

After the steps above, run the full **[Calibrate smoke risk (workflow)](../user-guide/calibration.md)**. Link model choice back to **[Risk models](../reference/risk-models.md)**.