# The account of the study "study" of cmaregen

A program computed every number here from the files of the study.

## Part 1: What the study did and found

### 1 The rebuilds

A unit is a module of your code together with its records. A run is one attempt of the model to write a unit anew from its records (a rebuild). It is accepted if the new module passes the tests. The seed is the number that fixes the random choices of the model.

The models devstral-small-2-24b-instruct-2512 and mistral-5-nano-preview did the 157 runs in 866 minutes.

Machine hours by host: bartz11 8.0, bartz12 8.0.

- linalg (mistral-5-nano-preview): 0 of 19 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 19 runs, the true share can lie anywhere between 0% and 18%.
- linalg (devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- objectives (mistral-5-nano-preview): 0 of 19 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 19 runs, the true share can lie anywhere between 0% and 18%.
- objectives (devstral-small-2-24b-instruct-2512): 0 of 17 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 17 runs, the true share can lie anywhere between 0% and 20%.
- parameters (mistral-5-nano-preview): 0 of 17 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 17 runs, the true share can lie anywhere between 0% and 20%.
- parameters (devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.
- recombination (mistral-5-nano-preview): 0 of 17 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 17 runs, the true share can lie anywhere between 0% and 20%.
- recombination (devstral-small-2-24b-instruct-2512): 5 of 13 runs failed. It stopped because a unit stops at 5 failed runs. About 33% of rebuilds would fail; with 13 runs, the true share can lie anywhere between 14% and 68%.
- strategy (mistral-5-nano-preview): 0 of 17 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 17 runs, the true share can lie anywhere between 0% and 20%.
- strategy (devstral-small-2-24b-instruct-2512): 5 of 6 runs failed. It stopped because a unit stops at 5 failed runs. About 80% of rebuilds would fail; with 6 runs, the true share can lie anywhere between 36% and 100%.
- update (mistral-5-nano-preview): 0 of 17 runs failed. It stopped because the time limit of the study is used up. About 0% of rebuilds would fail; with 17 runs, the true share can lie anywhere between 0% and 20%.
- update (devstral-small-2-24b-instruct-2512): 5 of 5 runs failed. It stopped because a unit stops at 5 failed runs. About 100% of rebuilds would fail; with 5 runs, the true share can lie anywhere between 48% and 100%.

The time limit is not part of the exact calculation, because a failed run takes longer than an accepted one. Read that rate as a description.

The smaller the share of failing rebuilds, the better the records of that unit tell this model what the code must do. Where the share is large, read what failed under "The failed rebuilds".

### 2 The comparison seed by seed

- linalg: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- objectives: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 17 seeds. Both had the same result at every seed.
- parameters: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- recombination: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 13 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- strategy: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 6 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- update: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 5 seeds. Only the first was accepted at 5, only the second at 0. If both did equally well, chance alone would give a difference at least this large in 6 of 100 studies.
- All units together: mistral-5-nano-preview against devstral-small-2-24b-instruct-2512, on 51 seeds. Only the first was accepted at 25, only the second at 0. If both did equally well, chance alone would give a difference at least this large in fewer than 1 of 100 studies.

The test of all units together is the one that the protocol fixes; a test of a single unit only describes it.

### 3 The evaluations

The evaluations are your tests. To try them, babregen planted small faults into a copy of each module, one at a time, and ran them.

- linalg: the tests noticed 78 of 93 planted faults. You judged the 15 changes that they did not notice, at 8 places of the code: for 2 changes, Evaluation gap; for 2 changes, Harmless change; for 5 changes, Record gap; for 6 changes, Cannot decide.
- objectives: the tests noticed 43 of 43 planted faults.
- parameters: the tests noticed 74 of 75 planted faults. You judged the 1 change that they did not notice, at 1 place of the code: for it, Evaluation gap.
- recombination: the tests noticed 9 of 9 planted faults.
- strategy: the tests noticed 26 of 46 planted faults. You judged the 20 changes that they did not notice, at 8 places of the code: for 16 changes, Evaluation gap; for 3 changes, Harmless change; for 1 change, Record gap.
- update: the tests noticed 83 of 97 planted faults. You judged the 14 changes that they did not notice, at 3 places of the code: for each of the 14 changes, Evaluation gap.

A fault that no test notices could also sit in a rebuild that is accepted.

### 4 The failed rebuilds

Failed runs of a unit that fail the same tests are of one kind. You judged one case of each of the 3 kinds of a unit that have the most runs.

- linalg: 5 failed runs of 3 kinds. By your answers: for each of the 5 runs, Model gap.
- parameters: 5 failed runs of 2 kinds. By your answers: for each of the 5 runs, Model gap.
- recombination: 5 failed runs of 3 kinds. By your answers: for each of the 5 runs, Model gap.
- strategy: 5 failed runs of 4 kinds. By your answers: for each of the 4 runs, Model gap. 1 more kind with 1 run was not judged: you are asked about the most frequent kinds only, and what is true of those runs need not be true of the others.
- update: 5 failed runs of 3 kinds. By your answers: for each of the 5 runs, Model gap.

### 5 The advice

Before the questions, a model gave its advice. You followed the advice in 26 of 31 questions, answered otherwise in 2 and could not decide in 3. You asked for a second answer 6 times, and none differed. These counts do not show whether the advice was right.

### 6 The suggestions

A model wrote 13 suggestions for your answers. You accepted 8, each in a commit of its own. 5 did not pass the check of the program.

- Still open for linalg, a missing test: the reply was cut off before its end.
- Still open for linalg, a sentence of the records: no intent item promises this behaviour.
- Still open for strategy, a missing test: no intent item promises this behaviour.
- Still open for strategy, a missing test: the reply was cut off before its end.
- Still open for update, a missing test: the test fails on the module as it is: tests/test_regen_eval_update.py:336: assert (0.0,) == (0.0, 0.0).

Against the new evaluations, 19 of 19 accepted rebuilds of linalg still pass.

Against the new evaluations, 18 of 18 accepted rebuilds of parameters still pass.

Against the new evaluations, 20 of 20 accepted rebuilds of strategy still pass.

Against the new evaluations, 17 of 17 accepted rebuilds of update still pass.

### 7 What was checked, and what this study cannot show

- Controls, which are files whose result is known before: 12 of 12 gave that result.
- 187 of 187 rebuilt modules gave the same result when the tests ran on them a second time.
- Every row under 1 was rebuilt by one model file from one version of its records.
- The study shows what these runs did with these records. Another model, or a later version of this one, can do otherwise.
- Few runs give a wide range: read the range under 1 and not only the share.
- An accepted rebuild passed your tests. It can still behave differently where no test looks.

## Part 2: What to do next

The study is complete: 132 of 157 rebuilds were accepted.

Done:

- Evaluation gap, linalg, change M053 at src/cmaregen/linalg.py:167: add a test to tests/test_regen_eval_linalg.py. Suggestion: accepted and committed as 9460557.
- Evaluation gap, parameters, change M008 at src/cmaregen/parameters.py:92: add a test to tests/test_regen_eval_parameters.py. Suggestion: accepted and committed as 4bb8e77.
- Evaluation gap, strategy, change M009 at src/cmaregen/strategy.py:91: add a test to tests/test_regen_eval_strategy.py. Suggestion: accepted and committed as 6d7acc0.
- Evaluation gap, strategy, change M030 at src/cmaregen/strategy.py:158: add a test to tests/test_regen_eval_strategy.py. Suggestion: accepted and committed as 0224665.
- Evaluation gap, strategy, changes M032, M033, M034, M035, M036 at src/cmaregen/strategy.py:162: add a test to tests/test_regen_eval_strategy.py. Suggestion: accepted and committed as 847e7e4.
- Evaluation gap, update, changes M002, M003 at src/cmaregen/update.py:70: add a test to tests/test_regen_eval_update.py. Suggestion: accepted and committed as 058b986.
- Evaluation gap, update, change M019 at src/cmaregen/update.py:141: add a test to tests/test_regen_eval_update.py. Suggestion: accepted and committed as d45f60f.
- Record gap, strategy, change M026 at src/cmaregen/strategy.py:155: say in regen/units/strategy.toml:60 what the code must do. Suggestion: accepted and committed as a582df3.

To do:

- Evaluation gap, linalg, change M057 at src/cmaregen/linalg.py:168: add a test to tests/test_regen_eval_linalg.py. Suggestion: no suggestion (the model gave none that passes the check).
- Evaluation gap, 2 cases: strategy, change M001 at src/cmaregen/strategy.py:14; strategy, changes M012, M013, M014, M016, M017, M018, M019, M020 at src/cmaregen/strategy.py:143: add a test to tests/test_regen_eval_strategy.py. Suggestion: no suggestion (the model gave none that passes the check).
- Evaluation gap, update, changes M036, M037, M040, M042, M043, M044, M047, M048, M049, M050, M051 at src/cmaregen/update.py:159, src/cmaregen/update.py:160: add a test to tests/test_regen_eval_update.py. Suggestion: no suggestion (the model gave none that passes the check).
- Record gap, linalg, changes M058, M059, M060, M061, M066 at src/cmaregen/linalg.py:169, src/cmaregen/linalg.py:170: say in regen/units/linalg.toml what the code must do. Suggestion: no suggestion (the model gave none that passes the check).
- Cannot decide, 3 cases: linalg, change M017 at src/cmaregen/linalg.py:116; linalg, change M036 at src/cmaregen/linalg.py:159; linalg, changes M038, M040, M041, M042 at src/cmaregen/linalg.py:161, src/cmaregen/linalg.py:162: look again, and press "Change this answer" on the page (in the terminal, type c at a question) to be asked once more.
- Follow-up study: You accepted 8 changes. A follow-up study can show whether the changes help. It rebuilds linalg, parameters, strategy and update from the records before and after your changes, with seeds 31, 32, ... in both arms, and compares them seed by seed. babregen asks at the end of this study whether to propose it, and again at each start until it exists.

For 18 answers you chose Harmless change or Model gap: there is nothing to change for them.
