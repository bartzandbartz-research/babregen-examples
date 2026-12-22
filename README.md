# babregen-examples

Complete, runnable example projects for [babregen](https://gitlab.git.nrw/thomas.bartz-beielstein/babregen),
one folder per example. Each folder is an ordinary Python project with its code, its
tests and its `regen/` records, so that you can read it, run the commands of babregen on
it, and copy it as a starting point. Documentation of babregen:
<https://advm1.gm.fh-koeln.de/~bartz/babregen/>.

This repository is not a package and is not published on PyPI. Only babregen is.

## Examples

| folder | what it teaches |
|:--|:--|
| [`mathregen/`](mathregen/) | The smallest complete project: two modules (the n-th Fibonacci number, the n-th prime) with unit records, decision records and an architecture record; durable evaluations; `check`, `deletion-test`, `context`, `measures`, `mutate`, `compact`; judging hand-written candidates with `score`; editor support for the TOML records. |
| [`spanregen/`](spanregen/) | The step after `mathregen`: four modules that depend on each other (a value type, a normal form, set algebra, a text notation). The record of a unit names the units it builds on, the tests of the other units are its consumers, and the evaluations compare every case of a small universe with Python sets. |
| [`cmaregen/`](cmaregen/) | A numerical algorithm: a small CMA-ES after the module `purecma` of [pycma](https://github.com/CMA-ES/pycma), in six modules from the test functions to the loop `fmin`. The numbers are floats, the evaluations state their tolerances, and reference values come from pycma. The constants of the strategy parameters cannot be derived, so a generator has to take them from the contract |

## Get an example and run it

```bash
git clone https://github.com/bartzandbartz-research/babregen-examples.git
cd babregen-examples/mathregen
```

Instead of cloning you can download the ZIP of a tag from the GitLab page of the
repository (Code, Download source code). The tag tells which babregen release the examples
were checked against.

Install babregen and run the commands in the example folder:

```bash
pip install babregen            # or: uv tool install babregen
babregen check --strict
babregen why --bundle fibonacci
babregen check --measures
```

Or let uv do it: `uv sync` in the example folder installs babregen as a development
dependency, and `uv run babregen check --strict` runs it. `make help` in the example
folder lists its targets.

`score` and `local` judge against the last commit; they work in the example folder as a
subfolder of this repository, once the files of the example are committed.

## Tags

A commit is tagged `babregen-vX.Y.Z` once every example passes `make check` against
babregen X.Y.Z: `babregen-v0.0.1`, `babregen-v0.1.0`. To check out the examples for a
release, use that tag.

## Check all examples

```bash
make check                                  # babregen from PyPI
make check BABREGEN=babregen==0.1.0         # a pinned release
make check BABREGEN=git+https://gitlab.git.nrw/thomas.bartz-beielstein/babregen
make check BABREGEN=/path/to/babregen       # a local checkout
```

For every folder with a `pyproject.toml`, `make check` runs `babregen check --strict`,
compares `regen/schemas/*.schema.json` with the output of `babregen help schema KIND`, and
runs `pytest`. It needs [uv](https://docs.astral.sh/uv/) and git.

## Add an example

An example is a complete project in a folder of its own:

- `pyproject.toml`, `src/`, `tests/`, and a `README.md` that says what the example teaches
  and how to run it;
- `regen/` with `architecture.toml`, `units/` and `decisions/` in the format of babregen,
  and `regen/schemas/` with the output of `babregen help schema architecture|unit|decision`;
- `.taplo.toml` and `.vscode/` for the editor, as in `mathregen/`;
- a `uv.lock` resolved from PyPI (`uv lock`) and no path override of babregen in
  `pyproject.toml`;
- `make check` passes with the folder in place.

Add a row to the table above, and keep the text plain and compact.

## Licence

AGPL-3.0-or-later, as babregen; the text is in `LICENSES/`. Every file carries its
licence through `REUSE.toml`; `uvx reuse lint` passes.
