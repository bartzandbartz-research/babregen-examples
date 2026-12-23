# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
"""docs/quartodoc_build.py — Patch quartodoc for griffe and build all package references.

Runs ``quartodoc`` for ``mathregen``, ``spanregen``, and ``cmaregen`` from the
repository root using their per-package YAML configs under
``docs/quartodoc-<pkg>.yml``, and merges their generated ``objects.json``
inventories into a single root ``objects.json`` so ``docs/interlinks.lua`` and
``docs/check_api_coverage.py`` see every package together.
"""

from __future__ import annotations

import importlib.util
import json
import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGES: tuple[str, ...] = ("mathregen", "spanregen", "cmaregen")

_SENTINEL = "# PATCHED: DocstringSection handlers added by docs/quartodoc_build.py"

_NEW_HANDLER = '''
    # ── Compatibility patch: griffe DocstringSections ──────────────────────
    # PATCHED: DocstringSection handlers added by docs/quartodoc_build.py
    # griffe renamed/added sections that quartodoc 0.11.x doesn't handle yet.
    @dispatch
    def render(self, el: ds.DocstringSectionWarns) -> str:
        """Render a Warns: section as plain text."""
        if hasattr(el, "value") and el.value:
            return "\\n\\n".join(
                getattr(w, "description", str(w)) for w in el.value
            )
        return ""

    @dispatch
    def render(self, el: ds.DocstringSectionFunctions) -> str:
        """Render a Functions: section as plain text."""
        if hasattr(el, "value") and el.value:
            return "\\n\\n".join(
                getattr(f, "description", str(f)) for f in el.value
            )
        return ""
    # ── End compatibility patch ────────────────────────────────────────────
'''

_INSERTION_ANCHOR = "    # unsupported parts ----"


def _find_renderer() -> pathlib.Path:
    """Return the absolute path to the installed md_renderer.py."""
    spec = importlib.util.find_spec("quartodoc.renderers.md_renderer")
    if spec is None or spec.origin is None:
        raise RuntimeError(
            "quartodoc is not installed in the current environment. "
            "Run via `make docs`."
        )
    return pathlib.Path(spec.origin)


def _apply_patch(renderer_path: pathlib.Path) -> None:
    """Idempotently add DocstringSection handlers to MdRenderer."""
    source = renderer_path.read_text(encoding="utf-8")

    if _SENTINEL in source:
        print("[quartodoc_build] Patch already applied — skipping.")
        return

    if _INSERTION_ANCHOR not in source:
        raise RuntimeError(
            f"Could not find insertion anchor {_INSERTION_ANCHOR!r} in "
            f"{renderer_path}. The quartodoc version may have changed; "
            "please update this patch script."
        )

    patched = source.replace(_INSERTION_ANCHOR, _NEW_HANDLER + _INSERTION_ANCHOR, 1)
    renderer_path.write_text(patched, encoding="utf-8")
    print(f"[quartodoc_build] Patch applied to {renderer_path}")


def _build_one(config_path: pathlib.Path) -> None:
    """Build one quartodoc config in-process (invoked in a fresh subprocess)."""
    import quartodoc.autosummary as autosummary
    import yaml

    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    builder = autosummary.Builder.from_quarto_config(cfg)
    builder.build()


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--build-one":
        _build_one(pathlib.Path(sys.argv[2]))
        return

    renderer = _find_renderer()
    _apply_patch(renderer)

    root_objects = REPO_ROOT / "objects.json"
    merged_items: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    template: dict | None = None

    for pkg in PACKAGES:
        config = REPO_ROOT / "docs" / f"quartodoc-{pkg}.yml"
        print(f"[quartodoc_build] Building API reference for {pkg} ({config.name})")
        # Subprocess picks up the patched md_renderer.py and runs from REPO_ROOT
        # so source_dir (`<pkg>/src`) and dir (`docs/<pkg>/reference`) resolve cleanly.
        result = subprocess.run(
            [sys.executable, str(pathlib.Path(__file__).resolve()), "--build-one", str(config)],
            cwd=REPO_ROOT,
            check=False,
        )
        if result.returncode != 0:
            sys.exit(result.returncode)

        if root_objects.exists():
            data = json.loads(root_objects.read_text(encoding="utf-8"))
            if template is None:
                template = {k: v for k, v in data.items() if k != "items"}
            for item in data.get("items", []):
                key = (item.get("name", ""), item.get("domain", ""), item.get("role", ""))
                if key not in seen:
                    seen.add(key)
                    merged_items.append(item)

    if template is not None:
        merged = {
            **template,
            "project": "babregen-examples",
            "version": "0.1.0",
            "count": len(merged_items),
            "items": merged_items,
        }
        root_objects.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
        print(
            f"[quartodoc_build] Merged {len(merged_items)} inventory items into objects.json"
        )


if __name__ == "__main__":
    main()
