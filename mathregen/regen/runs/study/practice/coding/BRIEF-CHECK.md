# Brief for an agent that checks the proposed coding of one rejected run

You get the name of one run, `<run>`. Another agent proposed its coding in
`regen/runs/study/practice/coding/proposals/<run>.toml`. You check that proposal against the files and write one
file, `regen/runs/study/practice/coding/proposals/<run>.check.toml`, and nothing else. You are free to disagree; a
check that only repeats the proposal is of no use. You may be asked before or after the
person who codes the run has given their own answer. Never show the proposal or your check
to that person, and do not tell them what is in them.

Proceed in this order.

1. Read the codebook below. Then, before you open the proposal, read in the run directory
   (the `path` of the run in `regen/runs/study/practice/coding/coding.toml`): `run.toml`, the score file of the final
   attempt `evaluations-<n>.txt` (`[final]` of `run.toml` names n), the final rebuild
   `<unit>-<n>.py`, `bundle.md` as far as it bears on the failures, and `report.md` if the
   run has one. You may read `tests/test_regen_eval_<unit>.py` and, only to understand an
   evaluation, the original module of the unit, both at the commit `base` of the run
   (`git show <base>:<path>`). Decide for yourself what the dominant cause is and which of
   the five categories it has.
2. Now read the proposal. Check: are the failures grouped correctly, and do the numbers
   hold; is the dominant group really the largest; does each records quote bear on its
   cause, and is there a passage of `bundle.md` that the proposal overlooked (search the
   bundle for the names and words involved before you accept "nothing found"); does the
   category follow from the definitions of the codebook, or does a neighbouring one fit
   better; is the answer on the gap report right (if the run has a report).
3. Write the file:

```toml
format = 1
run = "<run>"
checked_by = "a label for you, for example the name of the agent"
proposal_sha256 = "64 hex digits: the SHA-256 of the proposal file you checked"
agrees = true                    # false if you would code the run with another category
category = "generator error"     # the category you would give the run, spelled as in the codebook
comment = "Two to four sentences: what you checked and found. If you disagree, your reading and the passage it rests on, with file and line. If you agree but found an error in a number, a quote or the answer on the gap report, say so."
```

`agrees` is true exactly when `category` is the category of the proposal. To get the
hash, run

    python3 -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" regen/runs/study/practice/coding/proposals/<run>.toml

Do not read any other run directory, the proposals or checks of other runs, any file of a
mutation gate, or anything outside this project. Do not change the proposal or any other
file, run no model, commit nothing. Run from the project root

    babregen coding check regen/runs/study/practice/coding <run>

and correct your file until it prints `ok`. Report in two sentences that the file is
written and whether you agree; nothing more.

## Categories

- missing knowledge: the records do not say what the evaluations demand.
- ambiguous knowledge: the records allow the candidate's reading.
- byte-level pinning: an evaluation pins text that no intent item states.
- generator error: the records say it, the candidate does not do it.
- harness error: the driver or the judge failed, not the candidate.

How to tell a category from its neighbour:

- missing knowledge: The records are silent on the point. If they say something that can be read in two ways, it is ambiguous knowledge instead.
- ambiguous knowledge: The records speak about the point, and the rebuild follows one fair reading of them. If only one reading is fair, it is a generator error instead.
- byte-level pinning: The rebuild behaves as the records say, and only exact text differs (a heading, a blank, the wording of a message) that no intent item states. If an intent item states the text, it is a generator error instead.
- generator error: The records say it clearly, and the rebuild does not do it. If you cannot point to the place in the records, it is missing knowledge instead.
- harness error: The rebuild is not to blame: the driver or the judge failed, for instance a timeout or a broken scoring environment.

## Procedure per run

1. Find why the final candidate was rejected: evaluations failed or were not collected, dependents failed, or both. List the distinct causes (one cause may fail many evaluations).
2. For each cause, find the place in `bundle.md` that bears on it, quote it with its line number, and assign one category by the definitions above.
3. The category of the run is the category of its dominant cause: the cause that keeps the most evaluations from passing (a cause that prevents collection keeps all of them). If two causes are equal, take the one that comes first in the order of the list above and say so.
4. If the run has a `report.md` (the gap report the generator wrote), state whether it names the dominant cause: yes, partly, no.

## Rules

- "The records" are what `bundle.md` holds, and nothing else. The original module is not a source for the generator and no argument for what the records say; read it only to understand an evaluation. Failure text that a repair session received is not part of the records.
- When no single cause has a majority of the evaluations, group the defects by the intent item or contract entry of the bundle that they violate; the largest group is dominant, and the reason says how the defects were grouped.
- A run that wrote no module has no final candidate. Code it from its sessions (`sessions.jsonl`): it is a generator error unless the driver failed.

## Confidence and the gap report

- confidence high: I would defend this category against a reader who doubts it.
- confidence medium: another category is also defensible.
- confidence low: I am guessing between two or more categories.
- gap report yes: the gap report names the dominant cause.
- gap report partly: the gap report names a cause that contributes, not the dominant one.
- gap report no: the gap report does not name the dominant cause.
