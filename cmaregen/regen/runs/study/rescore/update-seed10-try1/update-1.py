"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from cmaregen.linalg import dot, eigh, eye, minus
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
        # ((1.0, 2.0), 0.5, ((1.0, 0.0), (0.0, 1.0)), 0)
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
        # (0.0, 0.0)
        ```
    """
    if len(start) == 0:
        raise ValueError(f"start has no coordinate: {list(start)!r}")
    if not sigma > 0:
        raise ValueError(f"sigma must be positive, got {sigma!r}")
    dimension = len(start)
    return State(
        mean=tuple(float(value) for value in start),
        sigma=float(sigma),
        covariance=tuple(tuple(row) for row in eye(dimension)),
        path_sigma=(0.0,) * dimension,
        path_c=(0.0,) * dimension,
        evaluations=0,
    )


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
        # [0.9856 0.2715] 4
        ```
    """
    dimension = len(state.mean)
    if parameters.dimension != dimension:
        raise ValueError(
            f"the parameters are for {parameters.dimension} coordinates, "
            f"but the state has {dimension}"
        )

    popsize = parameters.popsize
    mu = parameters.mu
    n = float(dimension)

    if len(solutions) != popsize:
        raise ValueError(
            f"the step has {len(solutions)} solutions, but the parameters "
            f"ask for {popsize}"
        )
    if len(fitnesses) != popsize:
        raise ValueError(
            f"the step has {len(fitnesses)} fitness values, but the parameters "
            f"ask for {popsize}"
        )

    old_mean = state.mean
    sigma = state.sigma
    evaluations = state.evaluations + popsize

    mean = new_mean(solutions, fitnesses, parameters)  # raises ValueError on a wrong length
    y = minus(mean, list(old_mean))

    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    z = _inverse_sqrt(eigenvalues, basis, y)

    cs = parameters.cs
    cc = parameters.cc
    c1 = parameters.c1
    cmu = parameters.cmu
    mueff = parameters.mueff
    weights = parameters.weights

    # 3. evolution path of the step size
    factor_sigma = math.sqrt(cs * (2 - cs) * mueff) / sigma
    path_sigma = [
        (1 - cs) * old + factor_sigma * value for old, value in zip(state.path_sigma, z)
    ]

    # 4. hsig from the new path and the new number of evaluations
    expected_length = 1 - (1 - cs) ** (2 * evaluations / popsize)
    if expected_length > 0:
        observed = sum(value * value for value in path_sigma) / n / expected_length
        hsig = 1.0 if observed < 2 + 4 / (dimension + 1) else 0.0
    else:
        hsig = 0.0

    # 5. evolution path of the covariance matrix
    factor_c = math.sqrt(cc * (2 - cc) * mueff) / sigma
    path_c = [
        (1 - cc) * old + hsig * factor_c * value
        for old, value in zip(state.path_c, y)
    ]

    # 6. covariance matrix: the rank-one update of the path and the rank-mu update
    c1a = c1 * (1 - (1 - hsig) * cc * (2 - cc))
    decay = 1 - c1a - cmu
    ranked_solutions = sorted(enumerate(solutions), key=lambda pair: fitnesses[pair[0]])[:mu]

    # The rank-one term is added once, then the whole matrix is divided by sigma**2.
    covariance_rows = [
        [decay * state.covariance[i][j] + c1 * path_c[i] * path_c[j] for j in range(dimension)]
        for i in range(dimension)
    ]

    # The rank-mu term: the mu best solutions, each as a vector minus the old mean.
    best = [ranked_solutions[k][1] for k in range(mu)]
    deltas = [[float(solution[i]) - old_mean[i] for i in range(dimension)] for solution in best]

    inverse_sigma_squared = 1.0 / (sigma * sigma)
    covariance = []
    for i in range(dimension):
        row_sum = [0.0] * dimension
        for k, delta in enumerate(deltas):
            weighted = weights[k] * delta[i]
            for j in range(dimension):
                row_sum[j] += weighted * delta[j]
        covariance.append(
            tuple(value * inverse_sigma_squared + cmu * value / inverse_sigma_squared
                  if False else 0.0 for value in row_sum)
        )

    # Build the final rows: (rank-one part) / sigma**2 plus (rank-mu part).
    covariance = []
    for i in range(dimension):
        new_row = tuple(
            covariance_rows[i][j] * inverse_sigma_squared
            + cmu * sum(weights[k] * deltas[k][i] * deltas[k][j] for k in range(mu)) * inverse_sigma_squared
            for j in range(dimension)
        )
        covariance.append(new_row)

    # 7. step size
    length = sum(value * value for value in path_sigma)
    new_sigma = sigma * math.exp(min(1.0, cs / parameters.damps * (length / n - 1) / 2))

    return State(
        mean=tuple(float(value) for value in mean),
        sigma=float(new_sigma),
        covariance=tuple(covariance),
        path_sigma=tuple(path_sigma),
        path_c=tuple(path_c),
        evaluations=evaluations,
    )


def _inverse_sqrt(eigenvalues: Sequence[float], basis: Sequence[Sequence[float]], vector: Sequence[float]) -> list[float]:
    """Return ``C**(-1/2) * vector`` from the eigen decomposition of C.

    Args:
        eigenvalues: The eigenvalues, in increasing order, all positive.
        basis: The orthonormal basis; ``basis[i][k]`` is coordinate ``i`` of the
            eigenvector of eigenvalue ``k``.
        vector: The vector to transform.

    Returns:
        list[float]: ``B * diag(1 / sqrt(d)) * B^T * vector``, a new list.

    Raises:
        ValueError: If an eigenvalue is not positive or the lengths do not fit.

    Examples:
        ```{python}
        from cmaregen.linalg import eigh
        from cmaregen.update import _inverse_sqrt

        values, basis = eigh([[2.0, 0.0], [0.0, 8.0]])
        print([round(value, 6) for value in _inverse_sqrt(values, basis, [1.0, 0.0])])
        # [0.707107, 0.0]
        ```
    """
    n = len(vector)
    if len(eigenvalues) != n or any(value <= 0 for value in eigenvalues):
        raise ValueError(f"the eigen decomposition does not fit the vector: {list(eigenvalues)!r}")

    # B^T * vector, then scale by 1/sqrt(d), then multiply by B
    btv = [sum(basis[i][k] * vector[i] for i in range(n)) for k in range(n)]
    scaled = [btv[k] / math.sqrt(eigenvalues[k]) for k in range(n)]
    result = dot(basis, scaled)
    return result


__all__ = ["State", "initial_state", "tell"]
