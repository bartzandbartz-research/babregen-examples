#!/bin/sh
# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
# Mutation analysis of clause (4) of regen/decisions/study-protocol.toml: the two units at
# the tag, with a time limit of 10 seconds per evaluation run, one report and one log each.
# The exit codes 0 and 1 of `babregen mutate` are results, 2 stops the study: this script
# then ends with 2. The verdicts of clause (5) are no part of it. Run from mathregen/ of a
# clone of the tag.
set -u
OUT=regen/runs/study/mutation
mkdir -p "$OUT"
bad=0
for unit in fibonacci primes; do
  .venv/bin/babregen mutate "mathregen.$unit" --timeout 10 --out "$OUT/$unit.toml" > "$OUT/$unit.log" 2>&1
  code=$?
  echo "$unit: exit $code $(grep -m1 '^planted' "$OUT/$unit.toml") $(grep -m1 '^killed' "$OUT/$unit.toml")"
  [ "$code" = 0 ] || [ "$code" = 1 ] || bad=2
done
exit $bad
