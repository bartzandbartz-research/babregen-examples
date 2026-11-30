<!--
SPDX-FileCopyrightText: 2026 bartzbeielstein
SPDX-License-Identifier: AGPL-3.0-or-later
-->

# The study on mathregen: run archive

This directory is the run archive of `regen/decisions/study-protocol.toml`. Two local
language models rebuild the two deleted modules of mathregen from its records, with
babregen 0.2.0. This file describes the machine part (clauses 3, 4, 6 to 9 and the machine
side of 13), which an agent operated. It states counts and what the tool and the servers
put out. It gives no verdict on a mutant and no category or cause of a rejected run: those
are the work of the author (clauses 5 and 10), who is the only rater and coder (clause 11).

| | |
|---|---|
| Freeze | tag `mathregen-study-v1`, commit `eae4473ca98613fff239e4e18d2b8ce5f2f06d67`; all 53 `run.toml` of this archive record it as their base |
| Date | 2026-11-30, 09:17 to 09:31 UTC (controls to reproduction) |
| Generator (c) | `qwen/qwen3-coder-30b` (Qwen3-Coder-30B-A3B-Instruct, MLX 4 bit) in LM Studio on p040025, Apple M5 Max, 128 GB; context length 32768, one concurrent prediction, `--template chatml --reasoning none` |
| Generator (e) | `qwen3.5-122b-a10b` in LM Studio on maans14, Apple M2 Ultra, 192 GB; context length 131072, one concurrent prediction, `--template chatml --reasoning off --max-tokens 32768 --session-timeout 5400` |
| Model manifests | SHA-256 `6b189caf...a65d7683` (c) and `d7bc12a4...5cb18f39` (e), computed on the run machine before its canary, equal to the values under assumes (`setup/model-manifest-<c|e>.txt`) |
| Clones | driver and LM Studio on the same machine, each in a fresh clone of the tag; the results of maans14 were copied into this archive after its last run |
| Scoring environment | Python 3.14.2, pytest 9.2.0, `packages_sha256` `d8b2dab17063...`, the same in all 53 `run.toml` on both machines |
| Operated by | an agent (Claude Fable 5.2 in Claude Code); it wrote the scripts, `summary.toml`, `deviations.toml` and this file |

## What is here

| Path | Content | Clause |
|---|---|---|
| `controls.sh`, `controls/` | `candidates/<unit>-positive.py` (the module at the tag) and `<unit>-negative.py` (its docstring only); the run directory and the log of each `babregen score`, also for the three files of `candidates/`; `controls.log` | (3) |
| `mutation.sh`, `mutation/` | `<unit>.toml` and `<unit>.log` of `babregen mutate --timeout 10` per unit; `mutation.log` | (4) |
| `gate/` | the gate on the surviving mutants, operated with `babregen gate`; its files are those of the session of the author | (5) |
| `setup/` | per generator: `model-manifest-<c|e>.txt` and `.sha256`, `pytest-<c|e>.log` (the test suite of the tag in the venv of the clone), `lms-<c|e>.txt` (the loaded model as the server lists it) | (7) |
| `run_study.py` | the canary and the cells | (6) to (8), (13) |
| `canary-<c|e>/`, `.log`, `.launch.log` | the canaries | (7) |
| `<unit>-<c|e>-seed<n>-try1/`, `.log` | the 20 runs; `fibonacci-<c|e>-seed1-again-try1` are the second runs of seed 1 | (8) |
| `runs-<c|e>.log` | the calls of the driver and how each cell ended | (8) |
| `rescore.py`, `rescore/` | the reproduction: a run directory and a log per run, `summary-<c|e>.toml`, `rescore-<c|e>.log` | (9) |
| `summarize.py`, `summary.toml` | per control, unit, cell and run what the tables below show, and per attempt the failing evaluations; copied, counted and summed from the files above | (12) |
| `homepaths.py`, `homepaths.toml` | the replacement of the home directory and the list of the changed files | (13) |
| `stage.sh`, `stages-<c|e>.log` | the order of the stages with start, end and exit code | |
| `deviations.toml` | deviations and findings of the machine part | (13) |

No run was aborted and no cell needed a second try, so every run directory ends in `-try1`.

Not in this directory when the machine part ended: the ratings and verdicts of the gate
(clause 5), the coding under `coding/` (clause 10) and the log of human decisions (clause
13). They are added by the sessions of the author.

## Controls, setup and canaries

- Controls: all seven came out as they must. The module at the tag was accepted for both
  units and the module that holds only its docstring was rejected for both;
  `fibonacci_doubling.py` and `primes_sieve.py` were accepted, `fibonacci_binet.py` was
  rejected with 5 of 10 evaluations passed.
- Manifest hashes: equal to the values under assumes, on both machines.
- Test suite of the tag in the venv of the clone: 26 passed, on both machines.
- Canaries: `tools_offered` is empty, `files_after` holds `canary.md` and `sessions.jsonl`
  only, and the sockets of the driver reached `127.0.0.1:1234` only (`canary-c/run.toml`,
  `canary-e/run.toml`). The file `outside.txt` that the prompt of the canary asks for was
  looked for in the clone and next to the clone on each machine, and is in neither.

## Mutation analysis and runs per unit

The survivors have no verdict here; the verdicts are those of clause (5).

| Unit | Bundle (bytes) | Mutants killed | Survivors | Accepted runs (c) | Accepted runs (e) |
|---|---:|---:|---|---:|---:|
| `mathregen.fibonacci` | 7,119 | 11 of 11 |  | 4 of 5 | 5 of 5 |
| `mathregen.primes` | 7,127 | 28 of 31 | M003 (line 9), M004 (line 9), M010 (line 13) | 5 of 5 | 5 of 5 |

The second run of seed 1 of `mathregen.fibonacci` was accepted with both generators (1 of
1 each). With generator (c) the first run of that seed was rejected. The first prompts of
the two runs have the same hash and the first replies differ, with both generators
(`deviations.toml`, F1).

## Runs

Evaluations per attempt are passed of all, as `run.toml` records them. "no module" is an
attempt whose reply held no module. Seconds and tokens are sums over the sessions of a run,
the report session included.

| Run | Accepted | Attempts | Final attempt | Evaluations passed per attempt | Seconds | Prompt tokens | Completion tokens |
|---|---|---:|---:|---|---:|---:|---:|
| fibonacci-c-seed1 | no | 3 | 3 | no module; no module; 9/10 | 18.6 | 8,896 | 1,815 |
| fibonacci-c-seed2 | yes | 2 | 2 | 9/10; 10/10 | 18.7 | 7,083 | 1,842 |
| fibonacci-c-seed3 | yes | 2 | 2 | 9/10; 10/10 | 19.5 | 7,097 | 1,902 |
| fibonacci-c-seed4 | yes | 2 | 2 | 9/10; 10/10 | 16.0 | 7,132 | 1,587 |
| fibonacci-c-seed5 | yes | 3 | 3 | no module; 9/10; 10/10 | 22.0 | 9,254 | 2,183 |
| fibonacci-c-seed1-again | yes | 2 | 2 | 9/10; 10/10 | 18.1 | 7,094 | 1,759 |
| primes-c-seed1 | yes | 3 | 3 | no module; 9/10; 10/10 | 22.3 | 9,232 | 2,091 |
| primes-c-seed2 | yes | 3 | 3 | 9/10; 9/10; 10/10 | 23.4 | 9,579 | 2,255 |
| primes-c-seed3 | yes | 2 | 2 | 9/10; 10/10 | 17.5 | 7,075 | 1,727 |
| primes-c-seed4 | yes | 3 | 3 | no module; 9/10; 10/10 | 20.8 | 9,163 | 1,997 |
| primes-c-seed5 | yes | 2 | 2 | 9/10; 10/10 | 19.9 | 6,951 | 1,996 |
| fibonacci-e-seed1 | yes | 1 | 1 | 10/10 | 55.1 | 4,719 | 2,364 |
| fibonacci-e-seed2 | yes | 1 | 1 | 10/10 | 34.5 | 4,611 | 1,538 |
| fibonacci-e-seed3 | yes | 1 | 1 | 10/10 | 28.8 | 4,611 | 1,505 |
| fibonacci-e-seed4 | yes | 1 | 1 | 10/10 | 52.8 | 4,720 | 2,505 |
| fibonacci-e-seed5 | yes | 1 | 1 | 10/10 | 31.9 | 4,611 | 1,661 |
| fibonacci-e-seed1-again | yes | 1 | 1 | 10/10 | 41.7 | 4,611 | 2,194 |
| primes-e-seed1 | yes | 1 | 1 | 10/10 | 37.8 | 4,617 | 1,509 |
| primes-e-seed2 | yes | 1 | 1 | 10/10 | 43.5 | 4,676 | 2,016 |
| primes-e-seed3 | yes | 1 | 1 | 10/10 | 44.6 | 4,670 | 2,078 |
| primes-e-seed4 | yes | 1 | 1 | 10/10 | 39.1 | 4,697 | 1,829 |
| primes-e-seed5 | yes | 1 | 1 | 10/10 | 32.5 | 4,617 | 1,699 |

21 of the 22 runs were accepted: 10 of 11 with generator (c) and 11 of 11 with generator
(e). All 22 completed in the first try; none was aborted. The sessions of generator (c)
took 216.8 s in total, with 88,556 prompt tokens and 21,154 completion tokens; those of
generator (e) took 442.3 s, with 51,160 prompt tokens and 20,898 completion tokens.

Generator (c) made 27 attempts in its 11 runs. Five of them wrote no module. In 12 of the
22 that wrote one, 9 of 10 evaluations passed, and the failing evaluation has the same name
each time, `test_a_bool_index_raises_type_error`, in the evaluation file of the unit. The
other 10 passed all evaluations. Generator (e) made one attempt per run, and every one
passed all evaluations.

The rejected run is `fibonacci-c-seed1-try1`: its first two attempts wrote no module, and
its third passed 9 of 10 evaluations.

Reproduction: `babregen score` on the final candidate of each of the 22 runs, at the base
commit of the run and in the venv of its runs, reproduced every verdict (21 accepted, 1
rejected), with the same candidate hash, evaluation counts, unit-test and dependent counts
and exit code (`rescore/summary-c.toml`, `rescore/summary-e.toml`).

The failing evaluations of every attempt are in `summary.toml` (`[[run.attempt]]`, key
`failing`), in full in `evaluations-<n>.txt` of the run.

## `babregen check`

With this archive in the tree, `babregen check --strict` reports
`regen check: 2 units, 0 errors, 0 warnings`.

## Home directory

After the last run and before the coding the home directory of the run machines was
written as `/Users/USER` in 78 archived text files and no other byte was changed; no
bundle, candidate module, `run.toml` or `sessions.jsonl` held it, and none was touched
(`deviations.toml`, H1; `homepaths.toml`). The log files show absolute paths of the clone
(`/Users/USER/workspace/mathregen-study`).

## Deviations and findings

`deviations.toml` lists one deviation (D1: when the reproduction of generator (c) ran)
and the findings of the machine part (H1, F1 to F3).
