# Regeneration bundle: cmaregen.objectives

Write `src/cmaregen/objectives.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The test functions that the examples minimise: `sphere`, `elli`, `tablet` and `rosenbrock`. Each takes a point as a sequence of numbers and returns one number. The module is four public functions without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `objectives` may import: nothing inside the package
- `depends_on`, what this unit may import: nothing inside the package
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

### OBJ-1

- scope: sphere
- invariant: `sphere(x)` is the sum of the squares of the coordinates: `sphere([3, 4]) == 25`.
- reason: The sphere is the function on which every step of the optimiser can be predicted. A variant that divides by the dimension or takes the root has the same minimum and another rate of convergence.
- evaluations: test_sphere_is_the_sum_of_the_squares
- decisions: follows-purecma

### OBJ-2

- scope: elli
- invariant: `elli(x)` is the sum of `1e6 ** (i / (n - 1)) * x[i]**2` over the `n` coordinates: the first coordinate has the weight 1 and the last the weight 1e6, so `elli([1, 1, 1])` is 1001001.
- reason: Texts give the ellipsoid with the condition number 1e6 and others with the axis ratio 1e3 squared, with the exponent `i / n` or with the long axis first. The optimiser needs a fixed number of steps for one of them, and a report names that function.
- evaluations: test_elli_weights_the_coordinates_from_one_to_a_million
- decisions: follows-purecma, floats-with-tolerance

### OBJ-3

- scope: tablet
- invariant: `tablet(x)` is `1e6 * x[0]**2` plus the squares of the other coordinates: `tablet([1, 2])` is 1000004.
- reason: The tablet has one short axis and the cigar one long axis. An implementation that puts the weight on the other coordinates is the cigar under the name of the tablet.
- evaluations: test_tablet_weights_the_first_coordinate_with_a_million
- decisions: follows-purecma

### OBJ-4

- scope: rosenbrock
- invariant: `rosenbrock(x)` is the sum of `100 * (x[i]**2 - x[i + 1])**2 + (x[i] - 1)**2` over `i` from 0 to `n - 2`: `rosenbrock([1, 2, 3])` is 201.
- reason: The term for one pair of coordinates is known to every generator. The chain over more than two coordinates is written with pairs that overlap, and a version with pairs that do not overlap passes every test in two dimensions.
- evaluations: test_rosenbrock_has_its_known_values
- decisions: follows-purecma

### OBJ-5

- scope: sphere, elli, tablet, rosenbrock
- invariant: Every function is 0 at its minimum, the origin or for `rosenbrock` the point of ones, and positive near it. An empty point raises `ValueError`, and so does a point with one coordinate for `elli` and `rosenbrock`.
- reason: `fmin` stops at a target value, and a test that expects 0 at the minimum fails for a function with an offset. `elli` divides by `n - 1`, and one coordinate would be a `ZeroDivisionError` from inside the optimiser.
- evaluations: test_every_function_is_zero_at_its_minimum_and_positive_elsewhere, test_a_point_with_too_few_coordinates_raises_value_error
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
"""Test functions for an optimiser: each maps a point to a number that is to be minimised."""


def sphere(x: Sequence[float]) -> float:
    """Return the sum of the squares of the coordinates of `x`.

    The minimum is 0 at the origin.

    Args:
        x: The point, a sequence of at least one number.

    Returns:
        float: ``x[0]**2 + x[1]**2 + ...``.

    Raises:
        ValueError: If `x` is empty.

    Examples:
        ```{python}
        from cmaregen.objectives import sphere

        print(sphere([3, 4]))
        ```
    """
    ...


def elli(x: Sequence[float]) -> float:
    """Return the value of the ellipsoid function at `x`.

    Coordinate ``i`` of ``n`` has the weight ``1e6 ** (i / (n - 1))``: the first weight is
    1, the last is 1e6, and the value is the sum of ``weight * x[i]**2``. The minimum is 0
    at the origin.

    Args:
        x: The point, a sequence of at least two numbers.

    Returns:
        float: The weighted sum of the squares.

    Raises:
        ValueError: If `x` has fewer than two coordinates.

    Examples:
        ```{python}
        from cmaregen.objectives import elli

        print(elli([1, 1, 1]))
        ```
    """
    ...


def tablet(x: Sequence[float]) -> float:
    """Return the value of the tablet function at `x`.

    The first coordinate has the weight 1e6 and every other coordinate the weight 1; the
    value is the sum of ``weight * x[i]**2``. The minimum is 0 at the origin.

    Args:
        x: The point, a sequence of at least one number.

    Returns:
        float: ``1e6 * x[0]**2 + x[1]**2 + ...``.

    Raises:
        ValueError: If `x` is empty.

    Examples:
        ```{python}
        from cmaregen.objectives import tablet

        print(tablet([1, 2]))
        ```
    """
    ...


def rosenbrock(x: Sequence[float]) -> float:
    """Return the value of the Rosenbrock function at `x`.

    The value is the sum over ``i`` from 0 to ``n - 2`` of
    ``100 * (x[i]**2 - x[i + 1])**2 + (x[i] - 1)**2``. The minimum is 0 at the point whose
    coordinates are all 1.

    Args:
        x: The point, a sequence of at least two numbers.

    Returns:
        float: The value of the function.

    Raises:
        ValueError: If `x` has fewer than two coordinates.

    Examples:
        ```{python}
        from cmaregen.objectives import rosenbrock

        print(rosenbrock([1, 1, 1]), rosenbrock([0, 0]))
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_objectives.py`

```python
"""Durable evaluations of the unit cmaregen.objectives (regen/units/objectives.toml).

They use the four public functions only and compare with values that were computed by
hand, so they stay valid when the module is deleted and written again.
"""

from math import isclose

import pytest

from cmaregen.objectives import elli, rosenbrock, sphere, tablet

pytestmark = pytest.mark.regen


def test_sphere_is_the_sum_of_the_squares():
    assert sphere([3, 4]) == 25
    assert sphere([-2.0]) == 4.0
    assert sphere((0.5, -0.5, 1.5)) == 2.75


def test_elli_weights_the_coordinates_from_one_to_a_million():
    assert isclose(elli([1, 0]), 1.0, rel_tol=1e-12)
    assert isclose(elli([0, 1]), 1e6, rel_tol=1e-12)
    assert isclose(elli([1, 1, 1]), 1001001.0, rel_tol=1e-12)
    assert isclose(elli([2, 0, 0, 0, 3]), 4 + 9e6, rel_tol=1e-12)
    assert isclose(elli([0, 0, 1, 0, 0]), 1e3, rel_tol=1e-12)


def test_tablet_weights_the_first_coordinate_with_a_million():
    assert isclose(tablet([1, 2]), 1e6 + 4, rel_tol=1e-12)
    assert tablet([0, 3, 4]) == 25
    assert isclose(tablet([2]), 4e6, rel_tol=1e-12)


def test_rosenbrock_has_its_known_values():
    assert rosenbrock([0, 0]) == 1
    assert rosenbrock([-1, 1]) == 4
    assert rosenbrock([0, 0, 0]) == 2
    assert rosenbrock([1, 2, 3]) == 201
    assert isclose(rosenbrock([0.5, 0.5]), 6.5, rel_tol=1e-12)


def test_every_function_is_zero_at_its_minimum_and_positive_elsewhere():
    for dimension in (2, 3, 7):
        assert sphere([0] * dimension) == 0
        assert elli([0] * dimension) == 0
        assert tablet([0] * dimension) == 0
        assert rosenbrock([1] * dimension) == 0
        for function in (sphere, elli, tablet):
            assert function([0] * (dimension - 1) + [1e-3]) > 0
            assert function([-1e-3] + [0] * (dimension - 1)) > 0
        assert rosenbrock([1] * (dimension - 1) + [1.001]) > 0
        assert rosenbrock([0.999] + [1] * (dimension - 1)) > 0


def test_a_point_with_too_few_coordinates_raises_value_error():
    for function in (sphere, tablet, elli, rosenbrock):
        with pytest.raises(ValueError):
            function([])
    for function in (elli, rosenbrock):
        with pytest.raises(ValueError):
            function([1.0])
    assert sphere([2]) == 4
```

## Consumers (must keep working)

- `src/cmaregen/__init__.py` (code): re-exports the four functions
- `scripts/demo.py` (code): minimises rosenbrock
- `scripts/reference.py` (code): evaluates the points of the comparison with rosenbrock
- `tests/test_regen_eval_update.py` (code): the evaluations of update take the fitness of their points from rosenbrock
- `tests/test_regen_eval_strategy.py` (code): the evaluations of strategy minimise sphere, elli and rosenbrock
- `tests/test_strategy.py` (code): the unit test of strategy minimises sphere
- `README.md` (doc): lists the functions
