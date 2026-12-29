"""Compare cmaregen with pycma's purecma and write the reference values of the evaluations.

pycma is no dependency of this project. Run the script in an environment that has it:

    uv run --with cma python scripts/reference.py reference.json

It prints the largest difference between the two implementations for the strategy
parameters and for the state after some steps from the same points, and it writes the
values of purecma to the file. The literals REFERENCE in tests/test_regen_eval_parameters.py
and tests/test_regen_eval_update.py are copies of them (regen/decisions/follows-purecma.toml).
"""

import json
import math
import sys

import cma
from cma import purecma

from cmaregen import initial_state, rosenbrock, strategy_parameters, tell

out = {"cma": cma.__version__, "parameters": {}, "trajectory": {}}
worst = 0.0


def rel(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


for n, pop in (
    (1, None),
    (2, None),
    (5, None),
    (10, None),
    (40, None),
    (3, 12),
    (4, 7),
    (6, 2),
    (1, 100),
):
    ref = purecma.CMAESParameters(n, pop)
    mine = strategy_parameters(n, pop)
    assert (ref.lam, ref.mu) == (mine.popsize, mine.mu), (n, pop)
    pairs = [
        (ref.mueff, mine.mueff),
        (ref.cc, mine.cc),
        (ref.cs, mine.cs),
        (ref.c1, mine.c1),
        (ref.cmu, mine.cmu),
        (ref.damps, mine.damps),
    ]
    pairs += list(zip(ref.weights[: ref.mu], mine.weights))
    assert all(w == 0 for w in ref.weights[ref.mu :])
    worst = max(worst, max(rel(a, b) for a, b in pairs))
    out["parameters"][f"{n},{pop}"] = {
        "popsize": ref.lam,
        "mu": ref.mu,
        "weights": ref.weights[: ref.mu],
        "mueff": ref.mueff,
        "cc": ref.cc,
        "cs": ref.cs,
        "c1": ref.c1,
        "cmu": ref.cmu,
        "damps": ref.damps,
    }
print("parameters: worst relative difference", worst)


def points(mean, sigma, popsize, t):
    return [
        [
            mean[i] + sigma * math.sin(1 + 3 * k + 7 * i + 11 * t)
            for i in range(len(mean))
        ]
        for k in range(popsize)
    ]


worst = 0.0
for n, start, steps in (
    (2, [0.5, -0.5], 6),
    (3, [0.0, 0.0, 0.0], 6),
    (5, [1.0, 0.0, -1.0, 0.5, 2.0], 4),
):
    es = purecma.CMAES(start, 0.3)
    es.params.lazy_gap_evals = 0
    par = strategy_parameters(n)
    state = initial_state(start, 0.3)
    for t in range(steps):
        es.C.update_eigensystem(es.counteval, 0)
        xs = points(es.xmean, es.sigma, es.params.lam, t)
        fs = [rosenbrock(x) for x in xs]
        mine_xs = points(state.mean, state.sigma, par.popsize, t)
        state = tell(state, mine_xs, [rosenbrock(x) for x in mine_xs], par)
        es.tell(xs, fs)
        pairs = (
            list(zip(es.xmean, state.mean))
            + [(es.sigma, state.sigma)]
            + list(zip(es.ps, state.path_sigma))
            + list(zip(es.pc, state.path_c))
        )
        pairs += [
            (es.C[i][j], state.covariance[i][j]) for i in range(n) for j in range(n)
        ]
        d = max(abs(a - b) / max(1.0, abs(a)) for a, b in pairs)
        worst = max(worst, d)
    out["trajectory"][str(n)] = {
        "start": start,
        "steps": steps,
        "mean": list(es.xmean),
        "sigma": es.sigma,
        "path_sigma": list(es.ps),
        "path_c": list(es.pc),
        "covariance": [list(r) for r in es.C],
        "evaluations": es.counteval,
    }
print("trajectories: worst difference", worst)
with open(sys.argv[1], "w") as handle:
    json.dump(out, handle, indent=1)
print("cma", cma.__version__)
