# A07 FUMUS — wildfire-smoke-risk-correlator (PR #2 / Wave 2)

Branch: **`docs-portfolio-wave2-2027`**

| File | Description |
|------|-------------|
| `pytest-docs.log` | `pytest -m "not docs"` + docs/search/release layout tests |
| `search-ranking-playwright-top12.txt` | Playwright Material search hits for **calibrate smoke risk** |

CI boundary: **`lint-test`** runs **`pytest -m "not docs"`**; **`docs`** job runs **`make docs-check`** then **`tests/test_docs_search.py`**.