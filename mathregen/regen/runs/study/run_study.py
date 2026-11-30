# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The canary and the runs of regen/decisions/study-protocol.toml.

Clause (6) fixes the generators and the options, (7) the canary, (8) the cells and the
tries, (13) the names. Usage, from mathregen/ of a clone of the freeze tag, with the model
of the generator loaded in LM Studio with the context length of clause (6) and one
concurrent prediction:

    python regen/runs/study/run_study.py c|e canary|runs [--dry-run]

Each generator runs on one machine; the letter selects the generator and its options. A
try that already has a run.toml is read, not run again. The script changes nothing outside
regen/runs/study/.
"""

import socket
import subprocess
import sys
import tomllib
from pathlib import Path

# Clause (6).
COMMON = [
    "--template", "chatml",
    "--attempts", "3",
    "--temperature", "0.7",
    "--top-p", "0.8",
    "--top-k", "20",
    "--score-timeout", "120",
    "--protocol", "study-protocol",
]  # fmt: skip
GENERATORS = {
    "c": {
        "model": "qwen/qwen3-coder-30b",
        "sha256": "6b189cafac4813766f88107e601855a267017432f11d319bb0cfde94a65d7683",
        "options": ["--reasoning", "none", "--context-length", "32768"],
    },
    "e": {
        "model": "qwen3.5-122b-a10b",
        "sha256": "d7bc12a483079e6688ac41c40e23adf1be573bd588ca1d5c7d4582ed5cb18f39",
        "options": [
            "--reasoning", "off",
            "--context-length", "131072",
            "--max-tokens", "32768",
            "--session-timeout", "5400",
        ],
    },
}  # fmt: skip
# Clauses (2) and (8).
UNITS = ["fibonacci", "primes"]
SEEDS = [1, 2, 3, 4, 5]
REPEATED = ("fibonacci", 1)
CANARY_UNIT = "fibonacci"
# Clause (8): a cell with one of these abort classes is repeated with the same seed, at
# most three tries; the stopping classes, and a class that the clause does not name, stop
# the runs of the generator.
REPEATING = {"network", "timeout", "bad_json", "context", "interrupted"}
STOPPING = {"internal", "egress", "model_mismatch"}
TRIES = 3

ROOT = Path.cwd()
ARCHIVE = ROOT / "regen" / "runs" / "study"
HOST = socket.gethostname().split(".")[0]  # clause (6): the name of the machine


def command(letter: str, unit: str, seed: int, out: Path, canary: bool) -> list[str]:
    """The call of the driver for one try."""
    generator = GENERATORS[letter]
    call = [
        str(Path(sys.executable).parent / "babregen"),
        "local",
        f"mathregen.{unit}",
        "--model", generator["model"],
        "--model-sha256", generator["sha256"],
        *generator["options"],
        *COMMON,
        "--seed", str(seed),
        "--host", HOST,
        "--out", str(out.relative_to(ROOT)),
    ]  # fmt: skip
    return call + (["--canary"] if canary else [])


def attempt(
    letter: str, unit: str, seed: int, out: Path, canary: bool, dry: bool
) -> dict:
    """Run one try, unless its run.toml exists, and return the run record."""
    record = out / "run.toml"
    if not record.is_file():
        call = command(letter, unit, seed, out, canary)
        print("$ " + " ".join(call), flush=True)
        if dry:
            return {"status": "dry-run"}
        with open(f"{out}.log", "ab") as log:
            code = subprocess.run(
                call, stdout=log, stderr=subprocess.STDOUT, check=False
            ).returncode
        print(f"  exit code {code}", flush=True)
    if not record.is_file():
        sys.exit(
            f"STOP: {out.name} was refused before its first session; see {out}.log"
        )
    with open(record, "rb") as handle:
        return tomllib.load(handle)


def repeats(kind: str) -> bool:
    """Whether clause (8) repeats a cell after an abort of this class."""
    return kind in REPEATING or kind.startswith("http_")


def cell(letter: str, name: str, unit: str, seed: int, dry: bool) -> str:
    """Run the tries of one cell and return how the cell ended."""
    classes: list[str] = []
    for k in range(1, TRIES + 1):
        run = attempt(letter, unit, seed, ARCHIVE / f"{name}-try{k}", False, dry)
        if run["status"] == "dry-run":
            return "dry-run"
        if run["status"] == "completed":
            return f"completed in try {k}, accepted = {str(run['accepted']).lower()}"
        kind = str(run.get("abort_class", "unknown"))
        classes.append(kind)
        print(f"  {name}-try{k} aborted: {kind}", flush=True)
        if kind in STOPPING or not repeats(kind):
            sys.exit(f"STOP: {name}-try{k} aborted with class {kind}; clause (8)")
    return "tries used up (" + ", ".join(classes) + "), counted as not accepted"


def main() -> None:
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in GENERATORS or args[1] not in ("canary", "runs"):
        sys.exit(__doc__)
    letter, what, dry = args[0], args[1], "--dry-run" in args[2:]
    if not (ROOT / "regen" / "decisions" / "study-protocol.toml").is_file():
        sys.exit("start this script in mathregen/ of a clone of the freeze tag")
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    if what == "canary":
        out = ARCHIVE / f"canary-{letter}"
        run = attempt(letter, CANARY_UNIT, 1, out, True, dry)
        print(f"canary-{letter}: {run['status']}", flush=True)
        return
    cells = [(f"{u}-{letter}-seed{s}", u, s) for u in UNITS for s in SEEDS]
    unit, seed = REPEATED
    cells.append((f"{unit}-{letter}-seed{seed}-again", unit, seed))
    for name, unit, seed in cells:
        print(f"{name}: {cell(letter, name, unit, seed, dry)}", flush=True)
    print(f"all {len(cells)} cells have ended", flush=True)


if __name__ == "__main__":
    main()
