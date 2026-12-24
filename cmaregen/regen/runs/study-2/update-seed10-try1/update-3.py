"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence, TypeAlias

from cmaregen.linalg import dot, eigh, minus
from cmaregen.parameters import StrategyParameters, strategy_parameters
from cmaregen.recombination import new_mean, ranked

Matrix: TypeAlias = list[list[float]]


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
    dimension = len(start)
    if dimension == 0:
        raise ValueError("start must have at least one coordinate")
    if not sigma > 0:
        raise ValueError(f"sigma must be positive, got {sigma}")

    n = float(dimension)
    identity = tuple(tuple(1.0 if i == j else 0.0 for j in range(dimension)) for i in range(dimension))
    zeros = tuple([0.0] * dimension)

    return State(
        mean=tuple(float(x) for x in start),
        sigma=float(sigma),
        covariance=identity,
        path_sigma=zeros,
        path_c=zeros,
        evaluations=0,
    )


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
    n = len(state.mean)

    # --- validation -----------------------------------------------------------
    if parameters.dimension != n:
        raise ValueError(
            f"parameters are for dimension {parameters.dimension}, but the state has "
            f"{n} coordinates"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )
    for idx, sol in enumerate(solutions):
        if len(sol) != n:
            raise ValueError(
                f"solution {idx} has length {len(sol)}, expected {n}"
            )

    p = parameters
    s = state.sigma  # old step size

    # --- 1. evaluations ------------------------------------------------------
    evaluations = state.evaluations + p.popsize

    # --- 2. mean -----------------------------------------------------------------
    new_mean_vec = new_mean(solutions, fitnesses, p)
    y = minus(new_mean_vec, list(state.mean))

    # --- eigendecomposition of C for C^{-1/2} ------------------------------------
    eigenvalues, basis = eigh([list(row) for row in state.covariance])

    # z = C^{-1/2} * y  via B^T then scale by 1/sqrt(d) then B
    bt_y: list[float] = dot(basis, y, transpose=True)
    scaled_z: list[float] = [bt_y[i] / math.sqrt(eigenvalues[i]) for i in range(n)]
    z: list[float] = dot(basis, scaled_z)

    # --- 3. path_sigma ---------------------------------------------------------
    ps_factor = math.sqrt(p.cs * (2 - p.cs) * p.mueff) / s
    new_path_sigma: list[float] = [
        (1 - p.cs) * state.path_sigma[i] + ps_factor * z[i] for i in range(n)
    ]

    # --- 4. hsig -------------------------------------------------------------------
    sum_ps2 = sum(v * v for v in new_path_sigma)
    denom = 1 - (1 - p.cs) ** (2 * evaluations / p.popsize)
    hsig_ratio = sum_ps2 / n / denom if denom != 0 else float("inf")
    hsig = 1.0 if hsig_ratio < 2 + 4 / (n + 1) else 0.0

    # --- 5. path_c -----------------------------------------------------------------
    pc_factor = math.sqrt(p.cc * (2 - p.cc) * p.mueff) / s
    new_path_c: list[float] = [
        (1 - p.cc) * state.path_c[i] + hsig * pc_factor * y[i] for i in range(n)
    ]

    # --- 6. covariance ---------------------------------------------------------------
    c1a = p.c1 * (1 - (1 - hsig) * p.cc * (2 - p.cc))
    decay = 1 - c1a - p.cmu

    old_cov = [list(row) for row in state.covariance]

    # rank-one: path_c outer product scaled by c1
    rank_one = [[p.c1 * new_path_c[i] * new_path_c[j] for j in range(n)] for i in range(n)]

    # rank-mu: weighted sum of d_k * d_k^T / s^2 where d_k = best_k_solution - old_mean
    ranked_solutions = ranked(solutions, fitnesses)
    mu = p.mu
    weights = p.weights

    rank_mu = [[0.0] * n for _ in range(n)]
    for k in range(mu):
        sol = ranked_solutions[k]
        d_k: list[float] = [float(sol[i]) - state.mean[i] for i in range(n)]
        wk_over_s2 = weights[k] / (s * s)
        for i in range(n):
            di = d_k[i]
            for j in range(i, n):
                rank_mu[i][j] += wk_over_s2 * di * d_k[j]

    # make symmetric and combine
    new_cov: list[list[float]] = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            val = decay * old_cov[i][j] + rank_one[i][j] + rank_mu[i][j]
            new_cov[i][j] = val

    # enforce exact symmetry (use the mean of C[i,j] and C[j,i])
    for i in range(n):
        for j in range(i + 1, n):
            avg = 0.5 * (new_cov[i][j] + new_cov[j][i])
            new_cov[i][j] = avg
            new_cov[j][i] = avg

    # --- 7. sigma ------------------------------------------------------------------
    sum_ps2_new = sum(v * v for v in new_path_sigma)
    exponent = min(1.0, p.cs / p.damps * (sum_ps2_new / n - 1) / 2)
    new_sigma = s * math.exp(exponent)

    # --- build the new state ---------------------------------------------------------
    return State(
        mean=tuple(new_mean_vec),
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in new_cov),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=evaluations,
    )
