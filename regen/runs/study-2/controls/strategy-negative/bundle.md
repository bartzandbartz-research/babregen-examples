# Regeneration bundle: cmaregen.strategy

Write `src/cmaregen/strategy.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The CMA-ES as a loop: `ask(state, parameters, rng)` samples the points of a step, and `fmin(objective, start, sigma, ...)` runs the steps until a reason to stop holds and returns a frozen dataclass `Result`. Two parts of the docstring of `fmin` have no evaluation: the default of `maxfevals` and the reason `condition`.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `strategy` may import: linalg, parameters, update
- `depends_on`, what this unit may import: cmaregen.linalg; cmaregen.parameters; cmaregen.update
- convention: Python >= 3.13, standard library only: [project].dependencies stays empty
- convention: one module per unit; the package __init__ re-exports the public names
- convention: numbers are Python floats; an evaluation states the tolerance of every comparison that is not exact
- convention: a vector is a sequence of numbers and a matrix a sequence of rows; a function returns new lists or tuples and changes no argument
- convention: the state and the parameters are frozen dataclasses; a function that advances them returns a new object
- convention: the objective is minimised: the smallest value is the best
- convention: Google-style docstring with a live ```{python} Examples block for every public name
- open choice: the method of the eigendecomposition (Jacobi rotations, tridiagonal form and QL)
- open choice: loops, comprehensions or helper functions for the sums over coordinates
- open choice: private helpers and their names
- open choice: the names of local variables
- open choice: the wording of error messages

## Intent

### STR-1

- scope: ask
- invariant: `ask` returns `popsize` points as lists of N floats. Each standard normal number is one call `rng.normalvariate(0, 1)`, N calls for a point. A point is the mean plus sigma times the basis times the draws scaled by the roots of the eigenvalues: draws of 0 give the mean, and with the identity as covariance matrix draws of 1 give the mean plus sigma.
- reason: The source of the random numbers is an argument so that a run can be repeated and a test can pass its own. A module that calls the functions of `random` ignores the seed, and a module that scales with the eigenvalue in place of its root samples from the square of the covariance matrix.
- evaluations: test_ask_returns_one_point_for_each_member_of_the_population, test_ask_draws_one_standard_normal_number_for_each_coordinate, test_a_point_is_the_mean_plus_sigma_times_the_scaled_draws
- decisions: follows-purecma

### STR-2

- scope: ask
- invariant: Many points of one call have the mean of the state and the covariance `sigma**2 * C` within 15 % for a matrix with correlated coordinates.
- reason: For a diagonal matrix the basis is the identity up to signs, and a product with the transposed basis passes. Only a matrix with correlation shows that the points follow the axes of the distribution.
- evaluations: test_the_points_have_the_covariance_of_the_state
- decisions: floats-with-tolerance

### STR-3

- scope: fmin
- invariant: `fmin` finds the minimum of the sphere and of the ellipsoid in 5 dimensions and of the Rosenbrock function in 2 dimensions for the seeds 1, 2 and 3: the value is below 1e-10 and every coordinate is within 1e-4 of the minimum.
- reason: This is the promise of the package. A fault that every test of a single unit misses, such as points that are told in another order than their values, ends here as a run that does not converge.
- evaluations: test_fmin_finds_the_minimum_of_the_test_functions
- decisions: follows-purecma, floats-with-tolerance

### STR-4

- scope: fmin, Result
- invariant: The objective is called once for each point with a list of floats. `evaluations` is the number of these calls and `iterations` times `popsize`. `x` and `f` are the best point of all calls and its value; if several points have that same best value, `x` is the first one evaluated and a later equal value does not replace it. Equal arguments give an equal result, and another seed gives another one.
- reason: The mean of the last state is no point that was evaluated, and the best point of the last step is not the best of the run. A report of either would state a value that the objective never returned for that point.
- evaluations: test_the_result_reports_the_best_point_of_all_evaluations, test_equal_arguments_give_an_equal_result, test_fmin_defaults_to_seed_one
- decisions: follows-purecma

### STR-5

- scope: fmin
- invariant: The loop ends after a full step: with the reason `ftarget` when the best value of the step is at most the target, with `maxfevals` when the budget is used, with `tolfun` when the values of a step differ by less than 1e-12, and with `tolx` when the step size times the root of the largest eigenvalue is below 1e-11.
- reason: Without a reason to stop the loop runs until the arithmetic fails. The budget is checked after a step, so a run uses up to `popsize - 1` evaluations more than the budget, and a caller who counts has to know that.
- evaluations: test_a_target_value_ends_the_loop_early, test_the_budget_of_evaluations_ends_the_loop_after_a_full_step, test_equal_values_or_a_tiny_step_size_end_the_loop, test_a_step_value_equal_to_the_target_ends_with_ftarget, test_condition_uses_a_strict_largest_eigenvalue_threshold
- decisions: follows-purecma

### STR-6

- scope: fmin
- invariant: An empty start, a step size that is not positive and a population size below 2 raise `ValueError`, and a population size that is not an `int` raises `TypeError`.
- reason: `fmin` is the entry for a person. The errors of the units below reach the caller as they are, and no layer turns them into another type.
- evaluations: test_arguments_out_of_range_raise_the_errors_of_the_units_below
- decisions: argument-errors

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
"""The CMA-ES as a loop: sample points, evaluate them, update the state, until a stop."""


@dataclass(frozen=True)
class Result:
    """The outcome of `fmin`.

    Args:
        x: The best point that was evaluated, a ``tuple`` of floats.
        f: Its value of the objective function.
        evaluations: Number of calls of the objective function.
        iterations: Number of steps.
        stop: Why the loop ended: ``"ftarget"``, ``"maxfevals"``, ``"tolfun"``,
            ``"tolx"`` or ``"condition"``.

    Examples:
        ```{python}
        from cmaregen.objectives import sphere
        from cmaregen.strategy import fmin

        result = fmin(sphere, [1.0, 1.0], 0.5, seed=1, ftarget=1e-6)
        print(result.stop, result.f <= 1e-6)
        ```
    """
    x: tuple[float, ...]
    f: float
    evaluations: int
    iterations: int
    stop: str


def ask(state: State, parameters: StrategyParameters, rng: random.Random) -> list[list[float]]:
    """Sample the points of one step from the distribution of `state`.

    A point is ``mean + sigma * B * (sqrt(d) * z)``: ``d`` are the eigenvalues and ``B``
    is the basis of the covariance matrix as `cmaregen.linalg.eigh` returns them, the
    product of ``sqrt(d)`` and ``z`` is taken coordinate by coordinate, and ``z`` holds N
    standard normal numbers. Every such number is one call ``rng.normalvariate(0, 1)``,
    and `rng` is used for nothing else: N calls for each point, the points one after the
    other.

    Args:
        state: The current state.
        parameters: The strategy parameters; `popsize` is read.
        rng: The source of the random numbers, for example ``random.Random(1)``.

    Returns:
        list[list[float]]: ``parameters.popsize`` points of N floats.

    Examples:
        ```{python}
        import random

        from cmaregen.parameters import strategy_parameters
        from cmaregen.strategy import ask
        from cmaregen.update import initial_state

        points = ask(initial_state([0, 0], 1), strategy_parameters(2), random.Random(1))
        print(len(points), len(points[0]))
        ```
    """
    ...


def fmin(objective: Callable[[list[float]], float], start: Sequence[float], sigma: float, *, seed: int=1, popsize: int | None=None, ftarget: float | None=None, maxfevals: int | None=None) -> Result:
    """Minimise `objective` with the CMA-ES, from `start` with the step size `sigma`.

    Each step samples ``popsize`` points with `ask` from ``random.Random(seed)``, calls
    `objective` once for each point in their order, and updates the state with
    `cmaregen.update.tell`. After a step the loop ends with the first reason of this list
    that holds:

    - ``"ftarget"``: `ftarget` is given and the best value of the step is at most it;
    - ``"maxfevals"``: at least `maxfevals` points were evaluated;
    - ``"condition"``: the largest eigenvalue of the covariance matrix is more than 1e14
      times the smallest;
    - ``"tolfun"``: the worst and the best value of the step differ by less than 1e-12;
    - ``"tolx"``: ``sigma * sqrt(largest eigenvalue)`` is smaller than 1e-11.

    Args:
        objective: The function to minimise; it gets a point as a list of floats.
        start: The first mean, a sequence of at least one number.
        sigma: The first step size, a positive number.
        seed: The seed of the random numbers. Equal arguments give an equal result.
        popsize: Number of points for each step, or ``None`` for the default of
            `cmaregen.parameters.strategy_parameters`.
        ftarget: A value of the objective that is good enough, or ``None``.
        maxfevals: The budget of evaluations, or ``None`` for
            ``int(100 * popsize + 150 * (N + 3)**2 * popsize**0.5)``.

    Returns:
        Result: The best point of all steps, its value, the counts and the reason.

    Raises:
        TypeError: As `cmaregen.parameters.strategy_parameters` for `popsize`.
        ValueError: If `start` is empty, `sigma` is not positive or `popsize` is smaller
            than 2.

    Examples:
        ```{python}
        from cmaregen.objectives import rosenbrock
        from cmaregen.strategy import fmin

        result = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1)
        print([round(value, 4) for value in result.x], result.stop)
        ```
    """
    ...
```

## Contracts of dependencies

### cmaregen.linalg

```python
def plus(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Return the vector ``a + b``.

    Args:
        a: A vector.
        b: A vector of the same length.

    Returns:
        list[float]: The sums of the coordinates.

    Raises:
        ValueError: If the lengths differ.

    Examples:
        ```{python}
        from cmaregen.linalg import plus

        print(plus([1, 2], [10, 20]))
        ```
    """
    ...


def minus(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Return the vector ``a - b``.

    Args:
        a: A vector.
        b: A vector of the same length.

    Returns:
        list[float]: The differences of the coordinates.

    Raises:
        ValueError: If the lengths differ.

    Examples:
        ```{python}
        from cmaregen.linalg import minus

        print(minus([10, 20], [1, 2]))
        ```
    """
    ...


def eye(dimension: int) -> list[list[float]]:
    """Return the identity matrix with `dimension` rows.

    Every row is a list of its own, so a change of one row leaves the others as they are.

    Args:
        dimension: Number of rows and of columns, at least 1.

    Returns:
        list[list[float]]: The matrix with 1.0 on the diagonal and 0.0 elsewhere.

    Raises:
        ValueError: If `dimension` is smaller than 1.

    Examples:
        ```{python}
        from cmaregen.linalg import eye

        print(eye(2))
        ```
    """
    ...


def dot(matrix: Matrix, vector: Sequence[float], transpose: bool=False) -> list[float]:
    """Return the product of `matrix` with `vector`.

    ``matrix[i]`` is row ``i``. With ``transpose=True`` the transposed matrix is used, so
    that the result is the sum of ``vector[i]`` times row ``i``.

    Args:
        matrix: A matrix as a sequence of rows of equal length.
        vector: A vector with one coordinate for each column of the matrix, or for each
            row if `transpose` is true.
        transpose: Whether the transposed matrix is multiplied.

    Returns:
        list[float]: The product, a vector.

    Raises:
        ValueError: If the length of `vector` does not fit the matrix.

    Examples:
        ```{python}
        from cmaregen.linalg import dot

        matrix = [[1, 2, 3], [4, 5, 6]]
        print(dot(matrix, [1, 0, 1]), dot(matrix, [1, 1], transpose=True))
        ```
    """
    ...


def eigh(matrix: Matrix) -> tuple[list[float], list[list[float]]]:
    """Return the eigenvalues and an orthonormal basis of eigenvectors of a symmetric matrix.

    The eigenvalues come in increasing order. Column ``k`` of the basis is the eigenvector
    of eigenvalue ``k``: with ``basis[i][k]`` as its coordinate ``i``, the matrix equals
    ``basis * diag(eigenvalues) * basis^T``, and ``basis^T * basis`` is the identity. Of
    ``matrix[i][j]`` and ``matrix[j][i]`` the mean is used. The argument is not changed.

    Args:
        matrix: A square matrix as a sequence of rows.

    Returns:
        tuple: The list of the eigenvalues and the basis as a list of rows.

    Raises:
        ValueError: If the matrix is empty or not square.

    Examples:
        ```{python}
        from cmaregen.linalg import eigh

        eigenvalues, basis = eigh([[2, 1], [1, 2]])
        print([round(value, 6) for value in eigenvalues])
        ```
    """
    ...
```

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

### cmaregen.update

```python
@dataclass(frozen=True)
class State:
    """What a CMA-ES knows between two steps: a normal distribution and two paths.

    The object is a value: it cannot be changed, and `tell` returns a new one.

    Args:
        mean: The mean of the distribution, a ``tuple`` of N floats.
        sigma: The step size, a positive ``float``.
        covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
            floats. It is symmetric.
        path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
        path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
        evaluations: Number of points that were evaluated so far.

    Examples:
        ```{python}
        from cmaregen.update import initial_state

        state = initial_state([1.0, 2.0], 0.5)
        print(state.mean, state.sigma, state.covariance, state.evaluations)
        ```
    """
    mean: tuple[float, ...]
    sigma: float
    covariance: tuple[tuple[float, ...], ...]
    path_sigma: tuple[float, ...]
    path_c: tuple[float, ...]
    evaluations: int


def initial_state(start: Sequence[float], sigma: float) -> State:
    """Return the state before the first step.

    The mean is `start`, the covariance matrix is the identity, both paths are zero and
    no point was evaluated.

    Args:
        start: The first mean, a sequence of at least one number.
        sigma: The first step size, a positive number.

    Returns:
        State: The initial state, with floats in every field but `evaluations`.

    Raises:
        ValueError: If `start` is empty or `sigma` is not positive.

    Examples:
        ```{python}
        from cmaregen.update import initial_state

        print(initial_state([3, 4], 2).path_sigma)
        ```
    """
    ...


def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
    """Return the state after one step: the points were sampled from `state` and evaluated.

    With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
    old step size and ``C`` for the old covariance matrix, the new state is:

    1. ``evaluations``: the old number plus ``p.popsize``.
    2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
    3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
       * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
       ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
    4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
       p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
       path and the new number of evaluations.
    5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
       * y``.
    6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
       sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
       p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
       sum runs over the ``p.mu`` best solutions.
    7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.

    Args:
        state: The state from which the solutions were sampled.
        solutions: The points of the step, ``p.popsize`` sequences of N numbers.
        fitnesses: The value of the objective function for each point, in the same order.
        parameters: The strategy parameters for N coordinates.

    Returns:
        State: The new state. `state` is not changed.

    Raises:
        ValueError: If the number of solutions, the number of fitness values or the length
            of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
            the length of ``state.mean``.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters
        from cmaregen.update import initial_state, tell

        parameters = strategy_parameters(2, popsize=4)
        points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
        state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
        print([round(value, 4) for value in state.mean], state.evaluations)
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_strategy.py`

```python
"""Durable evaluations of the unit cmaregen.strategy (regen/units/strategy.toml).

They use the three public names only. The tests of `ask` pass a generator of their own
that returns fixed numbers, or they look at many points; the tests of `fmin` state what
every correct CMA-ES reaches, and no value depends on the order of the random numbers.
"""

import random
from math import isclose

import pytest

from cmaregen.objectives import elli, rosenbrock, sphere
from cmaregen.parameters import strategy_parameters
from cmaregen.strategy import Result, ask, fmin
from cmaregen.update import State, initial_state

pytestmark = pytest.mark.regen

REASONS = {"ftarget", "maxfevals", "condition", "tolfun", "tolx"}


class Fixed:
    """A generator that returns the same number for every standard normal draw."""

    def __init__(self, value):
        self.value = value
        self.calls = []

    def normalvariate(self, mu, sigma):
        self.calls.append((mu, sigma))
        return self.value


def state_with(covariance, mean=(1.0, -2.0), sigma=0.5):
    n = len(mean)
    return State(tuple(mean), sigma, covariance, (0.0,) * n, (0.0,) * n, 0)


def test_ask_returns_one_point_for_each_member_of_the_population():
    for dimension, popsize in ((1, None), (2, None), (5, None), (3, 12)):
        parameters = strategy_parameters(dimension, popsize)
        state = initial_state([0.5] * dimension, 0.3)
        result = ask(state, parameters, random.Random(3))
        assert type(result) is list and len(result) == parameters.popsize
        assert all(type(point) is list and len(point) == dimension for point in result)
        assert all(type(value) is float for point in result for value in point)
        assert len({tuple(point) for point in result}) == parameters.popsize


def test_ask_draws_one_standard_normal_number_for_each_coordinate():
    parameters = strategy_parameters(3)
    rng = Fixed(0.0)
    result = ask(initial_state([1.0, -2.0, 4.0], 0.5), parameters, rng)
    assert rng.calls == [(0, 1)] * (3 * parameters.popsize)
    assert result == [[1.0, -2.0, 4.0]] * parameters.popsize


def test_a_point_is_the_mean_plus_sigma_times_the_scaled_draws():
    parameters = strategy_parameters(2)
    identity = ((1.0, 0.0), (0.0, 1.0))
    for point in ask(state_with(identity), parameters, Fixed(1.0)):
        assert isclose(point[0], 1.5, rel_tol=1e-12)
        assert isclose(point[1], -1.5, rel_tol=1e-12)
    stretched = ((9.0, 0.0), (0.0, 4.0))
    for point in ask(state_with(stretched), parameters, Fixed(1.0)):
        assert isclose(abs(point[0] - 1.0), 0.5 * 3.0, rel_tol=1e-9)
        assert isclose(abs(point[1] + 2.0), 0.5 * 2.0, rel_tol=1e-9)


def test_the_points_have_the_covariance_of_the_state():
    covariance = ((4.0, 1.5), (1.5, 1.0))
    state = state_with(covariance, mean=(10.0, -10.0), sigma=2.0)
    parameters = strategy_parameters(2, popsize=4000)
    cloud = ask(state, parameters, random.Random(5))
    centre = [sum(point[i] for point in cloud) / len(cloud) for i in range(2)]
    assert abs(centre[0] - 10.0) < 0.4 and abs(centre[1] + 10.0) < 0.2
    for i in range(2):
        for j in range(2):
            moment = sum((p[i] - centre[i]) * (p[j] - centre[j]) for p in cloud) / len(
                cloud
            )
            assert isclose(moment, 4.0 * covariance[i][j], rel_tol=0.15)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_fmin_finds_the_minimum_of_the_test_functions(seed):
    for objective, start, optimum in (
        (sphere, [1.0] * 5, 0.0),
        (elli, [1.0] * 5, 0.0),
        (rosenbrock, [0.0, 0.0], 1.0),
    ):
        result = fmin(objective, start, 0.5, seed=seed)
        assert isinstance(result, Result)
        assert result.f < 1e-10
        assert all(abs(value - optimum) < 1e-4 for value in result.x)
        assert result.stop in REASONS
        assert type(result.x) is tuple and len(result.x) == len(start)


def test_the_result_reports_the_best_point_of_all_evaluations():
    seen = []

    def objective(x):
        assert type(x) is list and len(x) == 3
        seen.append((rosenbrock(x), tuple(x)))
        return seen[-1][0]

    result = fmin(objective, [0.0, 0.0, 0.0], 0.5, seed=4, maxfevals=400)
    assert result.evaluations == len(seen)
    assert result.evaluations == result.iterations * strategy_parameters(3).popsize
    best = min(seen)
    assert result.f == best[0] and result.x == best[1]


def test_equal_arguments_give_an_equal_result():
    first = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=7, maxfevals=300)
    assert fmin(rosenbrock, [0.0, 0.0], 0.5, seed=7, maxfevals=300) == first
    assert fmin(rosenbrock, [0.0, 0.0], 0.5, seed=8, maxfevals=300).x != first.x


def test_a_target_value_ends_the_loop_early():
    full = fmin(sphere, [1.0, 1.0, 1.0], 0.5, seed=1)
    early = fmin(sphere, [1.0, 1.0, 1.0], 0.5, seed=1, ftarget=1e-3)
    assert early.stop == "ftarget" and early.f <= 1e-3
    assert early.evaluations < full.evaluations
    assert fmin(sphere, [0.0, 0.0], 0.5, seed=1, ftarget=1e9).iterations == 1


def test_the_budget_of_evaluations_ends_the_loop_after_a_full_step():
    result = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=50)
    assert result.stop == "maxfevals"
    assert result.evaluations == 54 and result.iterations == 9
    result = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=48, popsize=12)
    assert result.evaluations == 48 and result.iterations == 4
    assert fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=1).evaluations == 6


def test_equal_values_or_a_tiny_step_size_end_the_loop():
    flat = fmin(lambda x: 7.0, [1.0, 1.0], 0.5, seed=1)
    assert flat.stop == "tolfun" and flat.iterations == 1 and flat.f == 7.0
    for seed in (1, 2, 3):
        result = fmin(lambda x: sphere(x) ** 0.25, [1.0, 1.0], 0.5, seed=seed)
        assert result.stop == "tolx"
        assert result.f < 1e-4


def test_arguments_out_of_range_raise_the_errors_of_the_units_below():
    with pytest.raises(ValueError):
        fmin(sphere, [], 0.5)
    with pytest.raises(ValueError):
        fmin(sphere, [1.0, 1.0], 0.0)
    with pytest.raises(ValueError):
        fmin(sphere, [1.0, 1.0], 0.5, popsize=1)
    with pytest.raises(TypeError):
        fmin(sphere, [1.0, 1.0], 0.5, popsize=6.0)


def test_fmin_defaults_to_seed_one():
    implicit = fmin(rosenbrock, [0.0, 0.0], 0.5, maxfevals=300)
    assert implicit == fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=300)
    assert implicit != fmin(rosenbrock, [0.0, 0.0], 0.5, seed=2, maxfevals=300)


def test_a_step_value_equal_to_the_target_ends_with_ftarget():
    result = fmin(lambda x: 7.0, [1.0, 1.0], 0.5, seed=1, ftarget=7.0)
    assert result.stop == "ftarget"
    assert result.iterations == 1


def test_condition_uses_a_strict_largest_eigenvalue_threshold():
    patch = pytest.MonkeyPatch()
    identity = [[1.0, 0.0], [0.0, 1.0]]

    def run(smallest, largest):
        calls = []

        def fake_eigh(matrix):
            calls.append(matrix)
            if len(calls) == 1:
                return [1.0, 1.0], identity
            return [smallest, largest], identity

        patch.setattr("cmaregen.strategy.eigh", fake_eigh)
        return fmin(
            lambda x: 7.0,
            [0.0, 0.0],
            0.5,
            seed=1,
            popsize=4,
            maxfevals=100,
        )

    try:
        assert run(0.001, 100000000000.0005).stop == "condition"
        assert run(1.0, 100000000000000.0).stop == "tolfun"
    finally:
        patch.undo()
```

## Consumers (must keep working)

- `src/cmaregen/__init__.py` (code): re-exports the three names
- `scripts/demo.py` (code): minimises the Rosenbrock function with fmin
- `README.md` (doc): shows a call of fmin
