# Regeneration bundle: cmaregen.recombination

Write `src/cmaregen/recombination.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

Selection and recombination of one step: `ranked(solutions, fitnesses)` orders the points by their fitness, and `new_mean(solutions, fitnesses, parameters)` is the weighted mean of the best `mu` of them. The module is two public functions without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `recombination` may import: parameters
- `depends_on`, what this unit may import: cmaregen.parameters
- convention: Python >= 3.13, standard library only: [project].dependencies stays empty
- convention: one module per unit; the package __init__ re-exports the public names
- convention: numbers are Python floats; an evaluation states the tolerance of every comparison that is not exact
- convention: a vector is a sequence of numbers and a matrix a sequence of rows; a function returns new lists or tuples and changes no argument
- convention: the state and the parameters are frozen dataclasses; a function that advances them returns a new object
- convention: the objective is minimised: the smallest value is the best
- convention: every public function has type hints for its arguments and for its result
- convention: Google-style docstring with a live ```{python} Examples block for every public name
- open choice: the method of the eigendecomposition (Jacobi rotations, tridiagonal form and QL)
- open choice: loops, comprehensions or helper functions for the sums over coordinates
- open choice: private helpers and their names
- open choice: the names of local variables
- open choice: the wording of error messages

## Intent

### REC-1

- scope: ranked
- invariant: `ranked` returns a new list with the solutions in the order of increasing fitness: the smallest value is first. Solutions of equal fitness keep their order. No argument is changed.
- reason: The package minimises. A generator that knows evolutionary algorithms from texts on fitness sorts the largest value first, and the optimiser then walks away from the minimum. The order of ties decides which point enters the mean on a plateau.
- evaluations: test_the_smallest_fitness_comes_first, test_solutions_of_equal_fitness_keep_their_order, test_ranked_returns_a_new_list_and_changes_no_argument
- decisions: follows-purecma

### REC-2

- scope: new_mean
- invariant: Coordinate `i` of `new_mean` is the sum over the ranks `k` below `mu` of `weights[k]` times coordinate `i` of the solution of rank `k`. With the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`. The result is a list of `dimension` floats.
- reason: The weights belong to the ranks and not to the positions in the argument. A mean with the weights applied before the sorting passes every test in which the points come in their order.
- evaluations: test_the_mean_is_the_weighted_sum_of_the_best_solutions, test_the_mean_uses_the_weights_of_the_default_parameters
- decisions: follows-purecma, floats-with-tolerance

### REC-3

- scope: new_mean
- invariant: Only the `mu` best solutions count: a change of a worse one leaves the mean as it is. The order of the solutions in the argument does not matter, except between solutions of equal fitness. The mean of equal points is that point, and the mean lies between the best solutions. No argument is changed.
- reason: A mean over the whole population is the mean of the sample and carries no selection. It has the right length and type, and the optimiser then does not move.
- evaluations: test_only_the_mu_best_solutions_count, test_the_order_of_the_solutions_does_not_matter, test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions, test_the_mean_lies_between_the_best_solutions, test_new_mean_changes_no_argument
- decisions: follows-purecma

### REC-4

- scope: ranked, new_mean
- invariant: Solutions and fitness values of different number raise `ValueError` in both functions. `new_mean` also raises it when the number of solutions is not `popsize` or a solution does not have `dimension` coordinates.
- reason: `zip` over two sequences of different length drops the rest without a word, and a population of the wrong size gives a mean with weights that were made for another one.
- evaluations: test_numbers_that_do_not_fit_raise_value_error
- decisions: argument-errors

### REC-5

- scope: new_mean
- invariant: The coordinates of `new_mean` are floats also when every solution holds ints.
- reason: The state keeps the mean as floats, and a caller compares the type. A mean that is built with integer arithmetic for integer points would return ints for weights such as 1.
- evaluations: test_the_mean_of_integer_points_holds_floats
- decisions: floats-with-tolerance

## Provenance

### argument-errors: Counts are checked where they enter, lengths where they are combined

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: The units pass vectors and counts to each other. A check in every function would triple the code, and no check at all would let a wrong population size surface as an IndexError three units later.
- decision: (1) The dimension and the population size enter in strategy_parameters. It raises TypeError for a value that is not an int (a bool is not an int here) and ValueError for a value out of range. (2) A function that combines sequences raises ValueError when their lengths do not fit: the solutions and their fitness values, a solution and the dimension, a vector and a matrix. (3) A start without coordinates and a step size that is not positive raise ValueError in initial_state. (4) The numbers inside a vector are not checked. An int is as good as a float, and a value that is not a number fails in the arithmetic.
- rejected: check every number of every vector (the check would cost more than the arithmetic and would need a rule for NaN and infinity that the algorithm does not have)
- evidence: file:src/cmaregen/parameters.py
- evidence: file:src/cmaregen/recombination.py
- assumes: the callers are the units of this package and scripts of a person, and no service that receives untrusted input

### floats-with-tolerance: Evaluations compare floats with a stated tolerance or check a property

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: A regenerated module may add the same numbers in another order, and the last digits of a float then differ. An evaluation that asks for equal floats rejects a correct module, and one with a wide tolerance accepts a wrong constant.
- decision: (1) A value that is exact in binary arithmetic for every order of the operations is compared with ==: sums and products of small integers and of halves and quarters. (2) Every other value is compared with math.isclose and a relative tolerance: 1e-12 for a closed formula, 1e-9 for the state after several steps and for an eigendecomposition. The evaluation names the tolerance at the comparison. (3) Where many methods are correct, an evaluation checks a property and no value: the basis of eigh is orthonormal and rebuilds the matrix, the weights sum to 1, the covariance matrix stays positive definite, fmin reaches the minimum for several seeds. (4) No evaluation depends on the order in which a module draws random numbers.
- rejected: fractions.Fraction in place of float (the logarithm, the square root and the exponential have no exact value, and an optimiser that people use computes with floats)
- rejected: one tolerance of 1e-6 for every comparison (a learning rate with a constant 1.32 in place of 1.3 would pass in high dimensions)
- evidence: file:tests/test_regen_eval_parameters.py
- evidence: file:tests/test_regen_eval_linalg.py
- evidence: file:tests/test_regen_eval_strategy.py
- assumes: IEEE 754 double precision, the float of every Python that runs the examples

### follows-purecma: cmaregen follows the CMA-ES of the module purecma of pycma

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: The examples so far compute with integers, and every wrong result is wrong by a whole number. A third example shall be a numerical algorithm that people use, with constants that a generator cannot guess and with units that build on each other. The CMA-ES has a reference implementation in plain Python that is meant to be read: the module cma/more_algorithms/purecma.py of pycma.
- decision: (1) cmaregen implements the CMA-ES with positive recombination weights as purecma does: the default population size, the weights, the learning rates, the order of the updates in one step and the reasons to stop are those of the classes CMAESParameters and CMAES. (2) The code is written anew from the formulas, as six modules of functions on values. It is no copy of the file, and it leaves out what purecma has beyond the algorithm: negative weights, the delayed eigendecomposition, the logger and the plots. (3) The eigendecomposition is the cyclic Jacobi method in place of the tridiagonal method of purecma, because it is a tenth of the length. (4) Where an evaluation needs a number that only the formulas give, it compares with the value of purecma, as a literal with a relative tolerance. scripts/reference.py computes these values with pycma 4.6.0 and prints the largest difference to cmaregen: 8.4e-16 for the parameters of nine settings, 1.8e-15 for the state after four to six steps in 2, 3 and 5 dimensions. (5) pycma is no dependency. The README names pycma, its authors and its licence, the BSD 3-Clause License.
- rejected: depend on pycma and regenerate a wrapper (the units would hold no algorithm, and the examples use the standard library only)
- rejected: the formulas of the tutorial of Hansen (arXiv:1604.00772) in place of purecma (the tutorial gives another damping of the step size and negative weights; a runnable reference with the same defaults makes every number checkable)
- rejected: a class CMAES with the methods ask and tell, as in purecma (one class would be one unit; functions on frozen values give units that are small enough for one model session and that have dependencies)
- evidence: url:https://github.com/CMA-ES/pycma
- evidence: url:https://arxiv.org/abs/1604.00772
- evidence: file:scripts/reference.py
- assumes: the search spaces of the examples have at most about ten coordinates, so that two eigendecompositions for each step cost nothing that matters
- assumes: pycma 4.6.0: a later version may change a default, and the literals of the evaluations then state the version that they follow

## Public contract (signatures and docstrings, no bodies)

```python
"""Selection and recombination: the best points of a step form the new mean."""


def ranked(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]) -> list[Sequence[float]]:
    """Return the solutions in the order of their fitness, the smallest fitness first.

    The CMA-ES minimises, so the best solution is the first of the result. Solutions with
    equal fitness keep the order that they have in `solutions`. The arguments are not
    changed. The fitness values are compared with ``<`` and nothing else.

    Args:
        solutions: The points of one step.
        fitnesses: The value of the objective function for each point, in the same order.

    Returns:
        list: A new list with the same solutions, the best first.

    Raises:
        ValueError: If `solutions` and `fitnesses` differ in length.

    Examples:
        ```{python}
        from cmaregen.recombination import ranked

        print(ranked([[0, 0], [1, 1], [2, 2]], [5.0, 0.5, 3.0]))
        ```
    """
    ...


def new_mean(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> list[float]:
    """Return the weighted mean of the `mu` best solutions of one step.

    The solutions are ranked as `ranked` does. Coordinate ``i`` of the result is the sum
    over ``k`` from 0 to ``parameters.mu - 1`` of ``parameters.weights[k]`` times
    coordinate ``i`` of the solution of rank ``k``. The other solutions do not count.

    Args:
        solutions: The points of one step, ``parameters.popsize`` sequences of
            ``parameters.dimension`` numbers.
        fitnesses: The value of the objective function for each point, in the same order.
        parameters: The strategy parameters; `mu`, `weights`, `popsize` and `dimension`
            are read.

    Returns:
        list[float]: The new mean, ``parameters.dimension`` numbers.

    Raises:
        ValueError: If `solutions` and `fitnesses` differ in length, if their number is
            not ``parameters.popsize``, or if a solution does not have
            ``parameters.dimension`` coordinates.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters
        from cmaregen.recombination import new_mean

        parameters = strategy_parameters(2, popsize=4)
        points = [[4, 0], [0, 0], [9, 9], [2, 2]]
        print(new_mean(points, [3.0, 1.0, 9.0, 2.0], parameters))
        ```
    """
    ...
```

## Contracts of dependencies

### cmaregen.parameters

```python
@dataclass(frozen=True)
class StrategyParameters:
    """The fixed numbers of one CMA-ES for a search space of `dimension` coordinates.

    The object is a value: it cannot be changed, and two objects with equal fields are
    equal. `strategy_parameters` computes it; the class itself checks nothing.

    Args:
        dimension: Number of coordinates of a point, called N below.
        popsize: Number of points that are sampled in one step.
        mu: Number of the best points that form the new mean, ``popsize // 2``.
        weights: The `mu` recombination weights as a ``tuple``, the largest first. They
            are positive and sum to 1.
        mueff: The variance effective selection mass, ``1 / sum(w**2 for w in weights)``.
        cc: Learning rate of the evolution path of the covariance matrix.
        cs: Learning rate of the evolution path of the step size.
        c1: Learning rate of the rank-one update of the covariance matrix.
        cmu: Learning rate of the rank-mu update of the covariance matrix.
        damps: Damping of the step size.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters

        parameters = strategy_parameters(10)
        print(parameters.popsize, parameters.mu, round(parameters.mueff, 3))
        ```
    """
    dimension: int
    popsize: int
    mu: int
    weights: tuple[float, ...]
    mueff: float
    cc: float
    cs: float
    c1: float
    cmu: float
    damps: float


def strategy_parameters(dimension: int, popsize: int | None=None) -> StrategyParameters:
    """Return the default strategy parameters for a search space of `dimension` coordinates.

    With N for `dimension` and ``log`` for the natural logarithm, the fields are:

    - ``popsize``: the argument, or ``4 + int(3 * log(N))`` if it is ``None``;
    - ``mu = popsize // 2``;
    - ``weights``: weight ``k`` (from 0 to ``mu - 1``) is
      ``log(popsize / 2 + 0.5) - log(k + 1)``, divided by the sum of these `mu` numbers;
    - ``mueff = 1 / sum(w**2 for w in weights)``;
    - ``cc = (4 + mueff / N) / (N + 4 + 2 * mueff / N)``;
    - ``cs = (mueff + 2) / (N + mueff + 5)``;
    - ``c1 = 2 / ((N + 1.3)**2 + mueff)``;
    - ``cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((N + 2)**2 + mueff))``;
    - ``damps = 2 * mueff / popsize + 0.3 + cs``.

    Args:
        dimension: Number of coordinates of a point, an ``int`` of at least 1.
        popsize: Number of points sampled in one step, an ``int`` of at least 2, or
            ``None`` for the default.

    Returns:
        StrategyParameters: The parameters, with `weights` as a ``tuple`` of `mu` floats.

    Raises:
        TypeError: If `dimension` is not an ``int``, or if `popsize` is neither ``None``
            nor an ``int``. A ``bool`` is not an ``int`` here.
        ValueError: If `dimension` is smaller than 1 or `popsize` is smaller than 2.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters

        parameters = strategy_parameters(2)
        print(parameters.popsize, [round(w, 4) for w in parameters.weights])
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_recombination.py`

```python
"""Durable evaluations of the unit cmaregen.recombination (regen/units/recombination.toml).

They use the two public functions only. Where a test needs weights that are easy to
compute with, it builds the parameters by hand; `made` does that.
"""

from itertools import permutations
from math import isclose

import pytest

from cmaregen.parameters import StrategyParameters, strategy_parameters
from cmaregen.recombination import new_mean, ranked

pytestmark = pytest.mark.regen


def made(dimension, popsize, weights):
    """Parameters with the given weights; the learning rates are not read here."""
    return StrategyParameters(
        dimension=dimension,
        popsize=popsize,
        mu=len(weights),
        weights=tuple(weights),
        mueff=1 / sum(weight**2 for weight in weights),
        cc=0.5,
        cs=0.5,
        c1=0.1,
        cmu=0.1,
        damps=1.0,
    )


POINTS = [[4.0, 0.0], [0.0, 8.0], [9.0, 9.0], [2.0, 2.0]]
VALUES = [3.0, 1.0, 9.0, 2.0]


def test_the_smallest_fitness_comes_first():
    assert ranked(POINTS, VALUES) == [[0.0, 8.0], [2.0, 2.0], [4.0, 0.0], [9.0, 9.0]]
    assert ranked([[1], [2], [3]], [-1.0, -3.0, -2.0]) == [[2], [3], [1]]
    assert ranked([], []) == []


def test_solutions_of_equal_fitness_keep_their_order():
    points = [["a"], ["b"], ["c"], ["d"], ["e"]]
    assert ranked(points, [2.0, 1.0, 2.0, 1.0, 2.0]) == [
        ["b"],
        ["d"],
        ["a"],
        ["c"],
        ["e"],
    ]
    assert ranked(points, [0.0] * 5) == points


def test_ranked_returns_a_new_list_and_changes_no_argument():
    points = [[4.0, 0.0], [0.0, 8.0], [2.0, 2.0]]
    values = [3.0, 1.0, 2.0]
    result = ranked(points, values)
    assert type(result) is list and result is not points
    assert points == [[4.0, 0.0], [0.0, 8.0], [2.0, 2.0]]
    assert values == [3.0, 1.0, 2.0]
    assert ranked(tuple(map(tuple, points)), tuple(values))[0] == (0.0, 8.0)


def test_the_mean_is_the_weighted_sum_of_the_best_solutions():
    assert new_mean(POINTS, VALUES, made(2, 4, [0.75, 0.25])) == [0.5, 6.5]
    assert new_mean(POINTS, VALUES, made(2, 4, [0.5, 0.25, 0.25])) == [1.5, 4.5]
    assert new_mean(POINTS, VALUES, made(2, 4, [1.0])) == [0.0, 8.0]


def test_the_mean_uses_the_weights_of_the_default_parameters():
    parameters = strategy_parameters(3)
    points = [
        [float(k * k - 3 * i) for i in range(3)] for k in range(parameters.popsize)
    ]
    values = [float((5 * k) % 7) for k in range(parameters.popsize)]
    order = sorted(range(len(values)), key=lambda k: (values[k], k))
    expected = [
        sum(parameters.weights[r] * points[order[r]][i] for r in range(parameters.mu))
        for i in range(3)
    ]
    result = new_mean(points, values, parameters)
    assert type(result) is list and len(result) == 3
    assert all(
        isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(result, expected)
    )


def test_only_the_mu_best_solutions_count():
    parameters = made(2, 4, [0.75, 0.25])
    moved = [[4.0, 0.0], [0.0, 8.0], [-50.0, 70.0], [2.0, 2.0]]
    assert new_mean(moved, VALUES, parameters) == new_mean(POINTS, VALUES, parameters)
    far = [[1e9, -1e9], [0.0, 8.0], [9.0, 9.0], [2.0, 2.0]]
    assert new_mean(far, VALUES, parameters) == [0.5, 6.5]


def test_the_order_of_the_solutions_does_not_matter():
    parameters = made(2, 4, [0.5, 0.25, 0.25])
    for order in permutations(range(4)):
        points = [POINTS[k] for k in order]
        values = [VALUES[k] for k in order]
        assert new_mean(points, values, parameters) == [1.5, 4.5]


def test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions():
    parameters = made(1, 4, [0.75, 0.25])
    assert new_mean([[8.0], [4.0], [0.0], [2.0]], [1.0, 5.0, 5.0, 9.0], parameters) == [
        7.0
    ]
    assert new_mean([[8.0], [0.0], [4.0], [2.0]], [1.0, 5.0, 5.0, 9.0], parameters) == [
        6.0
    ]


def test_the_mean_lies_between_the_best_solutions():
    parameters = strategy_parameters(2, 6)
    same = [[1.25, -3.5]] * 6
    result = new_mean(same, [float(k) for k in range(6)], parameters)
    assert isclose(result[0], 1.25, rel_tol=1e-12) and isclose(
        result[1], -3.5, rel_tol=1e-12
    )
    points = [[float(k), float(10 - 3 * k)] for k in range(6)]
    result = new_mean(points, [float(k) for k in range(6)], parameters)
    best = points[: parameters.mu]
    for i in range(2):
        column = [point[i] for point in best]
        assert min(column) < result[i] < max(column)
    assert result[0] < 1.0


def test_new_mean_changes_no_argument():
    points = [list(point) for point in POINTS]
    values = list(VALUES)
    new_mean(points, values, made(2, 4, [0.75, 0.25]))
    assert points == POINTS and values == VALUES


def test_numbers_that_do_not_fit_raise_value_error():
    parameters = made(2, 4, [0.75, 0.25])
    with pytest.raises(ValueError):
        ranked(POINTS, VALUES[:3])
    with pytest.raises(ValueError):
        new_mean(POINTS, VALUES[:3], parameters)
    with pytest.raises(ValueError):
        new_mean(POINTS[:3], VALUES[:3], parameters)
    with pytest.raises(ValueError):
        new_mean(POINTS + [[1.0, 1.0]], VALUES + [4.0], parameters)
    with pytest.raises(ValueError):
        new_mean([[4.0, 0.0], [0.0, 8.0], [9.0, 9.0], [2.0]], VALUES, parameters)
    with pytest.raises(ValueError):
        new_mean([[9.0, 9.0, 9.0]] + POINTS[1:], [9.0] + VALUES[1:], parameters)


def test_the_mean_of_integer_points_holds_floats():
    result = new_mean(
        [[4, 0], [0, 8], [9, 9], [2, 2]], [3, 1, 9, 2], made(2, 4, [0.75, 0.25])
    )
    assert result == [0.5, 6.5]
    assert all(type(value) is float for value in result)
```

## Consumers (must keep working)

- `src/cmaregen/__init__.py` (code): re-exports both functions
- `src/cmaregen/update.py` (code): takes the new mean and the best points from here
- `README.md` (doc): names the unit in the table
