"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence, TypeAlias

Matrix: TypeAlias = list[list[float]]

from cmaregen.linalg import dot, eigh, minus
from cmaregen.parameters import StrategyParameters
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
        raise ValueError("the start has no coordinates")
    if not sigma > 0:
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    covariance = tuple(
        tuple(1.0 if i == j else 0.0 for j in range(dimension))
        for i in range(dimension)
    )
    zero = tuple(0.0 for _ in range(dimension))
    return State(mean=mean, sigma=float(sigma), covariance=covariance, path_sigma=zero, path_c=zero, evaluations=0)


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
    n = parameters.dimension

    # --- validation -----------------------------------------------------------------------
    if len(state.mean) != n:
        raise ValueError(
            f"the state has {len(state.mean)} coordinates but the parameters are for {n}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )
    for sol in solutions:
        if len(sol) != n:
            raise ValueError(
                f"a solution has {len(sol)} coordinates but the dimension is {n}"
            )

    # --- 1. evaluations -------------------------------------------------------------------------
    evaluations = state.evaluations + parameters.popsize

    # --- 2. new mean and y ------------------------------------------------------------------------
    mean = new_mean(solutions, fitnesses, parameters)
    old_mean = list(state.mean)
    y = minus(mean, old_mean)

    # --- 3. path_sigma (uses C^{-1/2} * y) ----------------------------------------------------------
    eigenvalues, basis = eigh(list(state.covariance))
    c_inv_sqrt_y = _inverse_root_apply(eigenvalues, basis, y)

    cs_factor = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / state.sigma
    path_sigma = [
        (1 - parameters.cs) * old + cs_factor * z
        for old, z in zip(state.path_sigma, c_inv_sqrt_y)
    ]

    # --- 4. hsig ---------------------------------------------------------------------------------------
    sum_ps2 = sum(v ** 2 for v in path_sigma)
    denom = 1 - (1 - parameters.cs) ** (2 * evaluations / parameters.popsize)
    if denom <= 0:
        hsig = 1.0
    else:
        ratio = sum_ps2 / n / denom
        threshold = 2 + 4 / (n + 1)
        hsig = 1.0 if ratio < threshold else 0.0

    # --- 5. path_c ------------------------------------------------------------------------------------------
    cc_factor = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / state.sigma
    path_c = [
        (1 - parameters.cc) * old + hsig * cc_factor * yi
        for old, yi in zip(state.path_c, y)
    ]

    # --- 6. covariance matrix ---------------------------------------------------------------------------------
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    scale_old = 1 - c1a - parameters.cmu
    inv_sigma_sq = 1.0 / (state.sigma ** 2)

    # Rank-one term: path_c outer product scaled by c1
    rank_one = [[path_c[i] * path_c[j] for j in range(n)] for i in range(n)]

    # Rank-mu term: sum(w[k] * d_k * d_k^T) where d_k = ranked_solution - old_mean
    from cmaregen.recombination import ranked as _ranked
    sorted_solutions = _ranked(solutions, fitnesses)
    rank_mu = [[0.0] * n for _ in range(n)]
    for k in range(parameters.mu):
        sol = sorted_solutions[k]
        d_k = minus(list(sol), old_mean)
        w = parameters.weights[k]
        for i in range(n):
            wi_di = w * d_k[i]
            if wi_di == 0.0:
                continue
            row_i = rank_mu[i]
            for j in range(i, n):
                row_i[j] += wi_di * d_k[j]

    # Combine into new covariance (symmetric)
    new_cov = [[0.0] * n for _ in range(n)]
    for i in range(n):
        old_row = state.covariance[i]
        new_row = new_cov[i]
        r1_row = rank_one[i]
        rm_row = rank_mu[i]
        for j in range(i, n):
            val = (
                scale_old * old_row[j]
                + parameters.c1 * r1_row[j]
                + parameters.cmu * inv_sigma_sq * rm_row[j]
            )
            new_row[j] = val
            if i != j:
                new_cov[j][i] = val

    # --- 7. step size ------------------------------------------------------------------------------------------
    sigma_new = state.sigma * math.exp(
        min(1.0, parameters.cs / parameters.damps * (sum_ps2 / n - 1) / 2)
    )

    return State(
        mean=tuple(float(v) for v in mean),
        sigma=float(sigma_new),
        covariance=tuple(tuple(row) for row in new_cov),
        path_sigma=tuple(float(v) for v in path_sigma),
        path_c=tuple(float(v) for v in path_c),
        evaluations=evaluations,
    )


def _inverse_root_apply(
    eigenvalues: list[float], basis: list[list[float]], vector: list[float]
) -> list[float]:
    """Compute C^{-1/2} * vector where C = B diag(eigenvalues) B^T.

    The operation is B * diag(1/sqrt(d)) * B^T * v, done in three steps:
    project onto eigenvectors (B^T * v), scale by 1/sqrt(d), transform back (B * scaled).

    Args:
        eigenvalues: Eigenvalues of C in increasing order.
        basis: Orthonormal eigenvector matrix where column k is the eigenvector for
            eigenvalue k, i.e. ``basis[i][k]`` is coordinate ``i`` of vector ``k``.
        vector: The vector to transform.

    Returns:
        list[float]: C^{-1/2} * vector.
    """
    n = len(vector)
    # Step 1: project v onto eigenvectors -> z_k = sum_i basis[i][k] * v[i]
    projected = [0.0] * n
    for k in range(n):
        s = 0.0
        for i in range(n):
            s += basis[i][k] * vector[i]
        projected[k] = s

    # Step 2 & 3: scale by 1/sqrt(eigenvalue) and transform back
    result = [0.0] * n
    for k in range(n):
        ev = eigenvalues[k]
        inv_sqrt_ev = 1.0 / math.sqrt(ev) if ev > 0 else 0.0
        scaled = projected[k] * inv_sqrt_ev
        # Add contribution to result: basis[i][k] * scaled for each i
        for i in range(n):
            result[i] += basis[i][k] * scaled

    return result
