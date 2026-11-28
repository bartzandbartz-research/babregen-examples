# mathregen

Math functions that are kept regenerable with
[babregen](https://advm1.gm.fh-koeln.de/~bartz/babregen/): each module can be deleted and
written again from the records in `regen/`. The package is an example of the repository
[babregen-examples](https://gitlab.git.nrw/thomas.bartz-beielstein/babregen-examples).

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
make score    # judge the two Fibonacci candidates in candidates/
```

`make sync` needs babregen 0.0.1 on PyPI. Before that, install a local checkout of
babregen into an environment and run the targets with `make RUN= ...`, which uses the
`babregen` and `pytest` on the PATH.

## What is here

| path | content |
|:--|:--|
| `src/mathregen/` | the two modules and the package `__init__` |
| `tests/` | unit tests, and the durable evaluations `test_regen_eval_*.py` (marker `regen`) |
| `regen/` | the records: `architecture.toml`, `units/`, `decisions/` |
| `regen/schemas/` | JSON Schemas of the records, the output of `babregen schema KIND`, read by the editor |
| `regen/runs/` | the archive of model runs (`babregen local`); it does not exist yet and appears when a run is made |
| `candidates/` | hand-written candidate modules for `babregen score`: `fibonacci_doubling.py` is accepted, `fibonacci_binet.py` is rejected (floating-point error from n = 71 on), `primes_sieve.py` is a sieve for the second unit |
| `.taplo.toml`, `.vscode/` | editor support for the TOML records: schemas, a task that runs `babregen check`, snippets |

## Commands that need git

`babregen score` and `babregen local` judge against the last commit and need `regen/` at
the top of a git repository. This directory is a subdirectory of babregen-examples, so
run them in a copy with a repository of its own. `make score` does that.

```bash
cp -R mathregen /tmp/mathregen-copy && cd /tmp/mathregen-copy
git init && git add . && git commit -m copy
babregen score fibonacci candidates/fibonacci_doubling.py   # accepted, exit 0
babregen score fibonacci candidates/fibonacci_binet.py      # rejected, exit 1
```

`babregen check`, `context`, `deletion-test`, `measures`, `compact` and `mutate` work in
place.
