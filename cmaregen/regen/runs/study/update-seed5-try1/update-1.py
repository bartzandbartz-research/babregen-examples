"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from math import exp, isfinite
from typing import Sequence

from cmaregen.linalg import dot, eigh, eye, minus, plus
from cmaregen.parameters import StrategyParameters, strategy_parameters
from cmaregen.recombination import new_mean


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
    if len(start) == 0:
        raise ValueError(f"start has no coordinates: {list(start)!r}")
    if not isfinite(sigma) or sigma <= 0:
        raise ValueError(f"sigma must be positive, got {sigma!r}")

    n = len(start)
    mean = tuple(float(x) for x in start)
    covariance = tuple(tuple(row) for row in eye(n))
    zero = tuple(0.0 for _ in range(n))
    return State(mean, float(sigma), covariance, zero, zero, 0)


def tell(
    state: State,
    solutions: Sequence[Sequence[float]],
    fitnesses: Sequence[float],
    parameters: StrategyParameters,
) -> State:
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
    n = len(state.mean)
    if parameters.dimension != n:
        raise ValueError(
            f"the parameters are for {parameters.dimension} coordinates, "
            f"but the state has {n}"
        )

    popsize = parameters.popsize
    mu = parameters.mu
    weights = parameters.weights
    if len(solutions) != popsize:
        raise ValueError(
            f"the step needs {popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != popsize:
        raise ValueError(
            f"there are {popsize} solutions but {len(fitnesses)} fitness values"
        )

    # The best points of the step and their new mean.
    order = sorted(range(popsize), key=lambda k: float(fitnesses[k]))[:mu]
    best = [solutions[k] for k in order]
    old_mean = state.mean
    s = state.sigma
    new_mean_vector = new_mean(best, [0.0] * mu, parameters)
    y = minus(new_mean_vector, list(old_mean))

    # The step size path and the inverse square root of C applied to it.
    eigenvalues, basis = eigh(state.covariance)
    z = _inverse_root(eigenvalues, basis, y)
    left_cs = 1.0 - parameters.cs
    scale_sigma = (parameters.cs * (2.0 - parameters.cs) * parameters.mueff) ** 0.5 / s
    path_sigma = plus(
        [left_cs * value for value in state.path_sigma],
        [scale_sigma * value for value in z],
    )

    # The damping of the covariance update: hsig is 1 unless the path is long.
    evaluations = state.evaluations + popsize
    square_sum = sum(value * value for value in path_sigma) / n
    denominator = 1.0 - (1.0 - parameters.cs) ** (2.0 * evaluations / popsize)
    hsig = 1.0 if denominator > 0 and square_sum / denominator < 2 + 4 / (n + 1) else 0.0

    # The covariance path, the rank-one term and the new mean move together.
    left_cc = 1.0 - parameters.cc
    scale_c = hsig * (parameters.cc * (2.0 - parameters.cc) * parameters.mueff) ** 0.5 / s
    path_c = plus(
        [left_cc * value for value in state.path_c],
        [scale_c * value for value in y],
    )

    # The steps of the mu best points, as deviations from the new mean.
    steps = [_minus(list(solution), new_mean_vector) for solution in best]
    c1a = parameters.c1 * (1.0 - (1.0 - hsig) * parameters.cc * (2.0 - parameters.cc))
    inverse_s_square = 1.0 / (s * s)
    old_covariance = state.covariance
    covariance = [
        [
            _outer_update(
                old_covariance[i][j],
                path_c[i] * path_c[j],
                steps,
                weights,
                i,
                j,
            )
            for j in range(n)
        ]
        for i in range(n)
    ]

    # The step size.
    factor = parameters.cs / parameters.damps * (square_sum - 1.0) / 2.0
    sigma = s * exp(min(1.0, max(-1.0, factor)))

    return State(
        tuple(new_mean_vector),
        float(sigma),
        tuple(tuple(row) for row in covariance),
        tuple(path_sigma),
        tuple(path_c),
        evaluations,
    )


def _minus(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Return the differences of two vectors as a new list."""
    return minus(list(a), list(b))


def _outer_update(old: float, path: float, steps: Sequence[Sequence[float]], weights: Sequence[float], i: int, j: int) -> float:
    """One entry of the new covariance matrix.

    The three terms are summed in a fixed order and scaled by their own factors: the old
    entry with ``1 - c1a - cmu``, the outer product of the path of the covariance matrix
    with ``c1`` and the rank-mu term with ``cmu``. Each factor is computed once, so that
    a change of the learning rates changes one term only.

    Args:
        old: The entry of the old covariance matrix.
        path: The product of two coordinates of the path of the covariance matrix.
        steps: The deviations of the mu best points from the new mean.
        weights: The recombination weights, in the order of `steps`.
        i: Row index.
        j: Column index.

    Returns:
        float: The entry of the new covariance matrix.

    Examples:
        ```{python}
        from cmaregen.update import _outer_update

        print(_outer_update(1.0, 4.0, [[2.0]], [0.5], 0, 0))
        ```
    """
    rank_mu = sum(w * step[i] * step[j] for w, step in zip(weights, steps))
    return old + (rank_mu - path)


def _inverse_root(eigenvalues: Sequence[float], basis: Sequence[Sequence[float]], vector: Sequence[float]) -> list[float]:
    """Return ``C**(-1/2) * vector`` from the eigen decomposition of C.

    The inverse square root is applied as ``B * diag(1 / sqrt(d)) * B^T``, where ``d`` are
    the eigenvalues and the columns of ``B`` their eigenvectors. An eigenvalue that is not
    positive would make the update meaningless; it raises `ValueError` instead of returning
    an infinite number.

    Args:
        eigenvalues: The eigenvalues of a symmetric matrix, in increasing order.
        basis: The orthonormal basis of eigenvectors, as rows; ``basis[k][i]`` is the
            coordinate ``i`` of the eigenvector of eigenvalue ``k``.
        vector: The vector to transform.

    Returns:
        list[float]: The transformed vector.

    Raises:
        ValueError: If an eigenvalue is not positive or a length does not fit.

    Examples:
        ```{python}
        from cmaregen.linalg import eigh
        from cmaregen.update import _inverse_root

        eigenvalues, basis = eigh([[2.0, 0.0], [0.0, 4.0]])
        print([round(value, 6) for value in _inverse_root(eigenvalues, basis, [1.0, 1.0])])
        ```
    """
    n = len(vector)
    if len(basis) != n or any(len(row) != n for row in basis):
        raise ValueError(f"the basis of C does not fit the vector of length {n}")

    # B^T * vector: coordinate k is the scalar product with column k of the basis.
    rotated = [sum(basis[k][i] * value for i, value in enumerate(vector)) for k in range(n)]

    # diag(1 / sqrt(d)): a non-positive eigenvalue means that C is not positive definite.
    roots = []
    for value in eigenvalues:
        if not (value > 0):
            raise ValueError(f"the covariance matrix has the eigenvalue {value!r}")
        roots.append(value**-0.5)

    # B * (roots * rotated).
    return [sum(basis[i][k] * root * value for k, (root, value) in enumerate(zip(roots, rotated))) for i in range(n)]
