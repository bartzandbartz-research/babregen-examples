#!/bin/sh
# SPDX-FileCopyrightText: 2026 bartzbeielstein
# SPDX-License-Identifier: AGPL-3.0-or-later
# The stages of the machine part of regen/decisions/study-protocol.toml, started from
# mathregen/ of a clone of the tag mathregen-study-v1. Every stage writes its start, end and
# exit code to regen/runs/study/stages-<letter>.log, and a stage that does not end with 0
# stops the chain. Usage: sh regen/runs/study/stage.sh LETTER STAGE...
#   LETTER    c or e, the generator of clause (6) that this machine runs
#   controls  clause (3)          mutation  clause (4)   (once, on one machine)
#   manifest  clause (7): the manifest of the model folder as docs/drivers.qmd of babregen
#             defines it, compared with the value under assumes
#   pytest    clause (7): the test suite of the tag in the venv of the clone
#   canary    clause (7)          runs      clause (8)          rescore   clause (9)
set -u
A=regen/runs/study
PATH="$HOME/.local/bin:$PATH"
letter=$1; shift
case "$letter" in
  c) MODEL_DIR="$HOME/.lmstudio/models/lmstudio-community/Qwen3-Coder-30B-A3B-Instruct-MLX-4bit"
     EXPECTED=6b189cafac4813766f88107e601855a267017432f11d319bb0cfde94a65d7683 ;;
  e) MODEL_DIR="$HOME/.lmstudio/models/mlx-community/Qwen3.5-122B-A10B-4bit"
     EXPECTED=d7bc12a483079e6688ac41c40e23adf1be573bd588ca1d5c7d4582ed5cb18f39 ;;
  *) echo "the first argument is the generator, c or e"; exit 2 ;;
esac
LOG="$A/stages-$letter.log"
stamp() { date -u +%Y-%m-%dT%H:%M:%SZ; }
mkdir -p "$A/setup"
for stage in "$@"; do
  echo "== $(stamp) $stage start" >> "$LOG"
  case "$stage" in
    pytest)   .venv/bin/python -m pytest tests/ -q -p no:cacheprovider > "$A/setup/pytest-$letter.log" 2>&1; code=$? ;;
    controls) mkdir -p "$A/controls"; sh "$A/controls.sh" > "$A/controls/controls.log" 2>&1; code=$? ;;
    mutation) mkdir -p "$A/mutation"; sh "$A/mutation.sh" > "$A/mutation/mutation.log" 2>&1; code=$? ;;
    manifest) out="$PWD/$A/setup"
              (cd "$MODEL_DIR" && find . -maxdepth 1 -type f ! -name '.*' ! -name README.md \
                | sed 's|^\./||' | LC_ALL=C sort | tr '\n' '\0' | xargs -0 shasum -a 256) > "$out/model-manifest-$letter.txt"
              (cd "$out" && shasum -a 256 "model-manifest-$letter.txt" > "model-manifest-$letter.sha256")
              got=$(cut -d' ' -f1 "$out/model-manifest-$letter.sha256")
              if [ "$got" = "$EXPECTED" ]; then echo "equal to the value under assumes" >> "$out/model-manifest-$letter.sha256"; code=0
              else echo "DIFFERS from the value under assumes: $EXPECTED" >> "$out/model-manifest-$letter.sha256"; code=1; fi ;;
    canary)   .venv/bin/python "$A/run_study.py" "$letter" canary > "$A/canary-$letter.launch.log" 2>&1; code=$? ;;
    runs)     .venv/bin/python "$A/run_study.py" "$letter" runs > "$A/runs-$letter.log" 2>&1; code=$? ;;
    rescore)  mkdir -p "$A/rescore"; .venv/bin/python "$A/rescore.py" "$letter" > "$A/rescore/rescore-$letter.log" 2>&1; code=$? ;;
    *)        echo "unknown stage $stage" >> "$LOG"; exit 2 ;;
  esac
  echo "== $(stamp) $stage exit $code" >> "$LOG"
  [ "$code" = 0 ] || exit "$code"
done
