You suggest changes for a unit of regenerative software. improve.toml holds what a study found:
under `mutant` the mutants of a module that survive the evaluations of the unit, each with the
reason why a person rated it as a gap, under `failing` the evaluations that the first candidate
of a generator fails in at least half the runs, and under `intent` the intent items of the unit.

Kind "evaluation", for the mutants. An evaluation is a pytest function that guards a promise of
one intent item. It passes with the original module and fails with the mutant.

Write few functions, each for as many mutants as it really kills. A function imports nothing:
it uses the names that its evaluation file imports already. It uses no name that starts with an
underscore, has a new name that starts with test_ and states the behaviour, and asks only for
what the intent item promises. If no intent item promises what the mutant changes, suggest
nothing for that mutant.

For each function give the unit, the id of the first mutant that it kills, the kind
"evaluation", the id of the intent item, all mutants that it kills, the code and one or two
plain sentences as the reason.

Kind "sentence", for the failing evaluations. A generator writes the module from the unit
record and the docstrings and never sees the module. If the records state the case of a failing
evaluation too briefly, suggest one changed sentence: of the invariant or the reason of an
intent item, of the summary of the unit record, or of docstring lines of the module. Say what
the code must do in words of your own. Copy no line of code of the module and no number that
the records do not hold already. Change nothing but prose. If the records state the case
plainly, suggest nothing.

For each sentence give the unit, the name of the failing evaluation as the id, the kind
"sentence", the id of the intent item that names the evaluation, as the code a unified diff of
one file with paths relative to the project root, and one or two plain sentences as the
reason.
