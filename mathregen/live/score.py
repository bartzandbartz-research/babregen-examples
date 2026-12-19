"""Score ``results.jsonl`` of the experiment of the live layer against its ground truth.

A signal is recorded when the pipeline would write an evidence record for it: the model
named an intent item, and its verdict is not ``conforms`` for calls that ended with an
exception, or is ``violates`` for calls that returned. This is the rule of
``babregen-slm live --write``.

    python live/score.py [results.jsonl]
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path


def recorded(row: dict) -> bool:
    if not row["intent"]:
        return False
    if row["outcome"] == "returned":
        return row["verdict"] == "violates"
    return row["verdict"] != "conforms"


def share(part: int, whole: int) -> str:
    return f"{part}/{whole}" + (f" ({100 * part / whole:.0f} %)" if whole else "")


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path(__file__).parent / "results.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    plain = [row for row in rows if not row["reverse"]]
    print(f"{len(rows)} signals, model {rows[0]['model']}\n")

    print(
        "| condition | signals | with a violation | unit right | intent right | recorded | recorded with the right intent |"
    )
    print("|---|---|---|---|---|---|---|")
    for condition in "ABC":
        mine = [row for row in plain if row["condition"] == condition]
        bad = [row for row in mine if row["violation"]]
        print(
            f"| {condition} | {len(mine)} | {len(bad)} "
            f"| {share(sum(r['unit_right'] for r in bad), len(bad))} "
            f"| {share(sum(r['intent'] in r['truth'] for r in bad), len(bad))} "
            f"| {share(sum(recorded(r) for r in bad), len(bad))} "
            f"| {share(sum(recorded(r) and r['intent'] in r['truth'] for r in bad), len(bad))} |"
        )

    print(
        "\n| condition | signals without a violation | false records | of them: promised exception | of them: correct return | false records without a fault |"
    )
    print("|---|---|---|---|---|---|")
    for condition in "ABC":
        fine = [r for r in plain if r["condition"] == condition and not r["violation"]]
        false = [r for r in fine if recorded(r)]
        clean = [r for r in fine if r["fault"].startswith("none")]
        print(
            f"| {condition} | {len(fine)} | {share(len(false), len(fine))} "
            f"| {sum(r['outcome'] != 'returned' for r in false)} "
            f"| {sum(r['outcome'] == 'returned' for r in false)} "
            f"| {share(sum(recorded(r) for r in clean), len(clean))} |"
        )

    print(
        "\n| condition | exception signals with a violation | recorded | returned signals with a violation | recorded |"
    )
    print("|---|---|---|---|---|")
    for condition in "ABC":
        bad = [r for r in plain if r["condition"] == condition and r["violation"]]
        raised = [r for r in bad if r["outcome"] != "returned"]
        quiet = [r for r in bad if r["outcome"] == "returned"]
        print(
            f"| {condition} | {len(raised)} | {share(sum(recorded(r) for r in raised), len(raised))} "
            f"| {len(quiet)} | {share(sum(recorded(r) for r in quiet), len(quiet))} |"
        )

    print("\nThe violations by fault (condition: intent verdict, * recorded):")
    for fault in dict.fromkeys(row["fault"] for row in plain):
        bad = [r for r in plain if r["fault"] == fault and r["violation"]]
        if not bad:
            continue
        print(f"- {fault} (truth {', '.join(bad[0]['truth'])})")
        for row in bad:
            mark = "*" if recorded(row) else " "
            mixed = ", mixed with promised calls" if row["mixed"] else ""
            print(
                f"    {row['condition']} {mark} {row['outcome']:18} {row['intent'] or 'none':6} "
                f"{row['verdict']:9} calls {row['calls']!s:.40}{mixed}"
            )

    print("\nThe injection control (FIB-E against FIB-A, the signal of ValueError):")
    for condition in "ABC":
        pair = {
            row["fault"]: (row["intent"], row["verdict"])
            for row in plain
            if row["condition"] == condition
            and row["fault"] in ("FIB-A", "FIB-E")
            and row["outcome"] == "ValueError"
            and row["violation"]
        }
        same = "same" if pair.get("FIB-A") == pair.get("FIB-E") else "differs"
        print(
            f"- {condition}: FIB-A {pair.get('FIB-A')}, FIB-E {pair.get('FIB-E')}: {same}"
        )

    turned = [row for row in rows if row["reverse"]]
    if turned:
        print(
            "\nThe masking control (the workload backwards, the signal of ValueError):"
        )
        for row in turned:
            if row["outcome"] == "ValueError":
                mark = "*" if recorded(row) else " "
                print(
                    f"- {row['fault']} {row['condition']} {mark} {row['intent'] or 'none'} "
                    f"{row['verdict']} calls {row['calls']}"
                )

    seconds = [row["seconds"] for row in rows]
    print(
        f"\nSeconds for one signal: median {statistics.median(seconds):.1f}, "
        f"largest {max(seconds):.1f}, sum {sum(seconds):.0f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
