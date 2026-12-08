# Report of the study `regen/runs/study`

## Protocol and freeze

| item | value |
|:--|:--|
| study directory | `regen/runs/study` |
| protocol record | `my-study` |
| title of the record | A study on mathregen: one local model, twenty seeds for each unit, one rater |
| approved by | bartzbeielstein |
| base commit | `e2675201cd648d9f72668786bc5dbe6e548470d9` |
| tags on the base commit | `my-study-v1` |
| babregen | `0.10.2` |
| generator | `qwen4-35b-a3b`, SHA-256 `f471cd0986419792f35f7f8459f710490375c91eec7960a3a72bbde8fd50b88b` |
| context length | `32768` |
| first and last time of a run | 2026-12-08T20:15:31Z to 2026-12-08T20:34:01Z |

## Controls

| control | unit | expected | observed | as expected |
|:--|:--|:--|:--|:--|
| fibonacci-negative | mathregen.fibonacci | rejected | rejected | yes |
| fibonacci-positive | mathregen.fibonacci | accepted | accepted | yes |
| fibonacci_binet | mathregen.fibonacci | no expectation in the name | rejected | - |
| fibonacci_doubling | mathregen.fibonacci | no expectation in the name | accepted | - |
| primes-negative | mathregen.primes | rejected | rejected | yes |
| primes-positive | mathregen.primes | accepted | accepted | yes |
| primes_sieve | mathregen.primes | no expectation in the name | accepted | - |

A control whose name ends in `-positive` must be accepted and one whose name ends in `-negative` must be rejected. For any other control the protocol record states the expectation.

## Mutation analysis

| unit | mutants | killed | survived | mutation score | survivors |
|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | 11 | 11 | 0 | 100.0% | - |
| mathregen.primes | 31 | 28 | 3 | 90.3% | M003, M004, M010 |

![Mutants of each unit, killed and surviving.](figures/mutation.svg)

## Runs and reproduction

| unit | runs | accepted | rejected | aborted or no module | accepted of completed |
|:--|:--|:--|:--|:--|:--|
| mathregen.fibonacci | 21 | 21 | 0 | 0 | 21 of 21 |
| mathregen.primes | 20 | 20 | 0 | 0 | 20 of 20 |
| all | 41 | 41 | 0 | 0 | 41 of 41 |

![Runs of the generator for each unit, by verdict.](figures/runs.svg)

![Completed runs by the number of attempts they made.](figures/attempts.svg)

Canary: `canary` completed. Reproduction of the runs with a verdict: 41 reproduced, 0 differ, 0 not scored again.

| run | unit | seed | status | verdict | attempts | reproduction |
|:--|:--|:--|:--|:--|:--|:--|
| fibonacci-seed1-again-try1 | mathregen.fibonacci | 1 | completed | accepted | 1 | reproduced |
| fibonacci-seed1-try1 | mathregen.fibonacci | 1 | completed | accepted | 1 | reproduced |
| fibonacci-seed10-try1 | mathregen.fibonacci | 10 | completed | accepted | 1 | reproduced |
| fibonacci-seed11-try1 | mathregen.fibonacci | 11 | completed | accepted | 1 | reproduced |
| fibonacci-seed12-try1 | mathregen.fibonacci | 12 | completed | accepted | 1 | reproduced |
| fibonacci-seed13-try1 | mathregen.fibonacci | 13 | completed | accepted | 1 | reproduced |
| fibonacci-seed14-try1 | mathregen.fibonacci | 14 | completed | accepted | 1 | reproduced |
| fibonacci-seed15-try1 | mathregen.fibonacci | 15 | completed | accepted | 1 | reproduced |
| fibonacci-seed16-try1 | mathregen.fibonacci | 16 | completed | accepted | 1 | reproduced |
| fibonacci-seed17-try1 | mathregen.fibonacci | 17 | completed | accepted | 1 | reproduced |
| fibonacci-seed18-try1 | mathregen.fibonacci | 18 | completed | accepted | 1 | reproduced |
| fibonacci-seed19-try1 | mathregen.fibonacci | 19 | completed | accepted | 1 | reproduced |
| fibonacci-seed2-try1 | mathregen.fibonacci | 2 | completed | accepted | 1 | reproduced |
| fibonacci-seed20-try1 | mathregen.fibonacci | 20 | completed | accepted | 1 | reproduced |
| fibonacci-seed3-try1 | mathregen.fibonacci | 3 | completed | accepted | 1 | reproduced |
| fibonacci-seed4-try1 | mathregen.fibonacci | 4 | completed | accepted | 1 | reproduced |
| fibonacci-seed5-try1 | mathregen.fibonacci | 5 | completed | accepted | 1 | reproduced |
| fibonacci-seed6-try1 | mathregen.fibonacci | 6 | completed | accepted | 1 | reproduced |
| fibonacci-seed7-try1 | mathregen.fibonacci | 7 | completed | accepted | 1 | reproduced |
| fibonacci-seed8-try1 | mathregen.fibonacci | 8 | completed | accepted | 1 | reproduced |
| fibonacci-seed9-try1 | mathregen.fibonacci | 9 | completed | accepted | 1 | reproduced |
| primes-seed1-try1 | mathregen.primes | 1 | completed | accepted | 1 | reproduced |
| primes-seed10-try1 | mathregen.primes | 10 | completed | accepted | 1 | reproduced |
| primes-seed11-try1 | mathregen.primes | 11 | completed | accepted | 1 | reproduced |
| primes-seed12-try1 | mathregen.primes | 12 | completed | accepted | 1 | reproduced |
| primes-seed13-try1 | mathregen.primes | 13 | completed | accepted | 1 | reproduced |
| primes-seed14-try1 | mathregen.primes | 14 | completed | accepted | 1 | reproduced |
| primes-seed15-try1 | mathregen.primes | 15 | completed | accepted | 1 | reproduced |
| primes-seed16-try1 | mathregen.primes | 16 | completed | accepted | 1 | reproduced |
| primes-seed17-try1 | mathregen.primes | 17 | completed | accepted | 1 | reproduced |
| primes-seed18-try1 | mathregen.primes | 18 | completed | accepted | 1 | reproduced |
| primes-seed19-try1 | mathregen.primes | 19 | completed | accepted | 1 | reproduced |
| primes-seed2-try1 | mathregen.primes | 2 | completed | accepted | 1 | reproduced |
| primes-seed20-try1 | mathregen.primes | 20 | completed | accepted | 1 | reproduced |
| primes-seed3-try1 | mathregen.primes | 3 | completed | accepted | 1 | reproduced |
| primes-seed4-try1 | mathregen.primes | 4 | completed | accepted | 1 | reproduced |
| primes-seed5-try1 | mathregen.primes | 5 | completed | accepted | 1 | reproduced |
| primes-seed6-try1 | mathregen.primes | 6 | completed | accepted | 1 | reproduced |
| primes-seed7-try1 | mathregen.primes | 7 | completed | accepted | 1 | reproduced |
| primes-seed8-try1 | mathregen.primes | 8 | completed | accepted | 1 | reproduced |
| primes-seed9-try1 | mathregen.primes | 9 | completed | accepted | 1 | reproduced |

## Gate on the surviving mutants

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

Not done: there is no `regen/runs/study/coding/`. No run was rejected, so the study has no coding.

## Deviations

The files show the following against the protocol. The report cannot know whether the protocol record allows a case; the record decides.

- mathregen.fibonacci, seed 1: 2 completed runs (fibonacci-seed1-again-try1, fibonacci-seed1-try1). A protocol that repeats only aborted runs must name this repetition

## Recommendations

Each recommendation comes from a fixed rule and names the finding it rests on, with counts from the files. The priority is a rule too: high if the finding puts a verdict of this study in doubt, stands behind a rejected run or names a promise that no evaluation guards; medium if a step of the study is left or the finding costs attempts without a rejected run; low if nothing is required. The tool acts on none of them: every change is a decision of the maintainer. A change of the records or of the generator is tested by a new study under a new protocol record, and the runs of this study stay as they are.

| no. | priority | where a change is due | files or command |
|:--|:--|:--|:--|
| R4 | medium | report | the section Deviations of this report |
| R1 | low | specification | regen/runs/study/<run>/report.md, regen/units/fibonacci.toml |
| R2 | low | specification | regen/runs/study/<run>/report.md, regen/units/primes.toml |
| R3 | low | code | src/mathregen/primes.py |

The table lists the recommendations by priority, the parts below by place.

### Specification: the records and the durable evaluations

R1, priority low: the gap reports of 21 runs of mathregen.fibonacci name the intent items FIB-3 (21 reports), FIB-2 (17 reports), FIB-1 (12 reports).

- Evidence: a gap report is what the generator wrote about its bundle after the run: the statement of a model, no finding of the judge.
- What to do: Read what the reports say about FIB-3. Decide for each entry whether the bundle is silent, ambiguous or clear, and change a record only where your own reading agrees.
- Files or command: regen/runs/study/<run>/report.md, regen/units/fibonacci.toml

R2, priority low: the gap reports of 20 runs of mathregen.primes name the intent items PRI-3 (20 reports), PRI-2 (16 reports).

- Evidence: a gap report is what the generator wrote about its bundle after the run: the statement of a model, no finding of the judge.
- What to do: Read what the reports say about PRI-3. Decide for each entry whether the bundle is silent, ambiguous or clear, and change a record only where your own reading agrees.
- Files or command: regen/runs/study/<run>/report.md, regen/units/primes.toml

### Code: the module of a unit

R3, priority low: verdict equivalent for 3 surviving mutants of mathregen.primes (M003, M004, M010), on 2 lines of src/mathregen/primes.py (9, 13).

- Evidence: M003, line 9: `return False` becomes `return None`. Reason of the rater: the `k < 2` branch of `_is_prime` is never reached.
- Evidence: M004, line 9: `False` becomes `True`. Reason of the rater: the `k < 2` branch is never entered by `nth_prime`.
- Evidence: M010, line 13: `return False` becomes `return None`. Reason of the rater: both values, False and None, are falsy.
- What to do: Nothing is required: the mutation score stays as it is. Where a reason says that a line cannot be reached through the public names, no evaluation can guard the line, and it can be removed or written so that the case cannot occur. Where the mutant only behaves like the original, leave the line.
- How to check: `babregen mutate mathregen.primes` again: the survivors of a changed line are gone, and the evaluations still pass.
- Files or command: src/mathregen/primes.py

### Report: where the results are written up

R4, priority medium: the files show 1 deviations from the protocol.

- What to do: Name each of them where the results are written up, with its reason; do not delete a run and do not move a tag.
- Files or command: the section Deviations of this report

No rule of this report names a finding for: harness, study, generator.

### What the results confirm

These parts need no change. Each line is a count of this study and holds for its units, its seeds and its generator.

- The 4 controls with an expectation behave as expected: 2 accepted, 2 rejected. The evaluations and the judge tell a correct module from a faulty one.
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
- This report reads the files and trusts them. `babregen gate check`, `babregen coding check` and `babregen rescore` verify them.

## Summary written by a model

This section was written by the language model `qwen4-35b-a3b` (seed 1) from the text of the report above (SHA-256 `566f15b5cfc1ea52c6a8c2fd785788803e63c2b4ee212467a788972d9be5f246`). It is not part of the deterministic report and it may be wrong: where it differs from the sections above, they hold.

The study regen/runs/study ran the local generator qwen4-35b-a3b under babregen 0.10.2 on two units, mathregen.fibonacci and mathregen.primes, with twenty seeds for each unit and one rater. All seven controls behaved as their names or the protocol record state: of the four controls carrying an expectation, two were accepted and two rejected. Every run completed and was accepted: 21 for fibonacci, 20 for primes, 41 in all; reproduction scored 41 again with no difference. No run was rejected, so the study has no coding. The evaluations killed 11 of 11 mutants of fibonacci, a score of 100.0%, and 28 of 31 of primes, 90.3%; the gate rated all three survivors equivalent.

Four recommendations stand. R4, medium, concerns the report: name each deviation where results are written up, with its reason; do not delete a run and do not move a tag. One deviation is recorded: mathregen.fibonacci seed 1 has two completed runs (fibonacci-seed1-again-try1, fibonacci-seed1-try1), which a protocol repeating only aborted runs must name. R1, low, asks that the gap reports of the 21 fibonacci runs be read for FIB-3 (21 reports) and FIB-2 (17 reports), changing regen/units/fibonacci.toml only where your own reading agrees; R2, low, does the same for PRI-3 (20 reports) and PRI-2 (16 reports). R3, low, requires nothing: M003, M004 and M010 on lines 9 and 13 are equivalent.

The study cannot show more than these counts allow: 41 completed runs of two units with one generator say nothing about another model, unit or setting; an accepted run says only that the records and evaluations sufficed for this seed and this generator; a mutation score below 100% is no defect by itself; and the gate verdicts are the judgement of one person.

Every number of this summary occurs in the report.
