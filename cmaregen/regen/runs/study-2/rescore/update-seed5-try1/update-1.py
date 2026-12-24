"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from cmaregen.linalg import eigh, minus
from cmaregen.parameters import StrategyParameters
from cmaregen.recombination import new_mean, ranked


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
        raise ValueError("the start has no coordinates")
    if not sigma > 0:
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    mean = tuple(float(v) for v in start)
    covariance = tuple(
        tuple(1.0 if i == j else 0.0 for j in range(dimension))
        for i in range(dimension)
    )
    return State(
        mean=mean,
        sigma=float(sigma),
        covariance=covariance,
        path_sigma=tuple(0.0 for _ in range(dimension)),
        path_c=tuple(0.0 for _ in range(dimension)),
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
        print(state.evaluations)
        # 4
        ```
    """
    n = parameters.dimension

    if len(state.mean) != n:
        raise ValueError(
            f"the state has {len(state.mean)} coordinates but the "
            f"parameters are for dimension {n}"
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
                f"solution {idx} has {len(sol)} coordinates but the "
                f"dimension is {n}"
            )

    # 1. evaluations
    new_evaluations = state.evaluations + parameters.popsize

    # 2. mean and y = new_mean - old_mean
    mean_list = new_mean(solutions, fitnesses, parameters)
    mean_tuple = tuple(float(v) for v in mean_list)
    y: list[float] = minus(mean_list, state.mean)

    s = state.sigma

    # 3. evolution path of the step size with C^{-1/2} * y
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    factor_sp = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / s

    # z = C^{-1/2} * y  where  C^{-1/2} = B diag(1/sqrt(d)) B^T
    zy: list[float] = [0.0] * n
    for k in range(n):
        bk_dot_y = sum(basis[i][k] * y[i] for i in range(n))
        scaled = bk_dot_y / math.sqrt(eigenvalues[k])
        for i in range(n):
            zy[i] += basis[i][k] * scaled

    new_path_sigma: list[float] = [
        (1.0 - parameters.cs) * state.path_sigma[i] + factor_sp * zy[i]
        for i in range(n)
    ]

    # 4. hsig
    path_sq_sum = sum(v * v for v in new_path_sigma)
    denom = 1.0 - (1.0 - parameters.cs) ** (2.0 * new_evaluations / parameters.popsize)
    ratio = path_sq_sum / n / denom if denom > 0 else float("inf")
    hsig_val: float = 1.0 if ratio < 2.0 + 4.0 / (n + 1.0) else 0.0

    # 5. evolution path of the covariance matrix
    factor_cp = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / s
    new_path_c: list[float] = [
        (1.0 - parameters.cc) * state.path_c[i] + hsig_val * factor_cp * y[i]
        for i in range(n)
    ]

    # 6. covariance matrix update
    c1a = parameters.c1 * (1.0 - (1.0 - hsig_val) * parameters.cc * (2.0 - parameters.cc))
    scaling_old = 1.0 - c1a - parameters.cmu

    new_cov: list[list[float]] = []
    for i in range(n):
        row: list[float] = [0.0] * n
        for j in range(n):
            val = scaling_old * state.covariance[i][j]
            val += parameters.c1 * new_path_c[i] * new_path_c[j]
            row[j] = val
        new_cov.append(row)

    # rank-mu update: cmu * sum_k(w[k] * d_k_i * d_k_j) / s^2
    sorted_solutions = ranked(solutions, fitnesses)
    mu = parameters.mu
    s_sq = s * s
    for k in range(mu):
        w = parameters.weights[k]
        sol = sorted_solutions[k]
        # d_k = solution of rank k minus old mean (the mean before the step)
        dk: list[float] = [float(sol[i]) - float(state.mean[i]) for i in range(n)]
        for i in range(n):
            di = dk[i]
            if di == 0.0:
                continue
            row_i = new_cov[i]
            for j in range(n):
                row_i[j] += parameters.cmu * w * di * dk[j] / s_sq

    # 7. sigma update
    exponent = min(1.0, parameters.cs / parameters.damps * (path_sq_sum / n - 1.0) / 2.0)
    new_sigma = s * math.exp(exponent)

    return State(
        mean=mean_tuple,
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in new_cov),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=new_evaluations,
    )
