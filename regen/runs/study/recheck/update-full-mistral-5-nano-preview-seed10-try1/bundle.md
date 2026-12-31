# Regeneration bundle: cmaregen.update

Write `src/cmaregen/update.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The state of a CMA-ES and its update: `initial_state(start, sigma)` and `tell(state, solutions, fitnesses, parameters)`, which returns the state after one step. `State` is a frozen dataclass with the mean, the step size, the covariance matrix, the two evolution paths and the number of evaluations. The update is the method `tell` of the module purecma of pycma with positive weights.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `update` may import: linalg, parameters, recombination
- `depends_on`, what this unit may import: cmaregen.linalg; cmaregen.parameters; cmaregen.recombination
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

### UPD-1

- scope: initial_state
- invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
- reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
- evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error, test_a_single_coordinate_start_is_accepted
- decisions: argument-errors

### UPD-2

- scope: State, tell
- invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
- reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
- evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
- decisions: follows-purecma

### UPD-3

- scope: tell
- invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
- reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
- evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
- decisions: follows-purecma

### UPD-4

- scope: tell
- invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
- reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
- evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
- decisions: follows-purecma, floats-with-tolerance

### UPD-5

- scope: tell
- invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
- reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
- evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
- decisions: follows-purecma, floats-with-tolerance

### UPD-6

- scope: tell
- invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
- reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
- evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error, test_tell_rejects_a_dimension_mismatch_before_reading_the_solutions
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
"""The state of a CMA-ES and its update from the points of one step."""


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

### cmaregen.recombination

```python
def ranked(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]) -> list[Sequence[float]]:
    """Return the solutions in the order of their fitness, the smallest fitness first.

    The CMA-ES minimises, so the best solution is the first of the result. Solutions with
    equal fitness keep the order that they have in `solutions`. The arguments are not
    changed.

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

## Durable evaluations

`tests/test_regen_eval_update.py`

```python
"""Durable evaluations of the unit cmaregen.update (regen/units/update.toml).

They use the three public names only. REFERENCE holds the state that the class CMAES of
pycma 4.6.0 (cma.purecma) reaches after some steps from the same points, with the
dimension as the key; regen/decisions/follows-purecma.toml says how it was obtained. The
points of a step are no random numbers: `points` computes them from the state, so the
test needs no generator. The other tests compute what they expect with their own
arithmetic.
"""

from dataclasses import FrozenInstanceError
from math import e, isclose, sin

import pytest

from cmaregen.objectives import rosenbrock
from cmaregen.parameters import strategy_parameters
from cmaregen.update import State, initial_state, tell

pytestmark = pytest.mark.regen

REFERENCE = {
    2: {
        "start": [0.5, -0.5],
        "steps": 6,
        "mean": [0.29888714192392063, 0.17044460817757828],
        "sigma": 0.2742243786821375,
        "path_sigma": [-1.2032778978408851, 0.7215358364659952],
        "path_c": [-0.9386913162551414, 0.169996214333055],
        "covariance": [
            [0.601565582294262, 0.12814238117250532],
            [0.12814238117250532, 0.8077674384733478],
        ],
        "evaluations": 36,
    },
    3: {
        "start": [0.0, 0.0, 0.0],
        "steps": 6,
        "mean": [0.006393986379275203, 0.012716200991426079, 0.01277955880896223],
        "sigma": 0.1962437823642613,
        "path_sigma": [-1.3828308645689749, -0.6674757120120709, 0.3764079765583708],
        "path_c": [-1.405004683602104, -0.7580794529754256, 0.261969066463079],
        "covariance": [
            [0.9077083159556696, 0.3666789577706957, 0.028613690998997538],
            [0.3666789577706957, 0.7079933447346406, 0.12268129273478333],
            [0.028613690998997538, 0.12268129273478333, 0.5398075365055158],
        ],
        "evaluations": 42,
    },
    5: {
        "start": [1.0, 0.0, -1.0, 0.5, 2.0],
        "steps": 4,
        "mean": [
            0.65040124284587,
            0.2811969517915022,
            -0.2264112111057116,
            1.3852237119727202,
            2.5611555152144754,
        ],
        "sigma": 0.38079050383685314,
        "path_sigma": [
            -1.2981323335605293,
            -0.04018589145840856,
            1.23753986523395,
            1.90615407993758,
            1.6365678507473067,
        ],
        "path_c": [
            -1.3242505076280329,
            -0.029784887433041418,
            1.2793407200657703,
            1.9587805932945845,
            1.6741174900316356,
        ],
        "covariance": [
            [
                0.8643401968357949,
                0.03896740067445841,
                -0.10605224512790778,
                -0.1988734540346553,
                -0.19381004552362474,
            ],
            [
                0.03896740067445841,
                0.8986892997722271,
                0.26132177424957925,
                0.1948655789384141,
                0.03249742426158778,
            ],
            [
                -0.10605224512790777,
                0.26132177424957925,
                1.1996071238385486,
                0.4926926525458225,
                0.24280980834594842,
            ],
            [
                -0.19887345403465534,
                0.19486557893841408,
                0.4926926525458225,
                1.2475513532460836,
                0.333612299515765,
            ],
            [
                -0.19381004552362474,
                0.03249742426158778,
                0.24280980834594842,
                0.333612299515765,
                0.9597450502963705,
            ],
        ],
        "evaluations": 32,
    },
}


def points(state, popsize, step):
    """The points of one step: the mean plus sigma times a fixed pattern of sines."""
    return [
        [
            state.mean[i] + state.sigma * sin(1 + 3 * k + 7 * i + 11 * step)
            for i in range(len(state.mean))
        ]
        for k in range(popsize)
    ]


def run(dimension):
    reference = REFERENCE[dimension]
    parameters = strategy_parameters(dimension)
    state = initial_state(reference["start"], 0.3)
    for step in range(reference["steps"]):
        solutions = points(state, parameters.popsize, step)
        state = tell(state, solutions, [rosenbrock(x) for x in solutions], parameters)
    return state, reference


def close(a, b):
    return isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)


def first_step(far=1.0):
    """One step in two dimensions from the origin; `far` scales the points."""
    parameters = strategy_parameters(2, popsize=4)
    solutions = [[far, 0.0], [0.0, far], [-far, 0.0], [0.0, -far]]
    state = tell(
        initial_state([0, 0], 0.5), solutions, [1.0, 2.0, 3.0, 4.0], parameters
    )
    return parameters, state


def test_the_initial_state_is_the_identity_with_paths_of_zero():
    state = initial_state([3, 4, 5], 2)
    assert isinstance(state, State)
    assert state.mean == (3.0, 4.0, 5.0) and type(state.mean[0]) is float
    assert state.sigma == 2.0 and type(state.sigma) is float
    assert state.covariance == ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    assert state.path_sigma == (0.0, 0.0, 0.0) and state.path_c == (0.0, 0.0, 0.0)
    assert state.evaluations == 0


def test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error():
    with pytest.raises(ValueError):
        initial_state([], 1.0)
    for sigma in (0, 0.0, -1.0):
        with pytest.raises(ValueError):
            initial_state([1.0, 2.0], sigma)


def test_a_state_cannot_be_changed_and_tell_returns_a_new_one():
    parameters = strategy_parameters(2, popsize=4)
    before = initial_state([0, 0], 0.5)
    solutions = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    after = tell(before, solutions, [1.0, 2.0, 3.0, 4.0], parameters)
    assert before == initial_state([0, 0], 0.5) and after != before
    assert solutions == [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    with pytest.raises(FrozenInstanceError):
        after.sigma = 1.0
    assert type(after.mean) is tuple and type(after.covariance) is tuple
    assert all(type(row) is tuple for row in after.covariance)
    assert type(after.path_sigma) is tuple and type(after.path_c) is tuple


def test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points():
    parameters, state = first_step()
    w0, w1 = parameters.weights
    assert state.evaluations == 4
    assert close(state.mean[0], w0) and close(state.mean[1], w1)
    again = tell(state, [[9.0, 9.0]] * 4, [1.0] * 4, parameters)
    assert again.evaluations == 8
    assert close(again.mean[0], 9.0) and close(again.mean[1], 9.0)


def test_the_first_step_from_the_identity_follows_the_formulas():
    p, state = first_step()
    w0, w1 = p.weights
    y = (w0, w1)
    csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
    ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
    square = sum((csn * value) ** 2 for value in y)
    assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
    for i in range(2):
        assert close(state.path_sigma[i], csn * y[i])
        assert close(state.path_c[i], ccn * y[i])
    assert close(
        state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
    )
    steps = ((1.0, 0.0), (0.0, 1.0))
    for i in range(2):
        for j in range(2):
            expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
            expected += p.c1 * ccn * y[i] * ccn * y[j]
            expected += (
                p.cmu
                * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
                / 0.25
            )
            assert close(state.covariance[i][j], expected)


def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
    p, state = first_step(far=100.0)
    w0, w1 = p.weights
    assert state.path_c == (0.0, 0.0)
    assert close(state.sigma, 0.5 * e)
    c1a = p.c1 * (1 - p.cc * (2 - p.cc))
    steps = ((100.0, 0.0), (0.0, 100.0))
    for i in range(2):
        for j in range(2):
            expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
            expected += (
                p.cmu
                * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
                / 0.25
            )
            assert close(state.covariance[i][j], expected)


@pytest.mark.parametrize("dimension", [2, 3, 5])
def test_several_steps_reach_the_reference_state(dimension):
    state, reference = run(dimension)
    assert state.evaluations == reference["evaluations"]
    assert close(state.sigma, reference["sigma"])
    for name in ("mean", "path_sigma", "path_c"):
        for value, expected in zip(getattr(state, name), reference[name], strict=True):
            assert close(value, expected)
    for row, expected_row in zip(
        state.covariance, reference["covariance"], strict=True
    ):
        for value, expected in zip(row, expected_row, strict=True):
            assert close(value, expected)


@pytest.mark.parametrize("dimension", [2, 3, 5])
def test_the_covariance_matrix_stays_symmetric_and_positive_definite(dimension):
    state, _reference = run(dimension)
    c = [list(row) for row in state.covariance]
    for i in range(dimension):
        for j in range(dimension):
            assert isclose(c[i][j], c[j][i], rel_tol=1e-12, abs_tol=1e-15)
    for k in range(dimension):  # every pivot of the elimination is positive
        assert c[k][k] > 0
        for i in range(k + 1, dimension):
            factor = c[i][k] / c[k][k]
            for j in range(k, dimension):
                c[i][j] -= factor * c[k][j]
    assert state.sigma > 0


def test_parameters_or_points_that_do_not_fit_the_state_raise_value_error():
    state = initial_state([0.0, 0.0], 0.5)
    solutions = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    values = [1.0, 2.0, 3.0, 4.0]
    with pytest.raises(ValueError):
        tell(state, solutions, values, strategy_parameters(3, popsize=4))
    with pytest.raises(ValueError):
        tell(state, solutions[:3], values[:3], strategy_parameters(2, popsize=4))
    with pytest.raises(ValueError):
        tell(state, solutions, values[:3], strategy_parameters(2, popsize=4))
    with pytest.raises(ValueError):
        tell(
            state,
            [[1.0], [0.0], [-1.0], [0.5]],
            values,
            strategy_parameters(2, popsize=4),
        )


def test_a_single_coordinate_start_is_accepted():
    state = initial_state([3], 2)
    assert state.mean == (3.0,)
    assert state.sigma == 2.0
    assert state.covariance == ((1.0,),)
    assert state.path_sigma == (0.0,) and state.path_c == (0.0,)
    assert state.evaluations == 0


def test_tell_rejects_a_dimension_mismatch_before_reading_the_solutions():
    state = initial_state([0.0, 0.0], 0.5)
    with pytest.raises(ValueError):
        tell(state, None, [], strategy_parameters(3, popsize=4))
```

## Consumers (must keep working)

- `src/cmaregen/__init__.py` (code): re-exports the three names
- `src/cmaregen/strategy.py` (code): starts with initial_state and calls tell after every step
- `scripts/reference.py` (code): compares the state after some steps with purecma
- `tests/test_regen_eval_strategy.py` (code): the evaluations of strategy build a State by hand and with initial_state
- `README.md` (doc): names the unit in the table
