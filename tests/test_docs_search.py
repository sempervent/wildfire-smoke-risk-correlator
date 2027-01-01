"""MkDocs Material search ranking — strict build + Playwright UI search (portfolio Wave 2)."""

from __future__ import annotations

import functools
import importlib.util
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import pytest

from wildfire_smoke.settings import repo_root

pytestmark = pytest.mark.docs

ROOT = repo_root()
SITE = ROOT / "site"
HTTP_PORT = 18766


@dataclass(frozen=True)
class SearchExpectation:
    query: str
    pattern: str
    min_rank: int


CALIBRATE_SMOKE_RISK = SearchExpectation(
    query="calibrate smoke risk",
    pattern=r"user-guide/calibration",
    min_rank=3,
)


def _mkdocs_available() -> bool:
    return importlib.util.find_spec("mkdocs") is not None


def _fresh_strict_site() -> None:
    if not _mkdocs_available():
        pytest.skip("mkdocs not installed (sync with --extra docs)")
    subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--clean", "--strict"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.fixture(scope="module")
def http_server() -> str:
    _fresh_strict_site()
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(SITE))
    httpd = ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), handler)
    thread = Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.4)
    yield f"http://127.0.0.1:{HTTP_PORT}"
    httpd.shutdown()


def _playwright():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.skip("playwright not installed (sync with --extra docs)")
    return sync_playwright


def collect_search_hits(base: str, query: str) -> list[str]:
    """Drive Material instant search the same way a reader does in the built site."""
    sync_playwright = _playwright()
    hits: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        try:
            with page.expect_response(
                lambda r: "search_index.json" in r.url and r.ok, timeout=8000
            ):
                page.goto(f"{base}/index.html", wait_until="networkidle")
        except Exception:
            page.goto(f"{base}/index.html", wait_until="networkidle")
        page.wait_for_timeout(500)
        page.locator("#__search").evaluate(
            "el => { el.checked = true; el.dispatchEvent(new Event('change', { bubbles: true })); }"
        )
        search = page.locator(".md-search__input")
        search.click()
        search.press_sequentially(query, delay=40)
        page.locator(".md-search-result__link").first.wait_for(state="attached", timeout=8000)
        page.wait_for_timeout(800)
        links = page.locator(".md-search-result__link")
        count = links.count()
        for i in range(min(count, 12)):
            href = links.nth(i).get_attribute("href") or ""
            href = re.sub(r"^https?://[^/]+", "", href)
            path = href.split("#")[0].split("?")[0]
            if path in {"/", "./", ""}:
                path = "/index.html"
            if path and path not in hits:
                hits.append(path)
        browser.close()
    return hits


def test_calibrate_smoke_risk_in_top_three(http_server: str) -> None:
    hits = collect_search_hits(http_server, CALIBRATE_SMOKE_RISK.query)
    assert hits, f"no search UI results for {CALIBRATE_SMOKE_RISK.query!r}"
    top = hits[:3]
    joined = " ".join(top)
    assert re.search(CALIBRATE_SMOKE_RISK.pattern, joined, re.I), (
        f"calibration workflow not in top 3 for {CALIBRATE_SMOKE_RISK.query!r}: {hits!r}"
    )