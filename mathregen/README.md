# mathregen

Math functions that are kept regenerable with
[babregen](https://advm1.gm.fh-koeln.de/~bartz/babregen/): each module can be deleted and
written again from the records in `regen/`. The package is an example of the repository
[babregen-examples](https://github.com/bartzandbartz-research/babregen-examples).

```python
from mathregen import fibonacci, nth_prime

fibonacci(10)  # 55, counted from fibonacci(0) == 0
nth_prime(10)  # 29, counted from nth_prime(1) == 2
```

| module | function | index starts at |
|:--|:--|:-:|
| `mathregen.fibonacci` | `fibonacci(n)`, the n-th Fibonacci number | 0 |
| `mathregen.primes` | `nth_prime(n)`, the n-th prime number | 1 |

Both functions take an `int` and return an `int`. A `bool`, a `float` or a string raises
`TypeError`; an index below the first one raises `ValueError`.

## Develop

```bash
make sync     # environment
make test     # unit tests and durable evaluations
make guard    # babregen check --strict and ruff
make score    # judge the candidates in candidates/ with babregen score
```

## What is here

| path | content |
|:--|:--|
| `src/mathregen/` | the two modules and the package `__init__` |
| `tests/` | unit tests, and the durable evaluations `test_regen_eval_*.py` (marker `regen`) |
| `regen/` | the records: `architecture.toml`, `units/`, `decisions/` |
| `regen/schemas/` | JSON Schemas of the records, the output of `babregen help schema KIND`, read by the editor |
| `regen/runs/` | the archive of model runs (`babregen run`): for each of three decision records a canary run and one run for each unit. The runs of 2026-12-02 were made with babregen 0.5.0 and Qwen3-Coder-30B-A3B-Instruct under the record `regen-protocol`, which is superseded. The runs of 2026-12-04 were made with babregen 0.7.0 and Qwen4-35B-A3B under the record `regen-protocol-qwen4`, which is superseded as well. The runs of 2026-12-10 were made with babregen 0.11.0 and the same model under the active record `regen-protocol-qwen4-0-11`, from the bundle of that release. The name of a run directory starts with the date of the run. Where an output of pytest in the archive held the home directory of the machine, it is written as `/Users/USER` |
| `candidates/` | hand-written candidate modules for `babregen score`: `fibonacci_doubling.py` is accepted, `fibonacci_binet.py` is rejected (floating-point error from n = 71 on), `primes_sieve.py` is a sieve for the second unit |
| `templates/study/` | the files of a study as the tutorial [The full workflow](https://advm1.gm.fh-koeln.de/~bartz/babregen/docs/tutorials/full-workflow-setup.html) uses them: the three helper scripts `propose_gate.py`, `propose_coding.py` and `propose_improve.py` for the gate, the coding and the suggestions after the report, `agents.toml` for the buttons of the interface babregen-slm, and `plan.toml`, the plan of the study as data, which `babregen plan` writes into `regen/ui.toml`. They are templates: the tutorial copies them, and nothing in this folder is read by a command until then. They need babregen 2.0.0 |
| `.taplo.toml`, `.vscode/` | editor support for the TOML records: schemas, a task that runs `babregen check`, snippets |

## Commands that need git

`babregen score` and `babregen run` judge against the last commit, so the project must
be in a git repository; a subfolder of one, as here, is fine. `score` does not look at
the working tree: it judges the last commit and the candidate file you name, so an
uncommitted edit of a record, a test or another module is not part of the verdict. Only
`local` refuses a dirty working tree, that is a dirty file inside this directory; a
dirty file elsewhere in the repository does not matter. Commit your changes first.
`make score` runs in place and writes its run directory to a temporary directory, so the
working tree stays clean (`--out DIR` chooses another).

```bash
babregen score fibonacci candidates/fibonacci_doubling.py   # accepted, exit 0
babregen score fibonacci candidates/fibonacci_binet.py      # rejected, exit 1
babregen score primes candidates/primes_sieve.py            # accepted, exit 0
```

`babregen check`, `context`, `deletion-test`, `measures`, `compact` and `mutate` work in
place.
