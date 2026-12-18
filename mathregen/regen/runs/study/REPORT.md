# Report of the study `regen/runs/study`

## Protocol and freeze

| item | value |
|:--|:--|
| study directory | `regen/runs/study` |
| protocol record | `my-study` |
| title of the record | A study on mathregen: one local model, twenty seeds for each unit, one rater |
| approved by | bartzbeielstein |
| base commit | `1be62215370461a7b89768ac29c1333b58c406a0` |
| tags on the base commit | `my-study-v1` |
| babregen | `0.28.1` |
| generator | `qwen4-35b-a3b`, SHA-256 `f471cd0986419792f35f7f8459f710490375c91eec7960a3a72bbde8fd50b88b` |
| context length | `32768` |
| first and last time of a run | 2026-12-18T11:07:36Z to 2026-12-18T11:27:51Z |

0 files outside `regen/runs/study` changed between the base commit `1be622153704` and HEAD. This is a fact of the repository. The report does not know whether the protocol record allows the change.

The study answers four research questions. Each section below that answers one opens with a line that names it.

- RQ1: Which part of a unit record can the tool draft from the code and which part is left to the maintainer to author or approve? Answered in: `Drafts of the unit records`.
- RQ2: Do the durable evaluations of a unit notice a wrong implementation and what do the mutants that survive mean? Answered in: `Mutation analysis`, `Gate on the surviving mutants`.
- RQ3: Can a local open-weight language model rebuild a deleted module from the records, with up to two repairs, under a protocol fixed in advance? Answered in: `Runs and reproduction`.
- RQ4: What does a rejected run show about the records and about the generator? Answered in: `Coding of the rejected runs`.

## Drafts of the unit records

Research question RQ1: Which part of a unit record can the tool draft from the code and which part is left to the maintainer to author or approve?

The record of each unit is deleted on a temporary checkout of the base commit, `babregen unit` drafts it anew, and the draft is compared with the record field by field. No model and no person takes part, and the working tree is not changed.

| unit | public names | dependencies | dependent files | test files | notes | intent items | lines |
|:--|:--|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | same | same | 5 of 5 | 2 of 2 | 0 of 3 | 0 of 3 | 40 of 69 |
| mathregen.primes | same | same | 5 of 5 | 2 of 2 | 0 of 3 | 0 of 3 | 40 of 68 |

A cell gives what the draft holds out of what the record holds. The lines below list the check IDs of each draft by level, with the number of findings in brackets, and the files that the draft misses or lists without the record.

- mathregen.fibonacci: errors INTENT01. Warnings COMPACT05 (6), PROV08 (1).
- mathregen.primes: errors INTENT01. Warnings COMPACT05 (6), PROV08 (1).

## Controls

| control | unit | expected | observed | as expected | evaluations passed of run |
|:--|:--|:--|:--|:--|:--|
| fibonacci-negative | mathregen.fibonacci | rejected | rejected | yes | 0/1 |
| fibonacci-positive | mathregen.fibonacci | accepted | accepted | yes | 10/10 |
| fibonacci_binet | mathregen.fibonacci | rejected | rejected | yes | 5/10 |
| fibonacci_doubling | mathregen.fibonacci | accepted | accepted | yes | 10/10 |
| primes-negative | mathregen.primes | rejected | rejected | yes | 0/1 |
| primes-positive | mathregen.primes | accepted | accepted | yes | 10/10 |
| primes_sieve | mathregen.primes | accepted | accepted | yes | 10/10 |

A control whose name ends in `-positive` must be accepted and one whose name ends in `-negative` must be rejected. For any other control the protocol record states the expectation.

## Mutation analysis

Research question RQ2: Do the durable evaluations of a unit notice a wrong implementation and what do the mutants that survive mean?

| unit | mutants | killed | survived | mutation score | survivors | baseline evaluations passed | killed by the time limit |
|:--|:--|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | 11 | 11 | 0 | 100.0% | - | 10 | 0 |
| mathregen.primes | 31 | 28 | 3 | 90.3% | M003, M004, M010 | 10 | 7 |

![Mutants of each unit, killed and surviving.](figures/mutation.svg)

| unit | mutant | line | operator | original | changed |
|:--|:--|:--|:--|:--|:--|
| mathregen.primes | M003 | 9 | return | `return False` | `return None` |
| mathregen.primes | M004 | 9 | constant | `False` | `True` |
| mathregen.primes | M010 | 13 | return | `return False` | `return None` |

## Runs and reproduction

Research question RQ3: Can a local open-weight language model rebuild a deleted module from the records, with up to two repairs, under a protocol fixed in advance?

| unit | runs | accepted | rejected | aborted or no module | accepted of completed |
|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | 21 | 21 | 0 | 0 | 21 of 21 |
| mathregen.primes | 20 | 20 | 0 | 0 | 20 of 20 |
| all | 41 | 41 | 0 | 0 | 41 of 41 |

Outcome of the runs of each unit by attempt. An aborted try has no verdict. Seconds and tokens are summed over the sessions of the runs that record them, and `-` stands for a unit none of whose runs records them.

| unit | accepted at the first attempt | accepted after a repair | rejected | no module | aborted tries | attempts in total | seconds in total | input tokens | output tokens | distinct final modules |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | 21 | 0 | 0 | 0 | - | 21 | 460.0 | 97989 | 42225 | 13 of 21 |
| mathregen.primes | 20 | 0 | 0 | 0 | - | 20 | 599.6 | 98830 | 55119 | 20 of 20 |
| all | 41 | 0 | 0 | 0 | - | 41 | 1059.6 | 196819 | 97344 | 33 of 41 |

![Runs of the generator for each unit, by verdict.](figures/runs.svg)

![Completed runs by the number of attempts they made.](figures/attempts.svg)

Canary: `canary` completed. Reproduction of the runs with a verdict: 41 reproduced, 0 differ, 0 not scored again.

The plan names 1 repetition: mathregen.fibonacci seed 1. A second completed run of such a seed is no deviation.

Each completed run after the first completed run of its unit and seed is compared with that first run, the one that started first. `yes` says that the two records agree and `no` that they differ. `-` says that a record does not hold the value.

| unit | seed | run | repetition | same first prompt | same first reply | same final module | same verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | 1 | fibonacci-seed1-try1 | fibonacci-seed1-again-try1 | yes | yes | yes | yes |

| run | unit | seed | status | verdict | attempts | evaluations passed of run | seconds | input tokens | output tokens | reproduction |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| fibonacci-seed1-again-try1 | mathregen.fibonacci | 1 | completed | accepted | 1 | 10/10 | 19.3 | 4658 | 1746 | reproduced |
| fibonacci-seed1-try1 | mathregen.fibonacci | 1 | completed | accepted | 1 | 10/10 | 20.5 | 4658 | 1746 | reproduced |
| fibonacci-seed2-try1 | mathregen.fibonacci | 2 | completed | accepted | 1 | 10/10 | 27.6 | 4656 | 2527 | reproduced |
| fibonacci-seed3-try1 | mathregen.fibonacci | 3 | completed | accepted | 1 | 10/10 | 24.3 | 4663 | 2187 | reproduced |
| fibonacci-seed4-try1 | mathregen.fibonacci | 4 | completed | accepted | 1 | 10/10 | 18.0 | 4658 | 1714 | reproduced |
| fibonacci-seed5-try1 | mathregen.fibonacci | 5 | completed | accepted | 1 | 10/10 | 24.4 | 4687 | 2182 | reproduced |
| fibonacci-seed6-try1 | mathregen.fibonacci | 6 | completed | accepted | 1 | 10/10 | 21.9 | 4658 | 2103 | reproduced |
| fibonacci-seed7-try1 | mathregen.fibonacci | 7 | completed | accepted | 1 | 10/10 | 25.5 | 4658 | 2443 | reproduced |
| fibonacci-seed8-try1 | mathregen.fibonacci | 8 | completed | accepted | 1 | 10/10 | 19.6 | 4658 | 1739 | reproduced |
| fibonacci-seed9-try1 | mathregen.fibonacci | 9 | completed | accepted | 1 | 10/10 | 21.1 | 4658 | 2018 | reproduced |
| fibonacci-seed10-try1 | mathregen.fibonacci | 10 | completed | accepted | 1 | 10/10 | 23.8 | 4658 | 2282 | reproduced |
| fibonacci-seed11-try1 | mathregen.fibonacci | 11 | completed | accepted | 1 | 10/10 | 23.3 | 4658 | 2115 | reproduced |
| fibonacci-seed12-try1 | mathregen.fibonacci | 12 | completed | accepted | 1 | 10/10 | 21.1 | 4683 | 1881 | reproduced |
| fibonacci-seed13-try1 | mathregen.fibonacci | 13 | completed | accepted | 1 | 10/10 | 18.6 | 4687 | 1763 | reproduced |
| fibonacci-seed14-try1 | mathregen.fibonacci | 14 | completed | accepted | 1 | 10/10 | 23.2 | 4663 | 2216 | reproduced |
| fibonacci-seed15-try1 | mathregen.fibonacci | 15 | completed | accepted | 1 | 10/10 | 21.0 | 4686 | 1881 | reproduced |
| fibonacci-seed16-try1 | mathregen.fibonacci | 16 | completed | accepted | 1 | 10/10 | 25.0 | 4656 | 2284 | reproduced |
| fibonacci-seed17-try1 | mathregen.fibonacci | 17 | completed | accepted | 1 | 10/10 | 20.8 | 4688 | 1889 | reproduced |
| fibonacci-seed18-try1 | mathregen.fibonacci | 18 | completed | accepted | 1 | 10/10 | 20.0 | 4662 | 1800 | reproduced |
| fibonacci-seed19-try1 | mathregen.fibonacci | 19 | completed | accepted | 1 | 10/10 | 21.3 | 4658 | 1926 | reproduced |
| fibonacci-seed20-try1 | mathregen.fibonacci | 20 | completed | accepted | 1 | 10/10 | 19.7 | 4678 | 1783 | reproduced |
| primes-seed1-try1 | mathregen.primes | 1 | completed | accepted | 1 | 10/10 | 25.8 | 4746 | 2486 | reproduced |
| primes-seed2-try1 | mathregen.primes | 2 | completed | accepted | 1 | 10/10 | 32.7 | 4860 | 2994 | reproduced |
| primes-seed3-try1 | mathregen.primes | 3 | completed | accepted | 1 | 10/10 | 32.4 | 4756 | 3009 | reproduced |
| primes-seed4-try1 | mathregen.primes | 4 | completed | accepted | 1 | 10/10 | 22.4 | 4768 | 2021 | reproduced |
| primes-seed5-try1 | mathregen.primes | 5 | completed | accepted | 1 | 10/10 | 26.2 | 4736 | 2398 | reproduced |
| primes-seed6-try1 | mathregen.primes | 6 | completed | accepted | 1 | 10/10 | 26.2 | 4866 | 2371 | reproduced |
| primes-seed7-try1 | mathregen.primes | 7 | completed | accepted | 1 | 10/10 | 35.1 | 5359 | 3199 | reproduced |
| primes-seed8-try1 | mathregen.primes | 8 | completed | accepted | 1 | 10/10 | 23.9 | 4715 | 2158 | reproduced |
| primes-seed9-try1 | mathregen.primes | 9 | completed | accepted | 1 | 10/10 | 39.4 | 5546 | 3644 | reproduced |
| primes-seed10-try1 | mathregen.primes | 10 | completed | accepted | 1 | 10/10 | 24.9 | 4767 | 2285 | reproduced |
| primes-seed11-try1 | mathregen.primes | 11 | completed | accepted | 1 | 10/10 | 39.9 | 5582 | 3691 | reproduced |
| primes-seed12-try1 | mathregen.primes | 12 | completed | accepted | 1 | 10/10 | 26.7 | 5141 | 2420 | reproduced |
| primes-seed13-try1 | mathregen.primes | 13 | completed | accepted | 1 | 10/10 | 39.4 | 5289 | 3644 | reproduced |
| primes-seed14-try1 | mathregen.primes | 14 | completed | accepted | 1 | 10/10 | 18.2 | 4748 | 1596 | reproduced |
| primes-seed15-try1 | mathregen.primes | 15 | completed | accepted | 1 | 10/10 | 32.5 | 4801 | 2989 | reproduced |
| primes-seed16-try1 | mathregen.primes | 16 | completed | accepted | 1 | 10/10 | 41.4 | 4762 | 3867 | reproduced |
| primes-seed17-try1 | mathregen.primes | 17 | completed | accepted | 1 | 10/10 | 30.9 | 4916 | 2855 | reproduced |
| primes-seed18-try1 | mathregen.primes | 18 | completed | accepted | 1 | 10/10 | 29.7 | 4825 | 2742 | reproduced |
| primes-seed19-try1 | mathregen.primes | 19 | completed | accepted | 1 | 10/10 | 26.8 | 4836 | 2465 | reproduced |
| primes-seed20-try1 | mathregen.primes | 20 | completed | accepted | 1 | 10/10 | 25.1 | 4811 | 2285 | reproduced |

Unit tests, dependents and the control of each run. The counts are those of the final candidate. The control is the original module at the base commit. A value that the record does not hold is shown as `-`.

| run | unit | unit tests passed | unit tests failed | unit tests errors | dependents passed | dependents failed | control evaluations passed | control dependents passed | control dependents failed |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| fibonacci-seed1-again-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed1-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed2-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed3-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed4-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed5-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed6-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed7-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed8-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed9-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed10-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed11-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed12-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed13-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed14-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed15-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed16-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed17-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed18-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed19-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| fibonacci-seed20-try1 | mathregen.fibonacci | 2 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed1-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed2-try1 | mathregen.primes | 0 | 0 | 1 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed3-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed4-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed5-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed6-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed7-try1 | mathregen.primes | 0 | 0 | 1 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed8-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed9-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed10-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed11-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed12-try1 | mathregen.primes | 0 | 0 | 1 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed13-try1 | mathregen.primes | 0 | 0 | 1 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed14-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed15-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed16-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed17-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed18-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed19-try1 | mathregen.primes | 0 | 0 | 1 | 2 | 0 | 10/10 | 2 | 0 |
| primes-seed20-try1 | mathregen.primes | 4 | 0 | 0 | 2 | 0 | 10/10 | 2 | 0 |

| unit | accepted runs | accepted runs with failing or erroring unit tests | accepted runs with failing dependents |
|:--|:--|:--|:--|
| mathregen.fibonacci | 21 | 0 of 21 | 0 of 21 |
| mathregen.primes | 20 | 5 of 20 | 0 of 20 |
| all | 41 | 5 of 41 | 0 of 41 |

Unit tests never affect acceptance. A run is accepted if its evaluations pass without failure, error or skip and no dependent of the final candidate fails.

## Gate on the surviving mutants

Research question RQ2: Do the durable evaluations of a unit notice a wrong implementation and what do the mutants that survive mean?

| unit | gap | output | equivalent |
|:--|:--|:--|:--|
| mathregen.primes | 0 | 0 | 3 |

![Verdicts of the gate, by unit.](figures/verdicts.svg)

| survivor | verdict | what it says |
|:--|:--|:--|
| mathregen.primes M003 | equivalent | no evaluation through the public names can detect the mutant |
| mathregen.primes M004 | equivalent | no evaluation through the public names can detect the mutant |
| mathregen.primes M010 | equivalent | no evaluation through the public names can detect the mutant |

`babregen gate report regen/runs/study/gate` prints every rating in its order, and `babregen gate check regen/runs/study/gate` verifies the files.

## Coding of the rejected runs

Research question RQ4: What does a rejected run show about the records and about the generator?

Not done: there is no `regen/runs/study/coding/`. No run was rejected, so the study has no coding.

## Integrity of the archive

The report recomputes the SHA-256 of the files named below and compares the hashes that the records hold. It opens no file below a directory named `sealed` or `proposals`. A record that holds no hash or no value is counted as not recorded and is no difference. A record that holds a hash is a difference if its file is missing, if several files match, if the file is a symbolic link or lies outside the run directory, or if the file hashes to another value. Where no value is the most common of a group, every record of the group is a difference.

| check | checked | agree | differ | not recorded |
|:--|:--|:--|:--|:--|
| inputs.bundle_sha256: one value for each unit | 41 | 41 | 0 | 0 |
| inputs.module_sha256: one value for each unit | 41 | 41 | 0 | 0 |
| bundle.md hashes to inputs.bundle_sha256 | 41 | 41 | 0 | 0 |
| tool.python: one value in the study | 91 | 91 | 0 | 0 |
| tool.pytest: one value in the study | 91 | 91 | 0 | 0 |
| tool.packages_sha256: one value in the study | 91 | 91 | 0 | 0 |
| kept module of each attempt hashes to attempt.sha256 | 41 | 41 | 0 | 0 |
| final candidate hashes to final.sha256 | 41 | 41 | 0 | 0 |

No difference was found.

### Order in time

| stage | records | earliest started | latest finished |
|:--|:--|:--|:--|
| controls | 7 | 2026-12-18T11:07:36Z | 2026-12-18T11:07:41Z |
| canary | 1 | 2026-12-18T11:08:55Z | 2026-12-18T11:08:58Z |
| runs | 41 | 2026-12-18T11:09:28Z | 2026-12-18T11:27:51Z |
| reproduction | 41 | 2026-12-18T11:29:31Z | 2026-12-18T11:29:52Z |
| first rating of the gate | 7 | 2026-12-18T11:38:47Z | 2026-12-18T11:44:42Z |

For the first rating of the gate, the columns give the earliest and the latest time of a rating. The stages are in the order that the report expects: the controls and the canary before the first run, the runs before the reproduction, and the reproduction before the first rating of the gate.

## Deviations

The rules of this report found no deviation in the files.

The runs were compared with the plan of `regen/ui.toml`: it names 40 runs and 1 repetition. The study holds 41 completed runs.

## Recommendations

Each recommendation comes from a fixed rule and names the finding it rests on, with counts from the files. The priority is a rule too: high if the finding puts a verdict of this study in doubt, stands behind a rejected run or names a promise that no evaluation guards; medium if a step of the study is left or the finding costs attempts without a rejected run; low if nothing is required. The tool acts on none of them: every change is a decision of the maintainer. A change of the records or of the generator is tested by a new study under a new protocol record, and the runs of this study stay as they are.

| no. | priority | where a change is due | files or command |
|:--|:--|:--|:--|
| R1 | low | specification | regen/runs/study/<run>/report.md, regen/units/fibonacci.toml |
| R2 | low | specification | regen/runs/study/<run>/report.md, regen/units/primes.toml |
| R3 | low | code | src/mathregen/primes.py |

The table lists the recommendations by priority, the parts below by place.

### Specification: the records and the durable evaluations

R1, priority low: the gap reports of 21 runs of mathregen.fibonacci name the intent items FIB-3 (21 reports), FIB-2 (17 reports), FIB-1 (15 reports).

- Evidence: a gap report is what the generator wrote about its bundle after the run: the statement of a model, no finding of the judge.
- What to do: Read what the reports say about FIB-3. Decide for each entry whether the bundle is silent, ambiguous or clear, and change a record only where your own reading agrees.
- Files or command: regen/runs/study/<run>/report.md, regen/units/fibonacci.toml

R2, priority low: the gap reports of 20 runs of mathregen.primes name the intent items PRI-3 (19 reports), PRI-2 (18 reports), PRI-1 (10 reports).

- Evidence: a gap report is what the generator wrote about its bundle after the run: the statement of a model, no finding of the judge.
- What to do: Read what the reports say about PRI-3. Decide for each entry whether the bundle is silent, ambiguous or clear, and change a record only where your own reading agrees.
- Files or command: regen/runs/study/<run>/report.md, regen/units/primes.toml

### Code: the module of a unit

R3, priority low: verdict equivalent for 3 surviving mutants of mathregen.primes (M003, M004, M010), on 2 lines of src/mathregen/primes.py (9, 13).

- Evidence: M003, line 9: `return False` becomes `return None`. Reason of the rater: equivalent. this branch is never taken from nth_prime and even if so, None equals False in Python.
- Evidence: M004, line 9: `False` becomes `True`. Reason of the rater: The branch k<2 is never taken from nth_prime.
- Evidence: M010, line 13: `return False` becomes `return None`. Reason of the rater: False and None are equivalent in Python.
- What to do: Nothing is required: the mutation score stays as it is. Where a reason says that a line cannot be reached through the public names, no evaluation can guard the line, and it can be removed or written so that the case cannot occur. Where the mutant only behaves like the original, leave the line.
- How to check: `babregen mutate mathregen.primes` again: the survivors of a changed line are gone, and the evaluations still pass.
- Files or command: src/mathregen/primes.py

No rule of this report names a finding for: harness, study, generator, report.

### What the results confirm

These parts need no change. Each line is a count of this study and holds for its units, its seeds and its generator.

- The 7 controls with an expectation behave as expected: 4 accepted, 3 rejected. The evaluations and the judge tell a correct module from a faulty one.
- All 41 runs with a verdict are reproduced: a second scoring of the final candidate gives the same verdict and the same hash.
- mathregen.fibonacci: 21 of 21 completed runs were accepted. For these seeds the records and the evaluations were enough to rebuild the module with this generator.
- mathregen.fibonacci: every evaluation passes in all 21 scored candidates. A passing evaluation says that the generator meets its promise, not that the evaluation is strong: the mutation analysis measures that.
- mathregen.fibonacci: the evaluations kill 11 of 11 mutants. No mutant survives.
- mathregen.primes: 20 of 20 completed runs were accepted. For these seeds the records and the evaluations were enough to rebuild the module with this generator.
- mathregen.primes: every evaluation passes in all 20 scored candidates. A passing evaluation says that the generator meets its promise, not that the evaluation is strong: the mutation analysis measures that.
- mathregen.primes: the evaluations kill 28 of 31 mutants. None of the 3 survivors has the verdict gap: no survivor names a promise without an evaluation.

## Limits

- The study has 41 completed runs of 2 units with 1 generator. These are counts, not rates: they say nothing about another model, another unit or another setting of the generator.
- An accepted run passed the durable evaluations of its unit. It says that the records and the evaluations were enough for this generator and this seed, not that the module is correct beyond the evaluations.
- The mutation score counts the mutants that the tool planted. A survivor with the verdict `equivalent` or `output` is no gap, and a score below 100% is no defect by itself.
- The verdicts of the gate and the categories of the coding are the judgement of one person. The proposals of a model are proposals.
- This report recomputes the SHA-256 of the kept module of each attempt, of the final candidate, and of the archived `bundle.md` of each run. It compares the hashes of the inputs and the environment of the scoring across the records (section Integrity of the archive). It trusts every other number of the files. The gate, the coding, and the reproduction are verified by `babregen gate check`, `babregen coding check`, and `babregen rescore`.
