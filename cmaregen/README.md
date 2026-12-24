# cmaregen

A small CMA-ES (covariance matrix adaptation evolution strategy), kept regenerable with
[`babregen`](https://github.com/bartzandbartz-research/babregen). It is the third example
after [`mathregen`](../mathregen/) and [`spanregen`](../spanregen/): six modules, floating-point
arithmetic, and constants that no generator can derive.

```python
from cmaregen import fmin, rosenbrock, strategy_parameters

result = fmin(rosenbrock, [0.0, 0.0, 0.0, 0.0], 0.5, seed=1)
result.x, result.f, result.stop  # close to (1, 1, 1, 1), about 2e-14, "tolfun"
strategy_parameters(10).popsize  # 10, the default population size for 10 dimensions
```

## Origin

The algorithm follows the module `cma/more_algorithms/purecma.py` of
[pycma](https://github.com/CMA-ES/pycma), the minimal CMA-ES in plain Python by Nikolaus
Hansen, with contributions by Petr Baudis and Youhei Akimoto (copyright 2014 Inria, BSD
3-Clause License, see [`../LICENSES/BSD-3-Clause.txt`](../LICENSES/BSD-3-Clause.txt)). The
default population size, the recombination weights, the learning rates, the order of the
updates and the reasons to stop are those of purecma. The equations are in N. Hansen, *The
CMA Evolution Strategy: A Tutorial*, [arXiv:1604.00772](https://arxiv.org/abs/1604.00772).

The code is written anew, as functions on frozen values, and it is no copy of the file. It
leaves out negative weights, the delayed eigendecomposition, the logger and the plots, and
it finds the eigenvalues with the Jacobi method. pycma is no dependency. The script
`scripts/reference.py` compares the two implementations: with pycma 4.6.0 the strategy
parameters differ by 8.4e-16 at most and the state after four to six steps by 1.8e-15. The
decision record `regen/decisions/follows-purecma.toml` states this.

## The units

| module | public names | builds on |
|:--|:--|:--|
| `cmaregen.objectives` | `sphere`, `elli`, `tablet`, `rosenbrock`: the test functions | |
| `cmaregen.parameters` | `strategy_parameters(dimension, popsize=None)` and its result `StrategyParameters` | |
| `cmaregen.linalg` | `plus`, `minus`, `eye`, `dot`, `eigh`: vectors, matrices and the eigendecomposition | |
| `cmaregen.recombination` | `ranked`, `new_mean`: the best points of a step form the new mean | `parameters` |
| `cmaregen.update` | `State`, `initial_state`, `tell`: the state and its update after a step | `linalg`, `parameters`, `recombination` |
| `cmaregen.strategy` | `ask`, `fmin` and its result `Result`: sampling and the loop | `linalg`, `parameters`, `update` |

The record of a unit names the units it builds on under `depends_on`. The bundle of a
regeneration then holds the signatures and docstrings of these units, and a candidate is
judged with the dependents of its unit as well. The objective is minimised. Numbers are
floats, and every evaluation states the tolerance of a comparison that is not exact
(`regen/decisions/floats-with-tolerance.toml`).

## Develop

```bash
make sync     # environment
make test     # unit tests and durable evaluations
make guard    # babregen check --strict and ruff
make demo     # minimise the Rosenbrock function
make score    # judge the candidates in candidates/
uv run --with cma python scripts/reference.py reference.json   # compare with pycma
```

| path | content |
|:--|:--|
| `src/cmaregen/` | the six modules |
| `tests/test_regen_eval_*.py` | the durable evaluations, one file for each unit; they use public names only |
| `tests/test_*.py` | the unit tests of the project |
| `regen/` | the records: `architecture.toml`, `units/`, `decisions/` |
| `regen/schemas/` | JSON Schemas of the records, the output of `babregen help schema KIND`, read by the editor |
| `candidates/` | hand-written candidate modules for `babregen score`: `recombination_pairs.py` is accepted, `recombination_maximise.py` (the largest fitness first) and `update_centred.py` (the rank-mu term measured from the new mean) are rejected |
| `templates/study/` | the files of a study on the units `recombination` and `update`: `plan.toml` and `protocol.toml`, the helper scripts for the gate, the coding and the suggestions after the report, `agents.toml`, and four changes as patches below `changes/`. They are templates: nothing in this folder is read by a command until a study copies them |
| `scripts/` | `demo.py`, and `reference.py` for the comparison with pycma |
