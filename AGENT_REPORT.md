# AGENT_REPORT — A04 FUMUS (Wave 2 portfolio docs)

**Agent:** A04 FUMUS  
**Repository:** `sempervent/wildfire-smoke-risk-correlator`  
**Branch:** `docs-portfolio-wave2-2027`  
**Mission:** Scientifically responsible geo research documentation — synthetic/open example, real map/timeline query paths from pipeline views, provenance/units/missing data/uncertainty, calibration links, non-claims, reproducible no-secrets demo.

## Deliverables

| Artifact | Path |
|----------|------|
| Calibrate smoke risk workflow | `docs/user-guide/calibration.md` |
| Synthetic map / timeline exhibit | `docs/research/synthetic-map-timeline-example.md` |
| Checked-in exhibit GeoJSON / CSV | `docs/research/exhibits/exhibit-county-risk-snapshot.geojson`, `exhibit-timeline.csv` |
| Model → calibration links | `docs/reference/risk-models.md` |
| Search regression test | `tests/test_docs_search.py` |

## Acceptance gates

| Gate | Evidence |
|------|----------|
| **calibrate smoke risk** → calibration workflow top 3 | `tests/test_docs_search.py` (Playwright Material search; `docs` marker); evidence in `consolidatio/a07-fumus/` |
| No-secrets demo documented | Linked from calibration workflow §1 (`user-guide/no-secrets-demo.md`) |
| Maps/figures provenance | Exhibit front-matter + GeoJSON `properties` block |
| Non-claims preserved | Warning admonitions on home, calibration, research pages |
| Strict docs build | `make docs-check` |

## Verification commands (local)

```bash
uv sync --extra dev --extra docs
make docs-check
uv run pytest -m "not docs" -q
uv run playwright install chromium
uv run pytest tests/test_docs_search.py tests/test_docs_release.py -q
```

## External evidence bundle

Copied under **`sempervent-baseline-artifacts/wave2/fumus/`** (outside this repo).

## Non-goals

- No API keys, no live FIRMS/OpenAQ pulls for this docs pass.
- No public-health, regulatory, or emergency-advisory language added.