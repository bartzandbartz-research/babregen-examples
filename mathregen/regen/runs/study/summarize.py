# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Descriptive summary of the machine part, clause (12) of regen/decisions/study-protocol.toml.

Reads the run.toml of every run of clause (8), the files evaluations-<n>.txt (the lines
FAILED and ERROR below "babregen: failing evaluations"; where pytest stopped before it
collected a test, its last "E" line), the mutation reports, the controls and
rescore/summary-<letter>.toml, and writes summary.toml next to this file. It derives and
judges nothing: every value is copied, counted or summed from the archive, and the
repeated cell is stated as the equality of the first replies of its two runs (the hash of
the text that sessions.jsonl holds) and of their prompts. The verdicts of clause (5)
and the categories of clause (10) are no part of it. Standard library only. Usage, from
any directory:

    python regen/runs/study/summarize.py
"""

import hashlib
import json
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNITS = ["fibonacci", "primes"]
LETTERS = ["c", "e"]
CONTROLS = [
    "fibonacci-positive", "fibonacci-negative", "primes-positive", "primes-negative",
    "fibonacci_doubling", "primes_sieve", "fibonacci_binet",
]  # fmt: skip


def load(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def failing(path: Path) -> list[str]:
    """The test ids that the score file lists as failing evaluations."""
    text = path.read_text(encoding="utf-8")
    _, found, tail = text.partition("babregen: failing evaluations")
    if not found:
        return []
    return [
        line.split(" ", 1)[1].strip()
        for line in tail.splitlines()
        if line.startswith(("FAILED ", "ERROR "))
    ]


def last_error(path: Path) -> str:
    """The last line of pytest that starts with "E ", for a score file without a listing."""
    lines = [
        line[1:].strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("E ")
    ]
    return lines[-1] if lines else ""


def value(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def first_reply(name: str) -> str:
    """The SHA-256 of the text of the first reply of a run, from its sessions.jsonl."""
    with open(HERE / name / "sessions.jsonl", encoding="utf-8") as handle:
        reply = json.loads(handle.readline())["reply"]
    return hashlib.sha256(reply["choices"][0]["text"].encode()).hexdigest()


def runs(letter: str) -> list[Path]:
    return sorted(HERE.glob(f"*-{letter}-seed*-try*/run.toml"))


def main() -> None:
    out = [
        "# Written by summarize.py from the archive; see its docstring. Seconds and tokens are",
        "# sums over the sessions of a run, the report session included.",
        "",
    ]
    for name in CONTROLS:
        run = load(HERE / "controls" / name / "run.toml")
        attempt = run["attempt"][0]
        out += [
            "[[control]]",
            f"name = {value(name)}",
            f"unit = {value(run['unit'])}",
            f"accepted = {value(run['accepted'])}",
            f"evaluations = {value([attempt['evaluations_passed'], attempt['evaluations_failed'], attempt['evaluations_errors']])}  # passed, failed, errors",
            "",
        ]
    for unit in UNITS:
        m = load(HERE / "mutation" / f"{unit}.toml")
        alive = [x for x in m["mutant"] if not x["killed"]]
        bundle = HERE / f"{unit}-c-seed1-try1" / "bundle.md"
        out += [
            "[[unit]]",
            f"name = {value(unit)}",
            f"unit = {value(m['unit'])}",
            f"bundle_bytes = {bundle.stat().st_size}",
            f"mutants_planted = {m['planted']}",
            f"mutants_killed = {m['killed']}",
            f"mutation_timeout_s = {value(m['timeout_s'])}",
            f"survivors = {value([x['id'] for x in alive])}",
            f"survivor_lines = {value([x['line'] for x in alive])}",
            "",
        ]
    for letter in LETTERS:
        records = [(r.parent.name, load(r)) for r in runs(letter)]
        if not records:
            continue
        rescore = {
            r["name"]: r["result"]
            for r in load(HERE / "rescore" / f"summary-{letter}.toml")["run"]
        }
        for unit in UNITS:
            cell = [
                run for name, run in records
                if run["unit"] == unit and "-again-" not in name and run["status"] == "completed"
            ]  # fmt: skip
            out += [
                "[[cell]]",
                f"generator = {value(letter)}",
                f"unit = {value(unit)}",
                f"runs_completed = {len(cell)}",
                f"runs_accepted = {sum(run['accepted'] for run in cell)}",
                "",
            ]
        # The repeated cell of clause (8): seed 1 of fibonacci, run twice.
        first = [(name, run) for name, run in records if name.startswith(f"fibonacci-{letter}-seed1-try") and run["status"] == "completed"]
        again = [(name, run) for name, run in records if name.startswith(f"fibonacci-{letter}-seed1-again-try") and run["status"] == "completed"]
        if first and again:
            names = [first[-1][0], again[-1][0]]
            a, b = first[-1][1], again[-1][1]
            out += [
                "[[repeat]]",
                f"generator = {value(letter)}",
                f"unit = {value('fibonacci')}",
                "seed = 1",
                f"accepted = {value([a['accepted'], b['accepted']])}  # first run, second run",
                f"first_prompt_sha256_equal = {value(a['session'][0]['prompt_sha256'] == b['session'][0]['prompt_sha256'])}",
                f"first_reply_sha256 = {value([first_reply(n) for n in names])}",
                f"first_reply_equal = {value(first_reply(names[0]) == first_reply(names[1]))}",
                f"first_reply_tokens = {value([a['session'][0]['completion_tokens'], b['session'][0]['completion_tokens']])}",
                "",
            ]
        for name, run in records:
            record = HERE / name / "run.toml"
            sessions = run.get("session", [])
            out += [
                "[[run]]",
                f"name = {value(name)}",
                f"generator = {value(letter)}",
                f"unit = {value(run['unit'])}",
                f"seed = {run['generator']['seed']}",
                f"host = {value(run['host'])}",
                f"status = {value(run['status'])}",
            ]
            if "abort_class" in run:
                out.append(f"abort_class = {value(run['abort_class'])}")
            if "accepted" in run:
                out.append(f"accepted = {value(run['accepted'])}")
            out += [
                f"attempts = {len(run.get('attempt', []))}",
                f"sessions = {len(sessions)}",
                f"seconds = {round(sum(s['seconds'] for s in sessions), 1)}",
                f"prompt_tokens = {sum(s['prompt_tokens'] for s in sessions)}",
                f"completion_tokens = {sum(s['completion_tokens'] for s in sessions)}",
                f"started = {value(run['started'])}",
                f"finished = {value(run['finished'])}",
            ]
            if "final" in run:
                final = run["final"]
                out += [
                    f"final_attempt = {final['attempt']}",
                    f"unit_tests = {value([final['unit_tests_passed'], final['unit_tests_failed'], final['unit_tests_errors']])}  # passed, failed, errors",
                    f"dependents = {value([final['dependents_passed'], final['dependents_failed']])}  # passed, failed",
                ]
            if name in rescore:
                out.append(f"reproduction = {value(rescore[name])}")
            out.append("")
            for a in run.get("attempt", []):
                out += ["[[run.attempt]]", f"n = {a['n']}", f"wrote_module = {value(a['wrote_module'])}"]
                if a["wrote_module"]:
                    out += [
                        f"evaluations = {value([a['evaluations_passed'], a['evaluations_failed'], a['evaluations_errors']])}  # passed, failed, errors",
                    ]
                    scores = record.parent / f"evaluations-{a['n']}.txt"
                    listed = failing(scores)
                    out.append(f"failing = {value(listed)}")
                    if not listed and a["evaluations_errors"]:
                        # pytest stopped before it collected a test (the candidate does not import)
                        out.append(f"error = {value(last_error(scores))}")
                else:
                    out.append(f"candidate_class = {value(a['candidate_class'])}")
                out.append("")
    (HERE / "summary.toml").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
