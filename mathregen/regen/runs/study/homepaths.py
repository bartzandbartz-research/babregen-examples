# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
"""The home directory in the archive, clause (13) of regen/decisions/study-protocol.toml.

After the last run and before the coding, the home directory of the run machines is
written as /Users/USER in the archived text files, and no other byte is changed. No
bundle, candidate module or run.toml is touched: if one of them holds the home directory,
the script stops before it changes anything. The directories of the two human steps
(gate/, coding/) are not read. A changed sessions.jsonl binds recorded hashes: for every
session whose request held the home directory, the prompt_sha256 of run.toml is the hash of
the prompt before the replacement, and it is listed.

Usage, from mathregen/ of the clone, on a machine whose home directory is that of the run
machines:

    .venv/bin/python regen/runs/study/homepaths.py [--dry-run]

Writes homepaths.toml next to this file: the changed files, and the bound hashes. Standard
library only.
"""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = str(Path.home()).encode()
USER = b"/Users/USER"
SKIPPED_DIRS = {"gate", "coding"}


def protected(path: Path) -> bool:
    """A bundle, a candidate module or a run record: never changed."""
    return path.name in ("bundle.md", "run.toml") or path.suffix == ".py"


def main() -> None:
    dry = "--dry-run" in sys.argv[1:]
    hits = [
        p
        for p in sorted(HERE.rglob("*"))
        if p.is_file()
        and p.relative_to(HERE).parts[0] not in SKIPPED_DIRS
        and p.name != "homepaths.toml"
        and HOME in p.read_bytes()
    ]
    stop = [p for p in hits if protected(p)]
    if stop:
        sys.exit(
            "STOP: the home directory is in a protected file: "
            + ", ".join(p.relative_to(HERE).as_posix() for p in stop)
        )
    bound = []
    for path in hits:
        if path.name != "sessions.jsonl":
            continue
        for line in path.read_bytes().splitlines():
            if HOME not in line:
                continue
            entry = json.loads(line)
            if str(Path.home()) in json.dumps(entry["request"], ensure_ascii=False):
                bound.append((path, entry["session"]["n"], entry["session"]["prompt_sha256"]))
    out = [
        "# Written by homepaths.py; see its docstring.",
        f"files_changed = {len(hits)}",
        "",
    ]
    for path in hits:
        before = path.read_bytes()
        after = before.replace(HOME, USER)
        out += [
            "[[file]]",
            f'path = "{path.relative_to(HERE).as_posix()}"',
            f"occurrences = {before.count(HOME)}",
            f'sha256_before = "{hashlib.sha256(before).hexdigest()}"',
            f'sha256_after = "{hashlib.sha256(after).hexdigest()}"',
            "",
        ]
        if not dry:
            path.write_bytes(after)
    for path, n, digest in bound:
        out += [
            "[[bound_hash]]",
            f'file = "{path.parent.relative_to(HERE).as_posix()}/run.toml"',
            f'key = "session {n} prompt_sha256"',
            f'value = "{digest}"',
            f'binds = "the prompt of session {n} in {path.relative_to(HERE).as_posix()}, before the replacement"',
            "",
        ]
    text = "\n".join(out)
    if dry:
        print(text)
    else:
        (HERE / "homepaths.toml").write_text(text, encoding="utf-8")
        print(f"{len(hits)} files changed, {len(bound)} bound hashes")


if __name__ == "__main__":
    main()
