# Brief for an agent that proposes the coding of one rejected run

You get the name of one run, `<run>`. It is one of the runs listed in `regen/runs/study/practice/coding/coding.toml`;
the `path` of its table is its run directory, and `base` is the commit it was judged
against. You write one file, `regen/runs/study/practice/coding/proposals/<run>.toml`, and nothing else. A person codes
the same run; your proposal is shown to that person only after they have saved their own
answer, and the person decides. You may be asked before or after the person has given their
own answer. Never show your proposal to the person who codes the run, and do not tell them
what is in it; they must answer on their own first.

Read the codebook below, then in the run directory `run.toml`, `bundle.md` (all the
generator saw), the final rebuild `<unit>-<n>.py` (`[final]` of `run.toml` names n),
`evaluations-<n>.txt`, `dependents.txt`, `unit_tests.txt` and, if the run has one,
`report.md`. You may read the evaluation file `tests/test_regen_eval_<unit>.py` and, only
to understand an evaluation, the original module of the unit, both at the commit `base`
(`git show <base>:<path>`).

Do not read any other run directory, the proposals or checks of other runs, any file of a
mutation gate, or anything outside this project. Run no model, change no other file,
commit nothing.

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

## Output

```toml
format = 1
run = "<run>"
proposed_by = "a label for you, for example the name of the agent"
final_attempt = 3                # as in run.toml; leave it out if the run wrote no module
category = "generator error"     # one of the five categories, spelled as above
confidence = "high"              # high | medium | low
dominant_group = 1               # number of the dominant group below, counted from 1
dominant_cause = "One or two sentences."
reason = "Why this category and not the neighbouring one. At most four sentences."
evaluations_failed = 5           # failing or erroring evaluations of the final attempt
evaluations_total = 16
gap_report = "partly"            # yes | partly | no; only if the run has a report.md
gap_report_comment = "One sentence."   # only if the run has a report.md

[[quote]]                        # only if the run has a report.md and gap_report is yes or partly
role = "gap report"
file = "report.md"
line = 12
text = "the exact text of that line"

[[group]]                        # one table per distinct cause, at most six, largest first
title = "Short name of the cause"
category = "generator error"
evaluations = 4                  # how many evaluations of the final attempt this cause fails
tests = ["tests/test_regen_eval_x.py::test_x"]   # their node ids, as in the score file
expected = "What the evaluations demand, in plain words, one or two sentences."
delivered = "What the rebuild does instead, one or two sentences."
records_searched = ""            # if no passage of bundle.md bears on the cause: what you searched for

[[group.quote]]                  # one to six per group
role = "score"                   # score | records | rebuild | evaluation | gap report
file = "evaluations-3.txt"       # relative to the run directory; an evaluation file as tests/...
line = 120
text = "the exact text of the line; several consecutive lines are joined with \n"
```

Every group needs at least one quote of role `score` and one of role `rebuild`, and one of
role `records` unless `records_searched` says that nothing was found. `evaluations` of a
group equals the number of its `tests`. The groups together name every failing evaluation,
so `evaluations_failed` equals the number of distinct node ids over all groups; an
evaluation that fails by two causes is listed under both, so the numbers of the groups may
add up to more than `evaluations_failed`. The dominant group is the one with the most
evaluations, and its category is the category of the run. Write plain English that a reader
without the files understands; name no other run and no expectation about the outcome.

## The quote rules

`babregen coding check` compares every quote with the file it names. A quote is one to six
consecutive lines, copied exactly (spaces at the start and the end of a line do not count;
several lines are joined with `\n`). `line` is the number of the first quoted line, counted from 1. Of
one long line you may quote a contiguous part of at least 20 characters instead of the
whole line. `file` is relative to the run directory; a file that starts with `tests/` or
`src/` is read at the commit `base` of the run (see `regen/runs/study/practice/coding/coding.toml`), not from the
working tree, and is written as that path, for example `tests/test_regen_eval_<unit>.py`.

Before you finish, run from the project root

    babregen coding check regen/runs/study/practice/coding <run>

and correct the file until it prints `ok`. Report in two sentences that the file is
written and whether the check passed; do not repeat the proposal in your report.
