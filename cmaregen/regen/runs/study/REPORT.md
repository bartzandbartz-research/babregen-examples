# Report of the study `regen/runs/study`

## Summary

12 of 21 completed runs were accepted. 4 parts need a look: RQ2: strength of the evaluations, RQ3: regeneration, RQ4: rejected runs, and RQ5: changes of the records. The report gives 8 recommendations, 6 of them with the priority high, which is the highest that occurs.

### What needs a decision

| no. | priority | finding | where | what to do |
|:--|:--|:--|:--|:--|
| [R1](#rec-R1) | high | Verdict gap for 14 mutants of cmaregen.update | [regen/units/update.toml](../../../regen/units/update.toml), [tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py) | Add a durable evaluation for the promise |
| [R2–R4](#rec-R2) | high | 3 evaluations of cmaregen.update fail in the first scored candidates: [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194) | [regen/units/update.toml](../../../regen/units/update.toml), [tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py), the docstring in [src/cmaregen/update.py](../../../src/cmaregen/update.py) | Keep the records and plan one repair, or state the case there |
| [R7](#rec-R7) | high | Category generator for 9 rejected runs of cmaregen.update | the options of `babregen run` in the protocol record | Nothing in the records |
| [R8](#rec-R8) | high | 5 of 41 attempts gave no candidate | the options of `babregen run` in the protocol record; `sessions.jsonl` of the runs | Set the options of the next protocol record |

The section Recommendations gives the evidence and the check of each.

| part | status | finding | details in |
|:--|:--|:--|:--|
| RQ1: drafts of the records | clear | The tool drafts 0 of 10 intent items and 90 of 219 lines of the 2 unit records. The rest is left to the maintainer. | RQ1 |
| RQ2: strength of the evaluations | look at this | The evaluations kill 92 of 106 mutants. 14 mutants survive: 14 gap. | RQ2 |
| RQ3: regeneration | look at this | 12 of 21 completed runs were accepted, 11 at the first attempt and 1 after a repair. 9 runs were rejected. | RQ3 |
| RQ4: rejected runs | look at this | 9 rejected runs were coded: 9 generator. | RQ4 |
| RQ5: changes of the records | look at this | In 4 of 4 changes the tool named the expected units as stale. 3 of 5 regenerated candidates were accepted. The part needs a look because 2 rebuilds were rejected. | RQ5 |
| Controls | clear | 7 of 7 controls behave as expected. | RQ3 |
| Unit tests of the project | clear | 12 of 12 accepted runs pass the unit tests of the project, 0 fail them. Unit tests never affect acceptance. | RQ3 |
| Reproduction | clear | 21 of 21 verdicts were reproduced, 0 differ, 0 were not scored again. | RQ3 |
| Integrity of the archive | clear | 273 of 273 comparisons of hashes and values agree, 0 differ. | The archive |
| Deviations from the protocol | clear | The files show 0 deviations. A person recorded 0. | The archive |

`clear` says that the part is done and that no rule of this report asks for a look. `look at this` says that a count of the part is not the one that a study without findings shows. `not done` says that the files of the part are missing. Every sentence of this summary comes from a fixed rule on the files, and no model wrote it.

![One mark for each run, by unit and seed. A seed with two marks was run twice. An accepted run whose module fails the unit tests of the project has a mark of its own.](figures/grid.svg)

## Recommendations

Each recommendation comes from a fixed rule and names the finding it rests on, with counts from the files. The priority is a rule too: high if the finding puts a verdict of this study in doubt, stands behind a rejected run or names a promise that no evaluation guards; medium if a step of the study is left or the finding costs attempts without a rejected run; low if nothing is required. The tool acts on none of them: every change is a decision of the maintainer. A change of the records or of the generator is tested by a new study under a new protocol record, and the runs of this study stay as they are.

| no. | priority | where a change is due | files or command |
|:--|:--|:--|:--|
| [R1](#rec-R1) | high | specification | [regen/units/update.toml](../../../regen/units/update.toml), [tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py) |
| [R2–R4](#rec-R2) | high | specification | [regen/units/update.toml](../../../regen/units/update.toml), [tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py), the docstring in [src/cmaregen/update.py](../../../src/cmaregen/update.py) |
| [R7](#rec-R7) | high | generator | the options of `babregen run` in the protocol record |
| [R8](#rec-R8) | high | generator | the options of `babregen run` in the protocol record; `sessions.jsonl` of the runs |
| [R5](#rec-R5) | low | specification | [regen/runs/study/recombination-seed1-again-try1/report.md](recombination-seed1-again-try1/report.md), [regen/runs/study/recombination-seed6-try1/report.md](recombination-seed6-try1/report.md), [regen/runs/study/recombination-seed10-try1/report.md](recombination-seed10-try1/report.md), [regen/units/recombination.toml](../../../regen/units/recombination.toml) |
| [R6](#rec-R6) | low | specification | [regen/runs/study/update-seed1-try1/report.md](update-seed1-try1/report.md), [regen/runs/study/update-seed7-try1/report.md](update-seed7-try1/report.md), [regen/runs/study/update-seed4-try1/report.md](update-seed4-try1/report.md), [regen/units/update.toml](../../../regen/units/update.toml) |

The table lists the recommendations by priority, the parts below by place.

### Specification: the records and the durable evaluations

<a id="rec-R1"></a>R1, priority high: verdict gap for 14 mutants of cmaregen.update (14 mutants, listed below): a promise is not guarded, and an accepted rebuild may break it.

The 14 mutants: [M002](#mut-cmaregen.update-M002), [M003](#mut-cmaregen.update-M003), [M019](#mut-cmaregen.update-M019), [M036](#mut-cmaregen.update-M036), [M037](#mut-cmaregen.update-M037), [M040](#mut-cmaregen.update-M040), [M042](#mut-cmaregen.update-M042), [M043](#mut-cmaregen.update-M043), [M044](#mut-cmaregen.update-M044), [M047](#mut-cmaregen.update-M047), [M048](#mut-cmaregen.update-M048), [M049](#mut-cmaregen.update-M049), [M050](#mut-cmaregen.update-M050), [M051](#mut-cmaregen.update-M051)

- Evidence: [M002](#mut-cmaregen.update-M002), line 70: `n < 1` becomes `n <= 1`. Reason of the rater: evaluation for n=1 is missing, although the one-dim case is meaningful.
- Evidence: [M003](#mut-cmaregen.update-M003), line 70: `1` becomes `2`. Reason of the rater: evaluation for n=1 is missing, although the one-dim case is meaningful.
- Evidence: [M019](#mut-cmaregen.update-M019), line 141: `raise ValueError(f'parameters for dimension {p.dimension}, state of...` becomes `pass`. Reason of the rater: p.dimension must be equal to length.
- Evidence: [M036](#mut-cmaregen.update-M036), line 159: `1 - (1 - p.cs) ** (2 * evaluations / p.popsize)` becomes `1 + (1 - p.cs) ** (2 * evaluations / p.popsize)`. Reason of the rater: hsig result is affected.
- Evidence: [M037](#mut-cmaregen.update-M037), line 159: `1` becomes `2`. Reason of the rater: hsig result is affected.
- Evidence: [M040](#mut-cmaregen.update-M040), line 159: `2 * evaluations / p.popsize` becomes `2 * evaluations * p.popsize`. Reason of the rater: hsig result is affected.
- Evidence: [M042](#mut-cmaregen.update-M042), line 159: `2` becomes `3`. Reason of the rater: hsig result is affected.
- Evidence: [M043](#mut-cmaregen.update-M043), line 160: `square / n / correction < 2 + 4 / (n + 1)` becomes `square / n / correction <= 2 + 4 / (n + 1)`. Reason of the rater: hsig result is affected.
- Evidence: [M044](#mut-cmaregen.update-M044), line 160: `square / n / correction` becomes `square / n * correction`. Reason of the rater: hsig result is affected.
- Evidence: [M047](#mut-cmaregen.update-M047), line 160: `2` becomes `3`. Reason of the rater: hsig result is affected.
- Evidence: [M048](#mut-cmaregen.update-M048), line 160: `4 / (n + 1)` becomes `4 * (n + 1)`. Reason of the rater: hsig result is affected.
- Evidence: [M049](#mut-cmaregen.update-M049), line 160: `4` becomes `5`. Reason of the rater: hsig result is affected.
- Evidence: [M050](#mut-cmaregen.update-M050), line 160: `n + 1` becomes `n - 1`. Reason of the rater: hsig result is affected.
- Evidence: [M051](#mut-cmaregen.update-M051), line 160: `1` becomes `2`. Reason of the rater: hsig result is affected.
- What to do: Add a durable evaluation for the promise, then run `babregen mutate` again. Each mutant is a test case: an evaluation that fails with the changed line and passes with the original guards the promise.
- How to check: `babregen mutate cmaregen.update` again: [M002](#mut-cmaregen.update-M002), [M003](#mut-cmaregen.update-M003), [M019](#mut-cmaregen.update-M019), [M036](#mut-cmaregen.update-M036), [M037](#mut-cmaregen.update-M037), [M040](#mut-cmaregen.update-M040), [M042](#mut-cmaregen.update-M042), [M043](#mut-cmaregen.update-M043), [M044](#mut-cmaregen.update-M044), [M047](#mut-cmaregen.update-M047), [M048](#mut-cmaregen.update-M048), [M049](#mut-cmaregen.update-M049), [M050](#mut-cmaregen.update-M050), [M051](#mut-cmaregen.update-M051) are killed.
- Files or command: [regen/units/update.toml](../../../regen/units/update.toml), [tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py)

<a id="rec-R2"></a><a id="rec-R3"></a><a id="rec-R4"></a>R2–R4, priority high: 3 evaluations of cmaregen.update fail in the first scored candidates, and one repair answers them.

- R2: the evaluation [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221) fails in the first scored candidate of 10 of 10 runs of cmaregen.update: 1 of these runs were accepted after a repair, 9 were rejected (9 runs, listed below).
- R3: the evaluation [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240) fails in the first scored candidate of 10 of 10 runs of cmaregen.update: 1 of these runs were accepted after a repair, 9 were rejected (9 runs, listed below).
- R4: the evaluation [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194) fails in the first scored candidate of 10 of 10 runs of cmaregen.update: 1 of these runs were accepted after a repair, 9 were rejected (9 runs, listed below).

The 9 runs: [update-seed1-try1](update-seed1-try1/), [update-seed2-try1](update-seed2-try1/), [update-seed3-try1](update-seed3-try1/), [update-seed5-try1](update-seed5-try1/), [update-seed6-try1](update-seed6-try1/), [update-seed7-try1](update-seed7-try1/), [update-seed8-try1](update-seed8-try1/), [update-seed9-try1](update-seed9-try1/), [update-seed10-try1](update-seed10-try1/)

- Evidence: the repair that passes, in 1 of 1 repaired runs: `d_k = minus(list(sol_k), mean)` / `covariance=new_covariance,` becomes `d_k = minus(list(sol_k), list(state.mean))` / `covariance=tuple(tuple(new_covariance[i]) for i in range(dimension)),` (diff [`regen/runs/study/update-seed4-try1/update-1.py`](update-seed4-try1/update-1.py) [`regen/runs/study/update-seed4-try1/update-3.py`](update-seed4-try1/update-3.py)).
- Evidence: the coding gave 9 of the rejected runs the category generator: the records say it.
- Evidence of R2: the failure, in 10 of 23 candidates that fail it: `+  where False = close(105.46226134140775, 534.5711183631663)` ([tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py)).
- Evidence of R2: intent item [UPD-4](../../../regen/units/update.toml#L56) names this evaluation (unit record of the base commit): The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
- Evidence of R2: other evaluations that a scored candidate of the unit fails: [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170) (6), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184) (4), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240) (23), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255) (7), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194) (23).
- Evidence of R2: the gap reports of 7 of 10 runs of the unit name [UPD-4](../../../regen/units/update.toml#L56) (a statement of the generator, no finding).
- Evidence of R3: the failure, in 3 of 23 candidates that fail it: `+    where 0.2836397897152844 = State(mean=(0.29303257534907745, 0.17036100564103315), sigma=0.2836397897152844, covariance=((0.5125198410569696, 0.07... path_sigma=(-1.2556189629837033, 0.7099891645058493), path_c=(-0.9386913162551416, 0.` ([tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py)).
- Evidence of R3: intent item [UPD-5](../../../regen/units/update.toml#L75) names this evaluation (unit record of the base commit): After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
- Evidence of R3: other evaluations that a scored candidate of the unit fails: [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170) (6), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184) (4), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221) (23), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255) (7), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194) (23).
- Evidence of R3: the gap reports of 10 of 10 runs of the unit name [UPD-5](../../../regen/units/update.toml#L75) (a statement of the generator, no finding).
- Evidence of R4: the failure, in 11 of 23 candidates that fail it: `+  where False = close(1.3615392396729167, 1.4044501253750925)` ([tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py)).
- Evidence of R4: intent item [UPD-4](../../../regen/units/update.toml#L56) names this evaluation (unit record of the base commit): The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
- Evidence of R4: other evaluations that a scored candidate of the unit fails: [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170) (6), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184) (4), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221) (23), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240) (23), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255) (7).
- Evidence of R4: the gap reports of 7 of 10 runs of the unit name [UPD-4](../../../regen/units/update.toml#L56) (a statement of the generator, no finding).
- What to do: The finding is a cost: each of these runs spends an attempt on the repair, and a run is rejected when the repair gives no better candidate. There are two ways. (1) Keep the records and plan the attempts of the protocol for one repair in every run. (2) State the case more directly where the generator reads it: compare the invariants of the intent items that name the evaluation, the docstring of the public name and the evaluation, and add what the repairs add, as a sentence on the case or as a refused call in the Examples block of the docstring. The coding says that the records state the promise, so the records hold no error, and way (2) is a trial. Keep the evaluation as it is: it is the one that tells the candidates of this study apart.
- How to check: `babregen check` reports PROV08 after a change of the intent or the contract, until the unit is run again. Run the unit with new seeds and compare the count with 10 of 10 first candidates here; new runs belong to a new protocol record; the runs of this study stay as they are.
- Files or command: [regen/units/update.toml](../../../regen/units/update.toml), [tests/test_regen_eval_update.py](../../../tests/test_regen_eval_update.py), the docstring in [src/cmaregen/update.py](../../../src/cmaregen/update.py)

<a id="rec-R5"></a>R5, priority low: the gap reports of 11 runs of cmaregen.recombination name the intent items [REC-2](../../../regen/units/recombination.toml#L30) (10 reports), [REC-1](../../../regen/units/recombination.toml#L12) (9 reports), [REC-4](../../../regen/units/recombination.toml#L68) (9 reports), [REC-3](../../../regen/units/recombination.toml#L48) (8 reports).

- Evidence: a gap report is what the generator wrote about its bundle after the run: the statement of a model, no finding of the judge.
- What to do: Read what 3 reports say about [REC-2](../../../regen/units/recombination.toml#L30): [recombination-seed1-again-try1](recombination-seed1-again-try1/), [recombination-seed6-try1](recombination-seed6-try1/), [recombination-seed10-try1](recombination-seed10-try1/). Decide for each entry whether the bundle is silent, ambiguous or clear, and change a record only where your own reading agrees.
- Files or command: [regen/runs/study/recombination-seed1-again-try1/report.md](recombination-seed1-again-try1/report.md), [regen/runs/study/recombination-seed6-try1/report.md](recombination-seed6-try1/report.md), [regen/runs/study/recombination-seed10-try1/report.md](recombination-seed10-try1/report.md), [regen/units/recombination.toml](../../../regen/units/recombination.toml)

<a id="rec-R6"></a>R6, priority low: the gap reports of 10 runs of cmaregen.update name the intent items [UPD-5](../../../regen/units/update.toml#L75) (10 reports), [UPD-6](../../../regen/units/update.toml#L92) (8 reports), [UPD-2](../../../regen/units/update.toml#L31) (7 reports), [UPD-4](../../../regen/units/update.toml#L56) (7 reports), [UPD-1](../../../regen/units/update.toml#L14) (6 reports).

The 9 runs: [update-seed1-try1](update-seed1-try1/), [update-seed2-try1](update-seed2-try1/), [update-seed3-try1](update-seed3-try1/), [update-seed5-try1](update-seed5-try1/), [update-seed6-try1](update-seed6-try1/), [update-seed7-try1](update-seed7-try1/), [update-seed8-try1](update-seed8-try1/), [update-seed9-try1](update-seed9-try1/), [update-seed10-try1](update-seed10-try1/)

- Evidence: a gap report is what the generator wrote about its bundle after the run: the statement of a model, no finding of the judge.
- Evidence: reports of rejected runs (9 runs, listed below).
- What to do: Read what 3 reports say about [UPD-5](../../../regen/units/update.toml#L75): [update-seed1-try1](update-seed1-try1/), [update-seed7-try1](update-seed7-try1/), [update-seed4-try1](update-seed4-try1/), the rejected runs first. Decide for each entry whether the bundle is silent, ambiguous or clear, and change a record only where your own reading agrees.
- Files or command: [regen/runs/study/update-seed1-try1/report.md](update-seed1-try1/report.md), [regen/runs/study/update-seed7-try1/report.md](update-seed7-try1/report.md), [regen/runs/study/update-seed4-try1/report.md](update-seed4-try1/report.md), [regen/units/update.toml](../../../regen/units/update.toml)

### Generator and protocol

<a id="rec-R7"></a>R7, priority high: category generator for 9 rejected runs of cmaregen.update (9 runs, listed below): the records say it.

The 9 runs: [update-seed1-try1](update-seed1-try1/), [update-seed10-try1](update-seed10-try1/), [update-seed2-try1](update-seed2-try1/), [update-seed3-try1](update-seed3-try1/), [update-seed5-try1](update-seed5-try1/), [update-seed6-try1](update-seed6-try1/), [update-seed7-try1](update-seed7-try1/), [update-seed8-try1](update-seed8-try1/), [update-seed9-try1](update-seed9-try1/)

- Evidence: [update-seed1-try1](update-seed1-try1/): attempt 1 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 2 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 3 gave no candidate (`unchanged`).
- Evidence: [update-seed10-try1](update-seed10-try1/): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 2 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed2-try1](update-seed2-try1/): attempt 1 gave no candidate (`syntax_error`), attempt 2 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed3-try1](update-seed3-try1/): attempt 1 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 2 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed5-try1](update-seed5-try1/): attempt 1 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 2 gave no candidate (`unchanged`), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed6-try1](update-seed6-try1/): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 2 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed7-try1](update-seed7-try1/): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 2 gave no candidate (`unchanged`), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed8-try1](update-seed8-try1/): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 2 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed9-try1](update-seed9-try1/): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 2 gave no candidate (`unchanged`), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: reason of the coder for [update-seed1-try1](update-seed1-try1/): regeneration does not consider bundle.
- Evidence: reason of the coder for [update-seed10-try1](update-seed10-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed2-try1](update-seed2-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed3-try1](update-seed3-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed5-try1](update-seed5-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed6-try1](update-seed6-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed7-try1](update-seed7-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed8-try1](update-seed8-try1/): wrong implementation.
- Evidence: reason of the coder for [update-seed9-try1](update-seed9-try1/): wrong implementation.
- What to do: Nothing in the records; use more attempts or another generator.
- How to check: Runs under a protocol record that names the changed option; new runs belong to a new protocol record; the runs of this study stay as they are.
- Files or command: the options of `babregen run` in the protocol record

<a id="rec-R8"></a>R8, priority high: 5 of 41 attempts gave no candidate to score (1 `syntax_error`, 4 `unchanged`); 5 of 9 rejected runs lost an attempt this way.

- Evidence: `unchanged` (4): a repair returned the module that it was shown, byte for byte.
- Evidence: `syntax_error` (1): the module of the reply does not compile.
- Evidence: in 1 of 21 runs the first attempt gave no candidate.
- Evidence: the replies of the rejected runs: [`regen/runs/study/update-seed1-try1/sessions.jsonl`](update-seed1-try1/sessions.jsonl) [`regen/runs/study/update-seed2-try1/sessions.jsonl`](update-seed2-try1/sessions.jsonl) [`regen/runs/study/update-seed5-try1/sessions.jsonl`](update-seed5-try1/sessions.jsonl) [`regen/runs/study/update-seed7-try1/sessions.jsonl`](update-seed7-try1/sessions.jsonl) [`regen/runs/study/update-seed9-try1/sessions.jsonl`](update-seed9-try1/sessions.jsonl).
- Evidence: [update-seed1-try1](update-seed1-try1/) (rejected): attempt 1 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 2 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 3 gave no candidate (`unchanged`).
- Evidence: [update-seed2-try1](update-seed2-try1/) (rejected): attempt 1 gave no candidate (`syntax_error`), attempt 2 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed5-try1](update-seed5-try1/) (rejected): attempt 1 fails [`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), attempt 2 gave no candidate (`unchanged`), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed7-try1](update-seed7-try1/) (rejected): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 2 gave no candidate (`unchanged`), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- Evidence: [update-seed9-try1](update-seed9-try1/) (rejected): attempt 1 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), attempt 2 gave no candidate (`unchanged`), attempt 3 fails [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240).
- What to do: An attempt without a candidate uses one of the attempts of the protocol and tests nothing. The replies are in `sessions.jsonl` of the runs. Options for the next protocol record: more attempts (`--attempts`), which gives a new generation after an `unchanged` repair, or another generator or reasoning setting. This study does not show which of them helps.
- How to check: The same count under the new protocol record (5 of 41 attempts here); new runs belong to a new protocol record; the runs of this study stay as they are.
- Files or command: the options of `babregen run` in the protocol record; `sessions.jsonl` of the runs

No rule of this report names a finding for: harness, study, code, report.

## Limits

- The study has 21 completed runs of 2 units with 1 generator. These are counts, not rates: they say nothing about another model, another unit or another setting of the generator.
- An accepted run passed the durable evaluations of its unit. It says that the records and the evaluations were enough for this generator and this seed, not that the module is correct beyond the evaluations.
- The mutation score counts the mutants that the tool planted. A survivor with the verdict `equivalent` or `output` is no gap, and a score below 100% is no defect by itself.
- The verdicts of the gate and the categories of the coding are the judgement of one person. The proposals of a model are proposals.
- This report recomputes the SHA-256 of the kept module of each attempt, of the final candidate, and of the archived `bundle.md` of each run. It compares the hashes of the inputs and the environment of the scoring across the records (part Integrity of the archive). It trusts every other number of the files. The gate, the coding, and the reproduction are verified by `babregen gate check`, `babregen coding check`, and `babregen rescore`.

## RQ1: Drafts of the unit records

Research question RQ1: Which part of a unit record can the tool draft from the code and which part is left to the maintainer to author or approve?

The record of each unit is deleted on a temporary checkout of the base commit, `babregen unit` drafts it anew, and the draft is compared with the record field by field. No model and no person takes part, and the working tree is not changed.

| unit | public names | dependencies | dependent files | test files | notes | intent items | lines |
|:--|:--|:--|:--|:--|:--|:--|:--|
| cmaregen.recombination | differ | same | 5 of 5 | 2 of 2 | 0 of 3 | 0 of 4 | 40 of 93 |
| cmaregen.update | same | same | 7 of 7 | 2 of 2 | 0 of 5 | 0 of 6 | 50 of 126 |

A cell gives what the draft holds out of what the record holds. The lines below list the check IDs of each draft by level, with the number of findings in brackets, and the files that the draft misses or lists without the record.

- cmaregen.recombination: errors INTENT01. Warnings COMPACT05 (11).
- cmaregen.update: errors INTENT01. Warnings COMPACT05 (9).

The table says what each of these check IDs reports. `babregen help ID` explains one of them with an example.

| check ID | level | what it reports |
|:--|:--|:--|
| INTENT01 | error | a unit record declares no intent item |
| COMPACT05 | warning | a test function in an evaluation file is named by no intent item |

## RQ2: Mutation analysis and gate

Research question RQ2: Do the durable evaluations of a unit notice a wrong implementation and what do the mutants that survive mean?

| unit | mutants | killed | survived | mutation score | survivors | baseline evaluations passed | killed by the time limit |
|:--|:--|:--|:--|:--|:--|:--|:--|
| cmaregen.recombination | 9 | 9 | 0 | 100.0% | - | 11 | 0 |
| cmaregen.update | 97 | 83 | 14 | 85.6% | [M002](#mut-cmaregen.update-M002), [M003](#mut-cmaregen.update-M003), [M019](#mut-cmaregen.update-M019), [M036](#mut-cmaregen.update-M036), [M037](#mut-cmaregen.update-M037), [M040](#mut-cmaregen.update-M040), [M042](#mut-cmaregen.update-M042), [M043](#mut-cmaregen.update-M043), [M044](#mut-cmaregen.update-M044), [M047](#mut-cmaregen.update-M047), [M048](#mut-cmaregen.update-M048), [M049](#mut-cmaregen.update-M049), [M050](#mut-cmaregen.update-M050), [M051](#mut-cmaregen.update-M051) | 13 | 0 |

![Mutants of each unit: killed, and surviving by the verdict of the gate.](figures/mutation.svg)

| unit | mutant | line | operator | original | changed |
|:--|:--|:--|:--|:--|:--|
| cmaregen.update | <a id="mut-cmaregen.update-M002"></a>M002 | 70 | compare | `n < 1` | `n <= 1` |
| cmaregen.update | <a id="mut-cmaregen.update-M003"></a>M003 | 70 | constant | `1` | `2` |
| cmaregen.update | <a id="mut-cmaregen.update-M019"></a>M019 | 141 | raise | `raise ValueError(f'parameters for dimension {p.dimension}, state of...` | `pass` |
| cmaregen.update | <a id="mut-cmaregen.update-M036"></a>M036 | 159 | operator | `1 - (1 - p.cs) ** (2 * evaluations / p.popsize)` | `1 + (1 - p.cs) ** (2 * evaluations / p.popsize)` |
| cmaregen.update | <a id="mut-cmaregen.update-M037"></a>M037 | 159 | constant | `1` | `2` |
| cmaregen.update | <a id="mut-cmaregen.update-M040"></a>M040 | 159 | operator | `2 * evaluations / p.popsize` | `2 * evaluations * p.popsize` |
| cmaregen.update | <a id="mut-cmaregen.update-M042"></a>M042 | 159 | constant | `2` | `3` |
| cmaregen.update | <a id="mut-cmaregen.update-M043"></a>M043 | 160 | compare | `square / n / correction < 2 + 4 / (n + 1)` | `square / n / correction <= 2 + 4 / (n + 1)` |
| cmaregen.update | <a id="mut-cmaregen.update-M044"></a>M044 | 160 | operator | `square / n / correction` | `square / n * correction` |
| cmaregen.update | <a id="mut-cmaregen.update-M047"></a>M047 | 160 | constant | `2` | `3` |
| cmaregen.update | <a id="mut-cmaregen.update-M048"></a>M048 | 160 | operator | `4 / (n + 1)` | `4 * (n + 1)` |
| cmaregen.update | <a id="mut-cmaregen.update-M049"></a>M049 | 160 | constant | `4` | `5` |
| cmaregen.update | <a id="mut-cmaregen.update-M050"></a>M050 | 160 | operator | `n + 1` | `n - 1` |
| cmaregen.update | <a id="mut-cmaregen.update-M051"></a>M051 | 160 | constant | `1` | `2` |

### Gate on the surviving mutants

The rater answered 3 questions for 14 survivors. An item holds the survivors that change one statement, or a statement that only it reads, and for which the agent proposed the same verdict; the answer to an item is the verdict of each of its survivors. No survivor got a verdict of its own (an exception).

| unit | gap | output | equivalent | unknown |
|:--|:--|:--|:--|:--|
| cmaregen.update | 14 | 0 | 0 | 0 |

| survivor | item | proposal shown | rating | what it says |
|:--|:--|:--|:--|:--|
| cmaregen.update [M002](#mut-cmaregen.update-M002) | I1 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M003](#mut-cmaregen.update-M003) | I1 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M019](#mut-cmaregen.update-M019) | I2 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M036](#mut-cmaregen.update-M036) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M037](#mut-cmaregen.update-M037) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M040](#mut-cmaregen.update-M040) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M042](#mut-cmaregen.update-M042) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M043](#mut-cmaregen.update-M043) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M044](#mut-cmaregen.update-M044) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M047](#mut-cmaregen.update-M047) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M048](#mut-cmaregen.update-M048) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M049](#mut-cmaregen.update-M049) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M050](#mut-cmaregen.update-M050) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |
| cmaregen.update [M051](#mut-cmaregen.update-M051) | I3 | gap | gap | a promise is not guarded, and an accepted rebuild may break it |

Each item was planted with probability 0.1: its proposals were written for a verdict that is not the honest opinion of the agent. No proposal was planted in this study, and 3 of 3 honest proposals were followed, counted by item. A proposal counts as followed if the answer to its item is its verdict. No rating was made without a proposal, so a rating that follows a planted proposal cannot be told from the rater's own opinion. The counts of one study support no estimate; they are meant to be pooled over studies.

`babregen gate report regen/runs/study/gate` prints every rating beside its proposal, and `babregen gate check regen/runs/study/gate` verifies the files.

### What the results confirm

- cmaregen.recombination: the evaluations kill 9 of 9 mutants. No mutant survives.
- cmaregen.update: the evaluations kill 83 of 97 mutants. The verdict gap was given to 14 of the 14 survivors.

## RQ3: Controls, runs and reproduction

Research question RQ3: Can a local open-weight language model rebuild a deleted module from the records, with up to two repairs, under a protocol fixed in advance?

### Controls

| control | unit | expected | observed | as expected | evaluations passed of run |
|:--|:--|:--|:--|:--|:--|
| [recombination-negative](controls/recombination-negative/) | cmaregen.recombination | rejected | rejected | yes | 0/1 |
| [recombination-positive](controls/recombination-positive/) | cmaregen.recombination | accepted | accepted | yes | 11/11 |
| [recombination_maximise](controls/recombination_maximise/) | cmaregen.recombination | rejected | rejected | yes | 2/11 |
| [recombination_pairs](controls/recombination_pairs/) | cmaregen.recombination | accepted | accepted | yes | 11/11 |
| [update-negative](controls/update-negative/) | cmaregen.update | rejected | rejected | yes | 0/1 |
| [update-positive](controls/update-positive/) | cmaregen.update | accepted | accepted | yes | 13/13 |
| [update_centred](controls/update_centred/) | cmaregen.update | rejected | rejected | yes | 8/13 |

A control whose name ends in `-positive` must be accepted and one whose name ends in `-negative` must be rejected. For any other control the protocol record states the expectation.

### Runs and reproduction

| unit | runs | accepted | rejected | aborted or no module | accepted of completed |
|:--|:--|:--|:--|:--|:--|
| cmaregen.recombination | 11 | 11 | 0 | 0 | 11 of 11 |
| cmaregen.update | 10 | 1 | 9 | 0 | 1 of 10 |
| all | 21 | 12 | 9 | 0 | 12 of 21 |

Outcome of the runs of each unit by attempt. An aborted try has no verdict. Seconds and tokens are summed over the sessions of the runs that record them, and `-` stands for a unit none of whose runs records them.

| unit | accepted at the first attempt | accepted after a repair | rejected | no module | aborted tries | attempts in total | seconds in total | input tokens | output tokens | distinct final modules |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| cmaregen.recombination | 11 | 0 | 0 | 0 | - | 11 | 480.5 | 148685 | 41294 | 10 of 11 |
| cmaregen.update | 0 | 1 | 9 | 0 | - | 30 | 1598.3 | 547439 | 130017 | 10 of 10 |
| all | 11 | 1 | 9 | 0 | - | 41 | 2078.8 | 696124 | 171311 | 20 of 21 |

![The seconds of each run, summed over its sessions. The grey bar marks the median of a unit.](figures/seconds.svg)

Canary: `canary` completed. Reproduction of the runs with a verdict: 21 reproduced, 0 differ, 0 not scored again.

The plan names 1 repetition: cmaregen.recombination seed 1. A second completed run of such a seed is no deviation.

Each completed run after the first completed run of its unit and seed is compared with that first run, the one that started first. `yes` says that the two records agree and `no` that they differ. `-` says that a record does not hold the value.

| unit | seed | run | repetition | same first prompt | same first reply | same final module | same verdict |
|:--|:--|:--|:--|:--|:--|:--|:--|
| cmaregen.recombination | 1 | [recombination-seed1-try1](recombination-seed1-try1/) | [recombination-seed1-again-try1](recombination-seed1-again-try1/) | yes | yes | yes | yes |

| unit | accepted runs | accepted runs with failing or erroring unit tests | accepted runs with failing dependents |
|:--|:--|:--|:--|
| cmaregen.recombination | 11 | 0 of 11 | 0 of 11 |
| cmaregen.update | 1 | 0 of 1 | 0 of 1 |
| all | 12 | 0 of 12 | 0 of 12 |

Unit tests never affect acceptance. A run is accepted if its evaluations pass without failure, error or skip and no dependent of the final candidate fails.

### The regenerated modules

The final module of each accepted run is kept in its run directory. The first table counts the modules that differ by their bytes. The second names modules to read, chosen by fixed rules: the first run in the order of the report that fits a rule. A unit of which no module was written twice has no row of the rule `written most often`. The original is the module at the base commit.

| unit | accepted runs | distinct modules | lines | written most often |
|:--|:--|:--|:--|:--|
| recombination | 11 | 10 | 98 to 133 | 2 of 11 runs |
| update | 1 | 1 | 275 to 275 | none twice |

| unit | rule | module | lines | runs with these bytes | unit tests |
|:--|:--|:--|:--|:--|:--|
| recombination | written most often | [`regen/runs/study/recombination-seed1-again-try1/recombination-1.py`](recombination-seed1-again-try1/recombination-1.py) | 110 | 2 | pass |
| recombination | shortest | [`regen/runs/study/recombination-seed4-try1/recombination-1.py`](recombination-seed4-try1/recombination-1.py) | 98 | 1 | pass |
| recombination | longest | [`regen/runs/study/recombination-seed2-try1/recombination-1.py`](recombination-seed2-try1/recombination-1.py) | 133 | 1 | pass |
| update | shortest | [`regen/runs/study/update-seed4-try1/update-3.py`](update-seed4-try1/update-3.py) | 275 | 1 | pass |
| update | longest | [`regen/runs/study/update-seed4-try1/update-3.py`](update-seed4-try1/update-3.py) | 275 | 1 | pass |

The appendix holds the tables with one row for each run.

### What the results confirm

- The 7 controls with an expectation behave as expected: 3 accepted, 4 rejected. The evaluations and the judge tell a correct module from a faulty one.
- All 21 runs with a verdict are reproduced: a second scoring of the final candidate gives the same verdict and the same hash.
- cmaregen.recombination: 11 of 11 completed runs were accepted. For these seeds the records and the evaluations were enough to rebuild the module with this generator.
- cmaregen.recombination: every evaluation passes in all 11 scored candidates. A passing evaluation says that the generator meets its promise, not that the evaluation is strong: the mutation analysis measures that.
- cmaregen.update: 1 of 10 completed runs were accepted. For these seeds the records and the evaluations were enough to rebuild the module with this generator.
- cmaregen.update: 6 evaluations ([`test_a_state_cannot_be_changed_and_tell_returns_a_new_one`](../../../tests/test_regen_eval_update.py#L170), [`test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points`](../../../tests/test_regen_eval_update.py#L184), [`test_a_very_long_step_stalls_the_path_of_the_covariance_matrix`](../../../tests/test_regen_eval_update.py#L221), [`test_several_steps_reach_the_reference_state`](../../../tests/test_regen_eval_update.py#L240), [`test_the_covariance_matrix_stays_symmetric_and_positive_definite`](../../../tests/test_regen_eval_update.py#L255), [`test_the_first_step_from_the_identity_follows_the_formulas`](../../../tests/test_regen_eval_update.py#L194)) fail in one or more of the 25 scored candidates, and every other evaluation passes in all of them. A passing evaluation says that the generator meets its promise, not that the evaluation is strong: the mutation analysis measures that.

## RQ4: Coding of the rejected runs

Research question RQ4: What does a rejected run show about the records and about the generator?

| run | unit | item | suggestion shown | category | what it says |
|:--|:--|:--|:--|:--|:--|
| [update-seed1-try1](update-seed1-try1/) | cmaregen.update | I1 | generator | generator | the records say it |
| [update-seed10-try1](update-seed10-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed2-try1](update-seed2-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed3-try1](update-seed3-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed5-try1](update-seed5-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed6-try1](update-seed6-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed7-try1](update-seed7-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed8-try1](update-seed8-try1/) | cmaregen.update | I2 | generator | generator | the records say it |
| [update-seed9-try1](update-seed9-try1/) | cmaregen.update | I2 | generator | generator | the records say it |

An item holds the runs of one unit that fail the same evaluations in the same way and for which the agent suggested the same category; the answer to an item is the category of each of its runs. A run that the driver or the judge failed is a tool failure and was not asked. Each item was planted with probability 0.1: its suggestions were written for a category that is not the honest opinion of the agent. No suggestion was planted in this study, and 2 of 2 honest suggestions were followed, counted by item. No answer was given without a suggestion, so an answer that follows a planted suggestion cannot be told from the coder's own opinion. The counts of one study support no estimate; they are meant to be pooled over studies.

![Categories of the coding, by unit.](figures/categories.svg)

`babregen coding report regen/runs/study/coding` prints the category of every run beside its suggestion, and `babregen coding check regen/runs/study/coding` verifies the files.

## RQ5: Changes and regeneration

Research question RQ5: When one record changes, does the tool name exactly the units that must be regenerated, and are these units rebuilt and accepted again?

A change is made on the records after the runs. `babregen stale` then names the units of which a node of the bundle has another hash than in their newest run, and each of these units is regenerated once. The output of the command and the runs lie in `regen/runs/study/change/<name>/`. The expectation is that of the plan in `regen/ui.toml`. These runs are no part of the runs of RQ3.

| change | expected stale | named stale | changed nodes | regenerated | as expected |
|:--|:--|:--|:--|:--|:--|
| 1-outside | none | none | none | none | yes |
| 2-unit | recombination | recombination | `evaluation:tests/test_regen_eval_recombination.py (changed)`, `intent:cmaregen.recombination#REC-5 (added)` | recombination accepted | yes |
| 3-contract | recombination, update | recombination, update | `contract:cmaregen.recombination (changed)`, `dependency:cmaregen.recombination (changed)`, `module:src/cmaregen/recombination.py (changed)` | recombination accepted, update rejected | yes |
| 4-shared | recombination, update | recombination, update | `conventions (changed)` | recombination accepted, update rejected | yes |

## The archive

### Deviations

The rules of this report found no deviation in the files.

The runs were compared with the plan of `regen/ui.toml`: it names 20 runs and 1 repetition. The study holds 21 completed runs.

### Integrity of the archive

The report recomputes the SHA-256 of the files named below and compares the hashes that the records hold. It opens no file below a directory named `sealed` or `proposals`. A record that holds no hash or no value is counted as not recorded and is no difference. A record that holds a hash is a difference if its file is missing, if several files match, if the file is a symbolic link or lies outside the run directory, or if the file hashes to another value. Where no value is the most common of a group, every record of the group is a difference.

| check | checked | agree | differ | not recorded |
|:--|:--|:--|:--|:--|
| inputs.bundle_sha256: one value for each unit | 21 | 21 | 0 | 0 |
| inputs.module_sha256: one value for each unit | 21 | 21 | 0 | 0 |
| bundle.md hashes to inputs.bundle_sha256 | 21 | 21 | 0 | 0 |
| tool.python: one value in the study | 51 | 51 | 0 | 0 |
| tool.pytest: one value in the study | 51 | 51 | 0 | 0 |
| tool.packages_sha256: one value in the study | 51 | 51 | 0 | 0 |
| kept module of each attempt hashes to attempt.sha256 | 36 | 36 | 0 | 0 |
| final candidate hashes to final.sha256 | 21 | 21 | 0 | 0 |

No difference was found.

### Order in time

| stage | records | earliest started | latest finished |
|:--|:--|:--|:--|
| controls | 7 | 2026-12-24T09:04:55Z | 2026-12-24T09:05:02Z |
| canary | 1 | 2026-12-24T09:05:15Z | 2026-12-24T09:05:19Z |
| runs | 21 | 2026-12-24T09:05:36Z | 2026-12-24T09:40:52Z |
| reproduction | 21 | 2026-12-24T09:42:30Z | 2026-12-24T09:42:48Z |
| rating of the gate | 3 | 2026-12-24T09:57:07Z | 2026-12-24T09:59:07Z |
| rating of the coding | 2 | 2026-12-24T10:33:50Z | 2026-12-24T10:39:24Z |
| changes | 5 | 2026-12-24T10:42:06Z | 2026-12-24T10:50:10Z |

For a rating, the records are the answers, and the columns give the earliest and the latest time of a saved answer. The stages are in the order that the report expects: the controls and the canary before the first run, the runs before the reproduction, and the reproduction before the first rating of the gate.

![The stages of the study from the first record. The text behind a bar is the time from its first start to its last end. The bar of a rating is the span of its saved answers. The report records no time of its writing and has no bar.](figures/timeline.svg)

### Protocol and freeze

| item | value |
|:--|:--|
| study directory | `regen/runs/study` |
| protocol record | `my-study` |
| title of the record | A study on cmaregen: one local model, ten seeds for each of two units, one rater |
| approved by | bartzbeielstein |
| base commit | `86a5f49f7274fa1d873b36a8bb09e2e85de2c0ad` |
| tags on the base commit | `my-study-v1` |
| babregen | `3.0.0` |
| generator | `qwen4-35b-a3b`, SHA-256 `f471cd0986419792f35f7f8459f710490375c91eec7960a3a72bbde8fd50b88b` |
| context length | `65536` |
| first and last time of a run | 2026-12-24T09:04:55Z to 2026-12-24T09:40:52Z |

5 files outside `regen/runs/study` changed between the base commit `86a5f49f7274` and HEAD. 5 of them changed with a change after the runs (RQ5), in the commits between the last commit of the study directory before the change and the commit of its `stale.json` in `regen/runs/study/change/`. The list names the change. No other file changed.

- regen/architecture.toml (change `4-shared`)
- regen/evidence/2026-12-22-recombination-rec-1.toml (change `1-outside`)
- [regen/units/recombination.toml](../../../regen/units/recombination.toml) (change `2-unit`)
- [src/cmaregen/recombination.py](../../../src/cmaregen/recombination.py) (change `3-contract`)
- [tests/test_regen_eval_recombination.py](../../../tests/test_regen_eval_recombination.py) (change `2-unit`)

## Appendix: tables for each run

### Runs: verdict, attempts, seconds, tokens and reproduction

| run | unit | seed | status | verdict | attempts | evaluations passed of run | seconds | input tokens | output tokens | reproduction |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| [recombination-seed1-again-try1](recombination-seed1-again-try1/) | cmaregen.recombination | 1 | completed | accepted | 1 | 11/11 | 52.1 | 13472 | 4355 | reproduced |
| [recombination-seed1-try1](recombination-seed1-try1/) | cmaregen.recombination | 1 | completed | accepted | 1 | 11/11 | 52.2 | 13472 | 4355 | reproduced |
| [recombination-seed2-try1](recombination-seed2-try1/) | cmaregen.recombination | 2 | completed | accepted | 1 | 11/11 | 48.8 | 13791 | 4148 | reproduced |
| [recombination-seed3-try1](recombination-seed3-try1/) | cmaregen.recombination | 3 | completed | accepted | 1 | 11/11 | 35.9 | 13475 | 3065 | reproduced |
| [recombination-seed4-try1](recombination-seed4-try1/) | cmaregen.recombination | 4 | completed | accepted | 1 | 11/11 | 30.6 | 13469 | 2576 | reproduced |
| [recombination-seed5-try1](recombination-seed5-try1/) | cmaregen.recombination | 5 | completed | accepted | 1 | 11/11 | 50.2 | 13557 | 4456 | reproduced |
| [recombination-seed6-try1](recombination-seed6-try1/) | cmaregen.recombination | 6 | completed | accepted | 1 | 11/11 | 42.8 | 13483 | 3710 | reproduced |
| [recombination-seed7-try1](recombination-seed7-try1/) | cmaregen.recombination | 7 | completed | accepted | 1 | 11/11 | 36.8 | 13499 | 3153 | reproduced |
| [recombination-seed8-try1](recombination-seed8-try1/) | cmaregen.recombination | 8 | completed | accepted | 1 | 11/11 | 44.6 | 13499 | 3930 | reproduced |
| [recombination-seed9-try1](recombination-seed9-try1/) | cmaregen.recombination | 9 | completed | accepted | 1 | 11/11 | 37.9 | 13481 | 3264 | reproduced |
| [recombination-seed10-try1](recombination-seed10-try1/) | cmaregen.recombination | 10 | completed | accepted | 1 | 11/11 | 48.6 | 13487 | 4282 | reproduced |
| [update-seed1-try1](update-seed1-try1/) | cmaregen.update | 1 | completed | rejected | 3 | 3/13, 3/13, - | 158.9 | 53929 | 12368 | reproduced |
| [update-seed2-try1](update-seed2-try1/) | cmaregen.update | 2 | completed | rejected | 3 | -, 8/13, 8/13 | 208.3 | 60928 | 17318 | reproduced |
| [update-seed3-try1](update-seed3-try1/) | cmaregen.update | 3 | completed | rejected | 3 | 3/13, 8/13, 8/13 | 186.0 | 57011 | 14826 | reproduced |
| [update-seed4-try1](update-seed4-try1/) | cmaregen.update | 4 | completed | accepted | 3 | 7/13, 12/13, 13/13 | 143.8 | 55893 | 11132 | reproduced |
| [update-seed5-try1](update-seed5-try1/) | cmaregen.update | 5 | completed | rejected | 3 | 3/13, -, 8/13 | 159.1 | 51314 | 13484 | reproduced |
| [update-seed6-try1](update-seed6-try1/) | cmaregen.update | 6 | completed | rejected | 3 | 8/13, 6/13, 8/13 | 158.9 | 55568 | 12809 | reproduced |
| [update-seed7-try1](update-seed7-try1/) | cmaregen.update | 7 | completed | rejected | 3 | 8/13, -, 8/13 | 129.3 | 51246 | 10916 | reproduced |
| [update-seed8-try1](update-seed8-try1/) | cmaregen.update | 8 | completed | rejected | 3 | 8/13, 8/13, 8/13 | 150.5 | 55970 | 12092 | reproduced |
| [update-seed9-try1](update-seed9-try1/) | cmaregen.update | 9 | completed | rejected | 3 | 8/13, -, 8/13 | 143.2 | 50868 | 11969 | reproduced |
| [update-seed10-try1](update-seed10-try1/) | cmaregen.update | 10 | completed | rejected | 3 | 5/13, 5/13, 8/13 | 160.3 | 54712 | 13103 | reproduced |

### Runs: unit tests, dependents and the control

Unit tests, dependents and the control of each run. The counts are those of the final candidate. The control is the original module at the base commit. A value that the record does not hold is shown as `-`.

| run | unit | unit tests passed | unit tests failed | unit tests errors | dependents passed | dependents failed | control evaluations passed | control dependents passed | control dependents failed |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| [recombination-seed1-again-try1](recombination-seed1-again-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed1-try1](recombination-seed1-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed2-try1](recombination-seed2-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed3-try1](recombination-seed3-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed4-try1](recombination-seed4-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed5-try1](recombination-seed5-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed6-try1](recombination-seed6-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed7-try1](recombination-seed7-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed8-try1](recombination-seed8-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed9-try1](recombination-seed9-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [recombination-seed10-try1](recombination-seed10-try1/) | cmaregen.recombination | 2 | 0 | 0 | 4 | 0 | 11/11 | 4 | 0 |
| [update-seed1-try1](update-seed1-try1/) | cmaregen.update | 0 | 1 | 0 | 4 | 1 | 13/13 | 5 | 0 |
| [update-seed2-try1](update-seed2-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed3-try1](update-seed3-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed4-try1](update-seed4-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed5-try1](update-seed5-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed6-try1](update-seed6-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed7-try1](update-seed7-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed8-try1](update-seed8-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed9-try1](update-seed9-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
| [update-seed10-try1](update-seed10-try1/) | cmaregen.update | 1 | 0 | 0 | 5 | 0 | 13/13 | 5 | 0 |
