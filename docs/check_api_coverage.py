# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
"""docs/check_api_coverage.py — fail if any public symbol in any example package is undocumented.

Checks all three example packages (``mathregen``, ``spanregen``, ``cmaregen``)
against their ``docs/quartodoc-<pkg>.yml`` configs, the merged ``objects.json``
inventory, and the sidebar in ``_quarto.yml``.

Exit code 0 = clean, 1 = coverage gaps, 2 = setup error. Deterministic, no network.
"""

from __future__ import annotations

import importlib
import inspect
import json
import sys
from pathlib import Path

import yaml

PACKAGES: tuple[str, ...] = ("mathregen", "spanregen", "cmaregen")
REPO_ROOT = Path(__file__).resolve().parent.parent
QUARTO_YML = REPO_ROOT / "_quarto.yml"
OBJECTS_JSON = REPO_ROOT / "objects.json"

SKIP: dict[str, str] = {}


def load_rendered() -> dict[str, set[str]]:
    """Return the merged quartodoc inventory split by role."""
    if not OBJECTS_JSON.exists():
        sys.exit(
            f"[api-coverage] {OBJECTS_JSON} not found — run "
            "`python docs/quartodoc_build.py` first."
        )
    data = json.loads(OBJECTS_JSON.read_text(encoding="utf-8"))
    items = data["items"]
    return {
        "all": {it["name"] for it in items},
        "classes": {it["name"] for it in items if it["role"] == "class"},
        "modules": {it["name"] for it in items if it["role"] == "module"},
    }


def resolve(dotted: str):
    """Resolve a dotted path (module / class / function) to its live object."""
    parts = dotted.split(".")
    for i in range(len(parts), 0, -1):
        try:
            obj = importlib.import_module(".".join(parts[:i]))
        except ImportError:
            continue
        for attr in parts[i:]:
            obj = getattr(obj, attr)
        return obj
    raise ImportError(f"cannot resolve {dotted!r}")


def _member_kind(value) -> str | None:
    if isinstance(value, (staticmethod, classmethod)):
        return value.__class__.__name__
    if isinstance(value, property):
        return "property"
    if inspect.isfunction(value):
        return "method"
    return None


def ecosystem_public_members(cls, prefix: str) -> dict[str, tuple[str, str]]:
    """Public behavioural members of ``cls`` defined inside ``prefix``."""
    found: dict[str, tuple[str, str]] = {}
    for klass in cls.__mro__:
        if not getattr(klass, "__module__", "").startswith(prefix):
            continue
        owner = f"{klass.__module__}.{klass.__qualname__}"
        for name, value in vars(klass).items():
            if name.startswith("_") or name in found:
                continue
            kind = _member_kind(value)
            if kind is not None:
                found[name] = (f"{kind} in {owner}", owner)
    return found


def quartodoc_contents(path: Path) -> list[str]:
    """All leaf dotted paths listed under ``quartodoc.sections[*].contents``."""
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    leaves: list[str] = []

    def walk(node):
        if isinstance(node, str):
            leaves.append(node)
        elif isinstance(node, dict):
            if "name" in node and isinstance(node["name"], str):
                leaves.append(node["name"])
            for key in ("contents", "package"):
                if key in node:
                    walk(node[key])
        elif isinstance(node, list):
            for item in node:
                walk(item)

    for section in cfg.get("quartodoc", {}).get("sections", []):
        walk(section.get("contents", []))
    return leaves


def sidebar_files(path: Path) -> set[str]:
    """All ``file:`` entries referenced in ``_quarto.yml`` sidebar."""
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    files: set[str] = set()

    def walk(node):
        if isinstance(node, dict):
            if "file" in node and isinstance(node["file"], str):
                files.add(node["file"])
            if "contents" in node:
                walk(node["contents"])
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(cfg.get("website", {}).get("sidebar", {}).get("contents", []))
    return files


def check_package(pkg: str, rendered: dict[str, set[str]], sidebar: set[str]) -> list[str]:
    """Check member, module-level, and sidebar coverage for one example package."""
    gaps: list[str] = []
    config_path = REPO_ROOT / "docs" / f"quartodoc-{pkg}.yml"
    leaves = quartodoc_contents(config_path)

    # 1. Every Python module in `<pkg>/src/<pkg>/` (except __init__.py) must have
    #    all its public classes and functions listed and rendered.
    src_pkg_dir = REPO_ROOT / pkg / "src" / pkg
    listed_fq: set[str] = {
        leaf if leaf.startswith(f"{pkg}.") else f"{pkg}.{leaf}" for leaf in leaves
    }

    for py_file in sorted(src_pkg_dir.glob("*.py")):
        if py_file.name.startswith("_"):
            continue
        mod_name = f"{pkg}.{py_file.stem}"
        try:
            mod = importlib.import_module(mod_name)
        except ImportError as exc:
            gaps.append(f"{mod_name}: cannot import ({exc})")
            continue

        for name, value in vars(mod).items():
            if name.startswith("_"):
                continue
            if not (inspect.isclass(value) or inspect.isfunction(value)):
                continue
            if getattr(value, "__module__", None) != mod_name:
                continue
            fq = f"{mod_name}.{name}"
            if fq in SKIP:
                continue
            if fq not in listed_fq:
                kind = "class" if inspect.isclass(value) else "function"
                gaps.append(f"{fq}  (public {kind} not listed in {config_path.name})")
            if fq not in rendered["all"]:
                gaps.append(f"{fq}  (missing from objects.json)")

    # 2. Every documented class in this package must render all its public methods/properties.
    for cls_path in sorted(c for c in rendered["classes"] if c.startswith(f"{pkg}.")):
        try:
            cls = resolve(cls_path)
        except Exception as exc:  # noqa: BLE001
            gaps.append(f"{cls_path}: cannot import to verify members ({exc})")
            continue
        if not inspect.isclass(cls):
            continue
        for name, (disp, _owner) in ecosystem_public_members(cls, pkg).items():
            fq = f"{cls_path}.{name}"
            if fq not in rendered["all"] and fq not in SKIP:
                gaps.append(f"{fq}  ({disp})")

    # 3. Every generated reference .qmd stub must appear in _quarto.yml's sidebar.
    ref_dir = REPO_ROOT / "docs" / pkg / "reference"
    for qmd in sorted(ref_dir.glob("*.qmd")):
        rel = qmd.relative_to(REPO_ROOT).as_posix()
        if rel not in sidebar:
            gaps.append(f"{rel}  (generated reference page not listed in _quarto.yml sidebar)")

    return gaps


def main() -> None:
    rendered = load_rendered()
    sidebar = sidebar_files(QUARTO_YML)

    all_gaps: list[str] = []
    for pkg in PACKAGES:
        gaps = check_package(pkg, rendered, sidebar)
        all_gaps.extend(gaps)

    if not all_gaps:
        print(
            "[api-coverage] OK — every public symbol across "
            f"{', '.join(PACKAGES)} is documented and in the sidebar."
        )
        sys.exit(0)

    print("[api-coverage] FAIL — documentation coverage gaps:")
    for gap in all_gaps:
        print(f"  - {gap}")
    sys.exit(1)


if __name__ == "__main__":
    main()
