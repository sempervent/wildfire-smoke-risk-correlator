"""MkDocs Material search ranking checks for portfolio calibration query."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from wildfire_smoke.settings import repo_root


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


def _strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text)


def _material_like_rank(docs: list[dict], query: str) -> list[str]:
    """Approximate Material title-boosted term scoring (title weight 20)."""
    terms = [t.lower() for t in re.findall(r"\w+", query) if len(t) > 1]
    scored: list[tuple[int, str]] = []
    for doc in docs:
        title = doc.get("title", "")
        text = _strip_html(doc.get("text", ""))
        loc = doc.get("location", "") or "index.html"
        if not loc.endswith("/") and "#" not in loc and loc != "index.html":
            loc = loc + "/"
        if loc in {"", "./"}:
            loc = "index.html"
        blob = f"{title} {text}".lower()
        score = 0
        for term in terms:
            if term in title.lower():
                score += 20
            score += blob.count(term)
        if score:
            scored.append((score, loc))
    ranked = sorted(scored, key=lambda x: (-x[0], x[1]))
    out: list[str] = []
    for _, loc in ranked:
        if loc not in out:
            out.append(loc)
    return out[:8]


def _fresh_strict_site() -> Path:
    root = repo_root()
    site = root / "site"
    subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--clean", "--strict"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return site


def test_calibrate_smoke_risk_in_top_three() -> None:
    site = _fresh_strict_site()
    docs = json.loads((site / "search" / "search_index.json").read_text(encoding="utf-8"))["docs"]
    hits = _material_like_rank(docs, CALIBRATE_SMOKE_RISK.query)
    assert hits, "expected search index docs"
    top = hits[:3]
    joined = " ".join(top)
    assert re.search(CALIBRATE_SMOKE_RISK.pattern, joined, re.I), (
        f"calibration workflow not in top 3 for {CALIBRATE_SMOKE_RISK.query!r}: {hits!r}"
    )