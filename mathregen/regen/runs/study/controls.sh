#!/bin/sh
# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
# Controls of clause (3) of regen/decisions/study-protocol.toml, at the tag: for each unit
# the module as it is at the tag must be accepted and a module that holds only its
# docstring must be rejected; of the three files in candidates/, fibonacci_doubling.py and
# primes_sieve.py must be accepted and fibonacci_binet.py must be rejected. Run from
# mathregen/ of a clone of the tag. The exit code is 0 only if all seven controls came out
# as they must.
set -u
TAG=mathregen-study-v1
OUT=regen/runs/study/controls
mkdir -p "$OUT/candidates"
bad=0
control() {  # NAME UNIT FILE WANT
  .venv/bin/babregen score "mathregen.$2" "$3" --base "$TAG" --out "$OUT/$1" > "$OUT/$1.log" 2>&1
  code=$?
  verdict=$(grep -m1 "^accepted" "$OUT/$1/run.toml")
  echo "$1: exit $code $verdict"
  [ "$verdict" = "accepted = $4" ] || bad=1
}
for unit in fibonacci primes; do
  git show "$TAG:./src/mathregen/$unit.py" > "$OUT/candidates/$unit-positive.py"
  .venv/bin/python -c "import ast,sys; d=ast.get_docstring(ast.parse(open(sys.argv[1]).read())); open(sys.argv[2],'w').write(chr(34)*3+d+chr(34)*3+chr(10))" \
    "$OUT/candidates/$unit-positive.py" "$OUT/candidates/$unit-negative.py"
  control "$unit-positive" "$unit" "$OUT/candidates/$unit-positive.py" true
  control "$unit-negative" "$unit" "$OUT/candidates/$unit-negative.py" false
done
control fibonacci_doubling fibonacci candidates/fibonacci_doubling.py true
control primes_sieve primes candidates/primes_sieve.py true
control fibonacci_binet fibonacci candidates/fibonacci_binet.py false
exit $bad
