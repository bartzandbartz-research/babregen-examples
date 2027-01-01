# The account of the study "study-2" of cmaregen

A program computed every number here from the files of the study.

## Part 1: What the study did and found

### 1 The rebuilds

A unit is a module of your code together with its records. A run is one attempt of the model to write a unit anew from its records (a rebuild). It is accepted if the new module passes the tests. The seed is the number that fixes the random choices of the model.

The models devstral-small-2-24b-instruct-2512 and mistral-5-nano-preview did the 115 runs in 872 minutes.

Machine hours by host: bartz11 8.1, p040025 8.1.

- linalg (records before, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- linalg (records before, devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- linalg (records now, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- linalg (records now, devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- parameters (records before, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- parameters (records before, devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- parameters (records now, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- parameters (records now, devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- strategy (records before, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- strategy (records before, devstral-small-2-24b-instruct-2512): 5 of 6 runs failed. It stopped because a unit stops at 5 failed runs. About 80% of rebuilds would fail; with 6 runs, the true share can lie anywhere between 36% and 100%.
- strategy (records now, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- strategy (records now, devstral-small-2-24b-instruct-2512): 5 of 9 runs failed. It stopped because a unit stops at 5 failed runs. About 50% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 21% and 86%.
- update (records before, mistral-5-nano-preview): 0 of 9 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 9 runs, the true share can lie anywhere between 0% and 34%.
- update (records before, devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- update (records now, mistral-5-nano-preview): 0 of 7 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 7 runs, the true share can lie anywhere between 0% and 41%.
- update (records now, devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.

The time limit is not part of the exact calculation, because a failed run takes longer than an accepted one. Read that rate as a description.

The smaller the share of failing rebuilds, the better the records of that unit tell this model what the code must do. Where the share is large, read what failed under "The failed rebuilds".

### 2 The comparison seed by seed

- linalg, records before: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- parameters, records before: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- strategy, records before: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 6 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- update, records before: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- All units together, records before: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 21 seeds. Only the first was accepted at 20, only the second at 0. If both did equally well, chance alone would give a difference at least this large in fewer than 1 of 100 studies.
- linalg, mistral-5-nano-preview: the records before your changes against the records after them, on 9 seeds. Both had the same result at every seed.
- parameters, mistral-5-nano-preview: the records before your changes against the records after them, on 9 seeds. Both had the same result at every seed.
- strategy, mistral-5-nano-preview: the records before your changes against the records after them, on 9 seeds. Both had the same result at every seed.
- update, mistral-5-nano-preview: the records before your changes against the records after them, on 7 seeds. Both had the same result at every seed.
- All units together, mistral-5-nano-preview: the records before your changes against the records after them, on 34 seeds. Both had the same result at every seed.
- linalg, devstral-small-2-24b-instruct-2512: the records before your changes against the records after them, on 5 seeds. Both had the same result at every seed.
- parameters, devstral-small-2-24b-instruct-2512: the records before your changes against the records after them, on 5 seeds. Both had the same result at every seed.
- strategy, devstral-small-2-24b-instruct-2512: the records before your changes against the records after them, on 6 seeds. Only the first was accepted at 0, only the second at 2. If both did equally well, chance alone would give a difference at least this large in 50 of 100 studies.
- update, devstral-small-2-24b-instruct-2512: the records before your changes against the records after them, on 5 seeds. Both had the same result at every seed.
- All units together, devstral-small-2-24b-instruct-2512: the records before your changes against the records after them, on 21 seeds. Only the first was accepted at 0, only the second at 2. If both did equally well, chance alone would give a difference at least this large in 50 of 100 studies.
- linalg, records now: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- parameters, records now: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- strategy, records now: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 9 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- update, records now: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- All units together, records now: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 24 seeds. Only the first was accepted at 20, only the second at 0. If both did equally well, chance alone would give a difference at least this large in fewer than 1 of 100 studies.

The test of all units together is the one that the protocol fixes; a test of a single unit only describes it.

### 3 The evaluations

The evaluations are your tests. To try them, babregen planted small faults into a copy of each module, one at a time, and ran them.

- linalg: the tests noticed 79 of 93 planted faults. You judged the 14 changes that they did not notice, at 7 places of the code: for 12 changes, Evaluation gap; for 2 changes, Harmless change.
- parameters: the tests noticed 75 of 75 planted faults.
- strategy: the tests noticed 33 of 46 planted faults. You judged the 13 changes that they did not notice, at 5 places of the code: for 12 changes, Evaluation gap; for 1 change, Harmless change.
- update: the tests noticed 86 of 97 planted faults. You judged the 11 changes that they did not notice, at 1 place of the code: for each of the 11 changes, Evaluation gap.

A fault that no test notices could also sit in a rebuild that is accepted.

### 4 The failed rebuilds

Failed runs of a unit that fail the same tests are of one kind. You judged one case of each of the 3 kinds of a unit that have the most runs.

- linalg: 5 failed runs of 3 kinds. By your answers: for each of the 5 runs, Model gap.
- linalg: 5 failed runs from the records before your changes, counted and not judged.
- parameters: 5 failed runs of 2 kinds. By your answers: for each of the 5 runs, Model gap.
- parameters: 5 failed runs from the records before your changes, counted and not judged.
- strategy: 5 failed runs of 5 kinds. By your answers: for each of the 3 runs, Model gap. 2 more kinds with 2 runs were not judged: you are asked about the most frequent kinds only, and what is true of those runs need not be true of the others.
- strategy: 5 failed runs from the records before your changes, counted and not judged.
- update: 5 failed runs of 4 kinds. By your answers: for each of the 4 runs, Model gap. 1 more kind with 1 run was not judged: you are asked about the most frequent kinds only, and what is true of those runs need not be true of the others.
- update: 5 failed runs from the records before your changes, counted and not judged.

### 5 The advice

Before the questions, a model gave its advice. You followed the advice in 20 of 21 questions and answered otherwise in 1. These counts do not show whether the advice was right.

### 6 What was checked, and what this study cannot show

- Controls, which are files whose result is known before: 8 of 8 gave that result.
- 139 of 139 rebuilt modules gave the same result when the tests ran on them a second time.
- Every row under 1 was rebuilt by one model file, from its records before your changes and from its records now.
- The study shows what these runs did with these records. Another model, or a later version of this one, can do otherwise.
- Few runs give a wide range: read the range under 1 and not only the share.
- An accepted rebuild passed your tests. It can still behave differently where no test looks.

## Part 2: What to do next

The study is complete: 75 of 115 rebuilds were accepted.

Did your changes help?

- mistral-5-nano-preview: with the records after your changes the same rebuilds were accepted, so this study shows no difference (34 seeds of all units together).
- devstral-small-2-24b-instruct-2512: with the records after your changes 2 more and 0 fewer rebuilds were accepted (21 seeds of all units together).

To do:

- Evaluation gap, 5 cases: linalg, change M017 at src/cmaregen/linalg.py:116; linalg, changes M038, M040, M041, M042 at src/cmaregen/linalg.py:161, src/cmaregen/linalg.py:162; linalg, change M046 at src/cmaregen/linalg.py:163; linalg, change M057 at src/cmaregen/linalg.py:168; linalg, changes M058, M059, M060, M061, M066 at src/cmaregen/linalg.py:169, src/cmaregen/linalg.py:170: add a test to tests/test_regen_eval_linalg.py. Suggestion: no suggestion yet.
- Evaluation gap, 4 cases: strategy, change M001 at src/cmaregen/strategy.py:14; strategy, changes M012, M013, M014, M016, M017, M018, M019, M020 at src/cmaregen/strategy.py:143; strategy, change M026 at src/cmaregen/strategy.py:155; strategy, changes M040, M042 at src/cmaregen/strategy.py:166: add a test to tests/test_regen_eval_strategy.py. Suggestion: no suggestion yet.
- Evaluation gap, update, changes M036, M037, M040, M042, M043, M044, M047, M048, M049, M050, M051 at src/cmaregen/update.py:159, src/cmaregen/update.py:160: add a test to tests/test_regen_eval_update.py. Suggestion: no suggestion yet.

For 14 answers you chose Harmless change or Model gap: there is nothing to change for them.

When the list is done, run babregen again: a follow-up study shows whether fewer rebuilds fail.
