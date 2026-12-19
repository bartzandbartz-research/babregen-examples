"""Run from the root of babregen-examples: python mathregen/live/compare_regenerated_mathregen.py DIR.

Compare each regenerated module of mathregen with the original on many calls."""

import glob
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

OUT = Path(sys.argv[1])
PROG = r"""
import json, decimal, fractions, sys
from mathregen import fibonacci, nth_prime
ODD = {"True": True, "False": False, "3.0": 3.0, "2.5": 2.5, "'3'": "3", "None": None, "[1]": [1],
       "Decimal(3)": decimal.Decimal(3), "Fraction(3, 1)": fractions.Fraction(3, 1), "nan": float("nan"), "3+0j": 3 + 0j}
def show(f, a):
    try: return repr(f(a))
    except RecursionError: return "RecursionError"
    except Exception as e: return type(e).__name__
which = sys.argv[1]
f = fibonacci if which == "fibonacci" else nth_prime
ints = list(range(-5, 3000)) + [20000] if which == "fibonacci" else list(range(-5, 1200))
rows = [[repr(a), show(f, a)] for a in ints] + [[k, show(f, v)] for k, v in ODD.items()]
print(json.dumps(rows))
"""


def run(src, which):
    code = f"import sys; sys.path.insert(0, {str(src)!r})\n" + PROG
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-c", code, which],
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return "no end within 300 s"
    if done.returncode:
        return done.stderr.strip().splitlines()[-1][:200]
    return json.loads(done.stdout)


base = {
    which: run(Path("mathregen/src"), which) for which in ("fibonacci", "nth_prime")
}
print("calls:", {k: len(v) for k, v in base.items()}, flush=True)
shutil.rmtree(OUT, ignore_errors=True)
modules = []
for run_dir in sorted(glob.glob("mathregen/regen/runs/2026-*")):
    record = Path(run_dir) / "run.toml"
    if "canary" in run_dir or not record.exists():
        continue
    info = tomllib.loads(record.read_text(encoding="utf-8"))
    unit = info["unit"].rsplit(".", 1)[-1]
    modules.append(
        (
            Path(run_dir).name,
            f"accepted {info['accepted']}",
            unit,
            max(glob.glob(f"{run_dir}/{unit}-*.py")),
        )
    )
for extra in sorted(glob.glob("mathregen/candidates/*.py")):
    modules.append(
        (
            Path(extra).name,
            "hand-written candidate",
            Path(extra).stem.split("_")[0],
            extra,
        )
    )
for name, state, unit, module in modules:
    which = "fibonacci" if unit == "fibonacci" else "nth_prime"
    dst = OUT / name
    shutil.copytree("mathregen/src", dst)
    shutil.copy(module, dst / f"mathregen/{unit}.py")
    got = run(dst, which)
    if isinstance(got, str):
        print(f"{name} | {state} | {got}", flush=True)
        continue
    diff = [(b[0], b[1][:28], a[1][:28]) for a, b in zip(got, base[which]) if a != b]
    print(
        f"{name} | {state} | calls that differ: {len(diff)} of {len(got)} | {diff[:5]}",
        flush=True,
    )
