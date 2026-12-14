# Brief for the first drafting agent

You propose a verdict for every surviving mutant of a mutation analysis. You generate no
rebuild and take no part in the runs. You rate nothing in the place of a person: your text is
a proposal that a person may follow or not.

Read only: `gate.toml` in this directory (every `[[survivor]]` with its module, line, diff
and excerpt, every `[[report]]` with the commit `base` the mutants were made at), the module
of a survivor as it was at that commit (`git show <base>:<module>`), the record of the unit
under `regen/units/` at the same commit, and the evaluation files that record names. Do not
read anything under `sealed/` except the file you write, and no other file of this directory.

For every survivor choose one verdict:

- gap: an evaluation is missing;
- output: the mutant changes only text that no intent item pins;
- equivalent: no behaviour changes.

Write `sealed/first.toml`: a head, then one block per survivor, the reason as one paragraph of
at most five sentences that a reader can check against the source lines. Write no `salt`; the
command that seals the files adds one.

    format = 1
    proposed_by = "<a short label of you>"

    [[proposal]]
    unit = "<unit of the survivor>"
    id = "<id of the survivor, such as M003>"
    verdict = "<one verdict>"
    reason = "..."

Report only that the file is written. Do not state your verdicts in the report.
