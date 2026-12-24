# spanregen

Sets of integers that are stored as spans, kept regenerable with
[babregen](https://advm1.gm.fh-koeln.de/~bartz/babregen/): each module can be deleted and
written again from the records in `regen/`. The package is an example of the repository
[babregen-examples](https://github.com/bartzandbartz-research/babregen-examples). It
is the step after `mathregen`: four modules instead of two, and the modules depend on
each other.

```python
from spanregen import Span, difference, normalize, parse, render

normalize([Span(4, 5), Span(1, 3)])  # one span, from 1 to 5
a = parse("1..6, 10..12")
render(difference(a, parse("3..4, 11")))  # '1..2,5..6,10,12'
```

| module | public names | imports |
|:--|:--|:--|
| `spanregen.span` | `Span(lo, hi)`, a closed interval of integers | nothing |
| `spanregen.spanset` | `normalize(spans)`, the normal form of a set | `span` |
| `spanregen.algebra` | `union`, `intersection`, `difference` | `span`, `spanset` |
| `spanregen.notation` | `parse(text)`, `render(spans)` | `span`, `spanset` |

A span includes both of its ends. The normal form is a tuple of spans in increasing
order that neither overlap nor touch, so that every set of integers has exactly one
normal form. The text notation writes a set as `-3..2,7,10..12`.

## What is harder than in mathregen

| | mathregen | spanregen |
|:--|:--|:--|
| units | 2, independent | 4, in a dependency order |
| public names | 2 functions | 1 class and 6 functions |
| values | `int` | a value type with an invariant, tuples of it, text |
| oracle of the evaluations | tables of known values | Python sets of integers, on every case of a small universe |

A generator that rewrites `algebra` or `notation` sees the contract of `span` and
`spanset`, not their source, and has to build on it.

## Develop

```bash
make sync     # environment
make test     # unit tests and durable evaluations
make guard    # babregen check --strict and ruff
make demo     # two sets and their union, intersection and difference
```

## What is here

| path | content |
|:--|:--|
| `src/spanregen/` | the four modules and the package `__init__` |
| `tests/` | unit tests, and the durable evaluations `test_regen_eval_*.py` (marker `regen`) |
| `regen/` | the records: `architecture.toml`, `units/`, `decisions/` |
| `regen/schemas/` | JSON Schemas of the records, the output of `babregen help schema KIND`, read by the editor |
| `regen/runs/` | the archive: the mutation reports (`mutate/`), and the model runs (`babregen run`) of 2026-12-01 with babregen 0.4.0 under the decision record `regen-protocol`: a canary run and one run for each unit. `span` and `spanset` were accepted; `algebra` (it listed every integer, and ran into the time limit on long spans) and `notation` (it read malformed text) were rejected. The folder `2026-12-10-rescore/` holds no model run: the final candidates of the four runs were judged again with babregen 0.11.0 (`babregen rescore`), from the bundle of that release, and every verdict was the same. Where an output of pytest in the archive held the home directory of the machine, it is written as `/Users/USER` |
| `templates/study/` | the files of a study with the interface babregen-slm: `protocol.toml` and `plan.toml`, from which the freeze writes the protocol record and `regen/ui.toml`, `agents.toml` for the buttons of the gate, the coding and the suggestions, and the three helper scripts `propose_gate.py`, `propose_coding.py` and `propose_improve.py`, which are the files of `mathregen/` unchanged. The plan names five seeds for each unit and one repetition, 21 runs. They are templates: nothing in this folder is read by a command until a study is frozen. They need babregen 2.0.0 |
| `.taplo.toml`, `.vscode/` | editor support for the TOML records, as in `mathregen/` |

## Commands that need git

`babregen score` and `babregen run` judge against the last commit, as in `mathregen/`.
`babregen check`, `context`, `deletion-test`, `measures`, `compact` and `mutate` work in
place.
