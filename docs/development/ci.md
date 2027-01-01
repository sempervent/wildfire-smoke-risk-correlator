# CI and testing

Pull requests and pushes to **`main`** run **`.github/workflows/ci.yml`**:

- **Lint + tests:** `ruff` and `pytest` (no API keys, no Census download, no Compose).
- **Smoke (host-only):** `SMOKE_NO_COMPOSE=1 bash scripts/smoke_test.sh` after syncing deps.
- **Grafana JSON:** validates `docker/grafana/dashboards/smoke-risk.json`.
- **Documentation:** `make docs-check` (**`mkdocs build --strict`**) with the **`docs`** optional dependency group.
- **Search gate (portfolio):** **`tests/test_docs_search.py`** ( **`docs`** pytest marker) builds with **`mkdocs build --strict`**, serves the static **`site/`**, and uses **Playwright** to drive Material instant search — **calibrate smoke risk** must surface **`user-guide/calibration`** in the top three UI results. The **`lint-test`** job runs **`pytest -m "not docs"`** (no MkDocs/Playwright); the **`docs`** CI job runs this gate after **`make docs-check`**.

Heavy Compose workflows live in **`.github/workflows/integration.yml`** (manual, scheduled, or label-gated).

The published documentation site is built and deployed by **`.github/workflows/docs.yml`** on pushes to **`main`** and **`workflow_dispatch`** (GitHub Pages → **GitHub Actions** source).

Related: **[Release check](../operations/release-check.md)**, **[Troubleshooting](../operations/troubleshooting.md)**.
