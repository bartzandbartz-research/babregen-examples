"""Run from the root of babregen-examples: python mathregen/live/compare_regenerated_spanregen.py DIR.

Compare each regenerated module of spanregen with the original on random calls."""

import glob
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

OUT = Path(sys.argv[1])
PROG = r"""
import json, random
from spanregen import Span, normalize, union, intersection, difference, parse, render
r = random.Random(11)
def spans(n):
    out = []
    for _ in range(n):
        lo = r.randint(-12, 12); out.append(Span(lo, lo + r.randint(0, 6)))
    return out
def show(f, *a):
    try:
        v = f(*a)
        return repr(v)
    except Exception as e: return type(e).__name__
ODD = [True, 2.0, 3.5, "x", None, (1, 2), [1]]
TEXTS = ["", " ", "1", "-3..2,7,10..12", "1..3, 5", " 4 .. 6 ", "3..1", "1,,2", "1..", "..2", "a", "1...3", "1-3",
         "+1", "1.0", "٣", "１", "1_0", "0x1", "-0", "--1", "1..2..3", ",", "1,", ",1", "1;2", "1 2", "-5..-3", "-3..-5",
         "00012", "1\n..2", "1\t,2", "1.. 2", "9"*30, None, 5, b"1", ["1"]]
rows = []
for _ in range(6000):
    a, b = spans(r.randint(0, 6)), spans(r.randint(0, 6))
    rows.append(["normalize", repr(a), show(normalize, a)])
    rows.append(["union", repr((a, b)), show(union, a, b)])
    rows.append(["intersection", repr((a, b)), show(intersection, a, b)])
    rows.append(["difference", repr((a, b)), show(difference, a, b)])
    rows.append(["render", repr(a), show(render, a)])
    t = show(render, a)
    rows.append(["parse", repr(t), show(parse, t)])
    lo, hi = r.choice([r.randint(-5, 5)] * 6 + ODD), r.choice([r.randint(-5, 9)] * 6 + ODD)
    rows.append(["Span", repr((lo, hi)), show(Span, lo, hi)])
    s = Span(r.randint(-5, 5), r.randint(5, 9)); v = r.choice([r.randint(-8, 12)] * 4 + ODD)
    rows.append(["in", repr((s, v)), show(lambda: v in s)])
    rows.append(["len/hash/order", repr(s), show(lambda: (len(s), hash(s) == hash(Span(s.lo, s.hi)), s == (s.lo, s.hi), s < Span(s.lo, s.hi + 1), s <= s, s > Span(s.lo - 1, 99), s >= s))])
    def frozen():
        s.lo = 0
    rows.append(["frozen", repr(s), show(frozen)])
for t in TEXTS:
    rows.append(["parse", repr(t), show(parse, t)])
for bad in ODD + [[Span(1, 2), 3], [(1, 2)], "12", 7]:
    for f in (normalize, render):
        rows.append([f.__name__, repr(bad), show(f, bad)])
    for f in (union, intersection, difference):
        rows.append([f.__name__, repr((bad, [])), show(f, bad, [])])
        rows.append([f.__name__, repr(([], bad)), show(f, [], bad)])
print(json.dumps(rows))
"""


def run(src):
    code = f"import sys; sys.path.insert(0, {str(src)!r})\n" + PROG
    done = subprocess.run(
        [sys.executable, "-I", "-c", code],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    if done.returncode:
        return done.stderr.strip().splitlines()[-1][:200]
    return json.loads(done.stdout)


base = run(Path("spanregen/src"))
print("calls:", len(base))
shutil.rmtree(OUT, ignore_errors=True)
for run_dir in sorted(glob.glob("spanregen/regen/runs/2026-12-01-*")):
    record = Path(run_dir) / "run.toml"
    if "canary" in run_dir or not record.exists():
        continue
    info = tomllib.loads(record.read_text(encoding="utf-8"))
    unit = info["unit"].rsplit(".", 1)[-1]
    module = max(glob.glob(f"{run_dir}/{unit}-*.py"))
    dst = OUT / Path(run_dir).name
    shutil.copytree("spanregen/src", dst)
    shutil.copy(module, dst / f"spanregen/{unit}.py")
    got = run(dst)
    if isinstance(got, str):
        print(Path(run_dir).name, "ERROR", got)
        continue
    diff = [
        (b[0], b[1][:60], b[2][:40], a[2][:40]) for a, b in zip(got, base) if a != b
    ]
    kinds = sorted({d[0] for d in diff})
    print(
        f"{Path(run_dir).name} | accepted {info['accepted']} | {Path(module).name} | calls that differ: {len(diff)} | {kinds}"
    )
    seen = set()
    for d in diff:
        key = (d[0], d[2], d[3])
        if key not in seen and len(seen) < 8:
            seen.add(key)
            print("    ", d)
