"""Variant d of the study of the live layer: the durable evaluations against each fault.

For each fault of ``faults.json`` the durable evaluations of the unit run against a copy
of the package with the fault, as a scheduled run against an installed package would.
A failed evaluation names its intent items through the unit record, without a model.

    uv run python live/run_evaluations.py
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent


def main() -> int:
    plan = json.loads((HERE / "faults.json").read_text(encoding="utf-8"))
    print(
        "| fault | truth | failed evaluations | intent items of the failed evaluations | truth found |"
    )
    print("|---|---|---|---|---|")
    for fault in plan["faults"]:
        record = tomllib.loads(
            (PROJECT / f"regen/units/{fault['module']}.toml").read_text(
                encoding="utf-8"
            )
        )
        owner = {
            name: item["id"]
            for item in record["intent"]
            for name in item["evaluations"]
        }
        text = (PROJECT / f"src/mathregen/{fault['module']}.py").read_text(
            encoding="utf-8"
        )
        for old, new in fault["edits"]:
            text = text.replace(old, new)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "src"
            shutil.copytree(PROJECT / "src", source)
            (source / f"mathregen/{fault['module']}.py").write_text(
                text, encoding="utf-8"
            )
            done = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "-p",
                    "no:cacheprovider",
                    "-rf",
                    *record["evaluations"],
                ],
                cwd=PROJECT,
                env=dict(os.environ, PYTHONPATH=str(source)),
                capture_output=True,
                text=True,
                check=False,  # a failed evaluation is the result
            )
        failed = sorted(
            set(re.findall(r"^FAILED \S+::(\w+)", done.stdout, re.MULTILINE))
        )
        items = sorted({owner.get(name, "?") for name in failed})
        found = (
            "-" if not fault["intent"] else str(bool(set(items) & set(fault["intent"])))
        )
        print(
            f"| {fault['id']} | {', '.join(fault['intent']) or '-'} | {len(failed)} "
            f"| {', '.join(items) or '-'} | {found} |"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
