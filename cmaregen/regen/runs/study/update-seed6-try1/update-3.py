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
        raise ValueError("start must have at least one coordinate")
    sigma = float(sigma)
    if not sigma > 0:
        raise ValueError(f"sigma must be positive, got {sigma}")

    n = len(start)
    mean = tuple(float(value) for value in start)
    identity = eye(n)
    covariance = tuple(tuple(row) for row in identity)
    zeros = tuple(0.0 for _ in range(n))

    return State(
        mean=mean,
        sigma=sigma,
        covariance=covariance,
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

    if parameters.dimension != n:
        raise ValueError(
            f"parameters dimension {parameters.dimension} does not match "
            f"state mean length {n}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"number of solutions {len(solutions)} does not match "
            f"popsize {parameters.popsize}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"number of fitness values {len(fitnesses)} does not match "
            f"popsize {parameters.popsize}"
        )

    for sol in solutions:
        if len(sol) != n:
            raise ValueError(
                f"solution length {len(sol)} does not match dimension {n}"
            )

    # New mean via recombination (also validates solution lengths)
    new_mean_val = new_mean(solutions, fitnesses, parameters)
    evaluations = state.evaluations + parameters.popsize

    # y = new_mean - old_mean
    y = minus(new_mean_val, list(state.mean))

    # Eigendecomposition of C for the inverse square root.  Clamp tiny negative
    # eigenvalues (numerical noise) to avoid math domain errors on sqrt.
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    eigenvalues = [max(ev, 0.0) for ev in eigenvalues]

    # z = C^{-1/2} * y
    # C^{-1/2} = B * diag(1/sqrt(d)) * B^T
    bt_y = dot(basis, y, transpose=True)
    scaled_bt_y = [bt_y[i] / math.sqrt(eigenvalues[i]) for i in range(n)]
    z = dot(basis, scaled_bt_y)

    s = state.sigma
    p_cs = parameters.cs
    p_cc = parameters.cc
    mueff = parameters.mueff

    # Factor for path_sigma update: sqrt(cs*(2-cs)*mueff) / sigma
    cs_factor = math.sqrt(p_cs * (2 - p_cs) * mueff) / s

    # New path_sigma: (1 - cs) * old + factor * z
    new_path_sigma_list = [
        (1.0 - p_cs) * state.path_sigma[i] + cs_factor * z[i] for i in range(n)
    ]
    new_path_sigma = tuple(new_path_sigma_list)

    # hsig computation: uses the NEW path and NEW evaluations count
    sum_ps2 = sum(v * v for v in new_path_sigma_list)
    denominator = 1.0 - (1.0 - p_cs) ** (2.0 * evaluations / parameters.popsize)
    if denominator > 0:
        hsig_check = sum_ps2 / n / denominator
    else:
        hsig_check = float('inf')
    threshold = 2.0 + 4.0 / (n + 1.0)
    hsig = 1.0 if hsig_check < threshold else 0.0

    # Factor for path_c update: sqrt(cc*(2-cc)*mueff) / sigma
    cc_factor = math.sqrt(p_cc * (2 - p_cc) * mueff) / s

    # New path_c: (1 - cc) * old + hsig * factor * y
    new_path_c_list = [
        (1.0 - p_cc) * state.path_c[i] + hsig * cc_factor * y[i] for i in range(n)
    ]
    new_path_c = tuple(new_path_c_list)

    # Covariance update: compute the rank-mu contribution once, then build C
    c1a = parameters.c1 * (1.0 - (1.0 - hsig) * p_cc * (2.0 - p_cc))
    decay = 1.0 - c1a - parameters.cmu

    # Rank-mu term: sum over mu best solutions of weights[k] * d_k * d_k^T / s^2
    ranked_solutions = _ranked_for_update(solutions, fitnesses, parameters)
    rank_mu_sum = [[0.0] * n for _ in range(n)]
    for k in range(parameters.mu):
        sol_k = ranked_solutions[k]
        d_k = [float(sol_k[i]) - new_mean_val[i] for i in range(n)]
        w = parameters.weights[k] / (s * s)
        for i in range(n):
            di = d_k[i] * w
            for j in range(i, n):
                rank_mu_sum[i][j] += di * d_k[j]

    # Build the new covariance matrix (upper triangle first, then symmetrise)
    new_covariance_list: list[list[float]] = []
    for i in range(n):
        row = [0.0] * n
        for j in range(i, n):
            val = decay * state.covariance[i][j]
            val += parameters.c1 * new_path_c_list[i] * new_path_c_list[j]
            val += parameters.cmu * rank_mu_sum[i][j]
            row[j] = val
        for j in range(i):
            row[j] = 0.0  # placeholder, filled from upper triangle below
        new_covariance_list.append(row)

    # Fill lower triangle from upper triangle to ensure exact symmetry
    for i in range(n):
        for j in range(i + 1, n):
            new_covariance_list[j][i] = new_covariance_list[i][j]

    # Sigma update
    sigma_exponent = min(1.0, p_cs / parameters.damps * (sum_ps2 / n - 1.0) / 2.0)
    new_sigma = s * math.exp(sigma_exponent)

    covariance_tuples = tuple(tuple(row) for row in new_covariance_list)

    return State(
        mean=tuple(new_mean_val),
        sigma=new_sigma,
        covariance=covariance_tuples,
        path_sigma=new_path_sigma,
        path_c=new_path_c,
        evaluations=evaluations,
    )


def _ranked_for_update(
    solutions: Sequence[Sequence[float]],
    fitnesses: Sequence[float],
    parameters: StrategyParameters,
) -> list[Sequence[float]]:
    """Return the mu best solutions sorted by ascending fitness."""
    indexed = [(fitnesses[i], i) for i in range(len(solutions))]
    indexed.sort(key=lambda t: (t[0], t[1]))
    return [solutions[idx] for _, idx in indexed[: parameters.mu]]
