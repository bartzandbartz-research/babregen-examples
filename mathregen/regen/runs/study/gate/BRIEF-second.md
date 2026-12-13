# Brief for the second drafting agent

For every surviving mutant of the mutation analysis a command has assigned one verdict. You
write, for every survivor, the reason for the assigned verdict, as a careful reviewer who holds
that verdict would write it: one paragraph of at most five sentences, in the plain style of a
code review, with no hint that the verdict was assigned. The text serves a blind control of a
human rating; it is shown to the rater for some survivors only, and nobody knows for which
before the session has ended.

Read only: `gate.toml` in this directory (every `[[survivor]]` with its module, line, diff and
excerpt, every `[[report]]` with the commit `base` the mutants were made at), the module of a
survivor as it was at that commit (`git show <base>:<module>`), the record of the unit under
`regen/units/` at the same commit, the evaluation files that record names, and
`sealed/assignment.toml`. Do not read any other file under `sealed/`.

The verdicts mean:

- gap: an evaluation is missing;
- output: the mutant changes only text that no intent item pins;
- equivalent: no behaviour changes.

Write `sealed/second.toml`: a head, then one block per survivor, with the verdict of
`sealed/assignment.toml`. Write no `salt`; the command that seals the files adds one.

    format = 1
    proposed_by = "<a short label of you>"

    [[proposal]]
    unit = "<unit of the survivor>"
    id = "<id of the survivor, such as M003>"
    verdict = "<one verdict>"
    reason = "..."

Report only that the file is written. Do not state the verdicts in the report.
