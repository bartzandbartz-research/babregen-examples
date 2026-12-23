# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Verify the rendered Quarto website under ``_site/`` before GitHub Pages deploy.

Checks:
1. All expected top-level, narrative, and API reference HTML pages exist.
2. ``_site/.nojekyll`` exists (required for GitHub Pages to serve ``site_libs/``).
3. No unrendered Quarto shortcodes (``{{< ... >}}``) remain in rendered HTML.
4. No broken internal links exist across the site (including root-relative ``/``
   links that would break under the ``/babregen-examples/`` GitHub Pages subpath).
"""

from __future__ import annotations

import pathlib
import sys
import urllib.parse
from html.parser import HTMLParser

EXPECTED_PAGES: tuple[str, ...] = (
    "index.html",
    # mathregen
    "docs/mathregen/index.html",
    "docs/mathregen/walkthrough.html",
    "docs/mathregen/reference/index.html",
    "docs/mathregen/reference/fibonacci.fibonacci.html",
    "docs/mathregen/reference/primes.nth_prime.html",
    # spanregen
    "docs/spanregen/index.html",
    "docs/spanregen/walkthrough.html",
    "docs/spanregen/reference/index.html",
    "docs/spanregen/reference/span.Span.html",
    "docs/spanregen/reference/spanset.normalize.html",
    "docs/spanregen/reference/algebra.union.html",
    "docs/spanregen/reference/algebra.intersection.html",
    "docs/spanregen/reference/algebra.difference.html",
    "docs/spanregen/reference/notation.parse.html",
    "docs/spanregen/reference/notation.render.html",
    # cmaregen
    "docs/cmaregen/index.html",
    "docs/cmaregen/beginner-guide.html",
    "docs/cmaregen/pycma-comparison.html",
    "docs/cmaregen/walkthrough.html",
    "docs/cmaregen/reference/index.html",
    "docs/cmaregen/reference/objectives.sphere.html",
    "docs/cmaregen/reference/objectives.elli.html",
    "docs/cmaregen/reference/objectives.tablet.html",
    "docs/cmaregen/reference/objectives.rosenbrock.html",
    "docs/cmaregen/reference/parameters.StrategyParameters.html",
    "docs/cmaregen/reference/parameters.strategy_parameters.html",
    "docs/cmaregen/reference/linalg.plus.html",
    "docs/cmaregen/reference/linalg.minus.html",
    "docs/cmaregen/reference/linalg.eye.html",
    "docs/cmaregen/reference/linalg.dot.html",
    "docs/cmaregen/reference/linalg.eigh.html",
    "docs/cmaregen/reference/recombination.ranked.html",
    "docs/cmaregen/reference/recombination.new_mean.html",
    "docs/cmaregen/reference/update.State.html",
    "docs/cmaregen/reference/update.initial_state.html",
    "docs/cmaregen/reference/update.tell.html",
    "docs/cmaregen/reference/strategy.Result.html",
    "docs/cmaregen/reference/strategy.ask.html",
    "docs/cmaregen/reference/strategy.fmin.html",
)


class _LinkFinder(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            for key, val in attrs:
                if key == "href" and val:
                    self.hrefs.append(val)


def main(site_dir: pathlib.Path) -> int:
    missing = [rel for rel in EXPECTED_PAGES if not (site_dir / rel).is_file()]
    if missing:
        print(f"FAILED: missing rendered page(s): {missing}", file=sys.stderr)
        return 1

    if not (site_dir / ".nojekyll").is_file():
        print(f"FAILED: missing {site_dir / '.nojekyll'} for GitHub Pages", file=sys.stderr)
        return 1

    unrendered: list[str] = []
    broken: list[tuple[str, str]] = []
    root_abs: list[tuple[str, str]] = []

    for html_path in sorted(site_dir.rglob("*.html")):
        text = html_path.read_text(encoding="utf-8")
        if "{{<" in text or ">}}" in text:
            unrendered.append(str(html_path))
        finder = _LinkFinder()
        finder.feed(text)
        for href in finder.hrefs:
            if href.startswith(("http://", "https://", "mailto:", "#", "javascript:")):
                continue
            clean = urllib.parse.urlparse(href).path
            if not clean:
                continue
            if clean.startswith("/"):
                root_abs.append((str(html_path), href))
                continue
            target = (html_path.parent / clean).resolve()
            if not target.exists():
                broken.append((str(html_path), href))

    if unrendered:
        print(f"FAILED: unrendered Quarto shortcodes in: {unrendered}", file=sys.stderr)
        return 1
    if root_abs:
        print(
            f"FAILED: root-absolute link(s) break GitHub Pages subpath hosting: {root_abs}",
            file=sys.stderr,
        )
        return 1
    if broken:
        print(f"FAILED: broken internal link(s): {broken}", file=sys.stderr)
        return 1

    print(
        f"[site-check] OK — {len(EXPECTED_PAGES)} pages verified, "
        ".nojekyll present, 0 unrendered shortcodes, 0 broken internal links."
    )
    return 0


if __name__ == "__main__":
    target = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("_site")
    raise SystemExit(main(target))
