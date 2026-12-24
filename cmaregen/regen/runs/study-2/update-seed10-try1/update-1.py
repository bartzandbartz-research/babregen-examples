"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence, TypeAlias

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
    if len(start) == 0:
        raise ValueError("the start must have at least one coordinate")
    if not sigma > 0:
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    identity = [[1.0 if i == j else 0.0 for j in range(dimension)] for i in range(dimension)]
    zero = (0.0,) * dimension
    return State(
        mean=tuple(float(x) for x in start),
        sigma=float(sigma),
        covariance=tuple(tuple(row) for row in identity),
        path_sigma=zero,
        path_c=zero,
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
    dimension = len(state.mean)

    if parameters.dimension != dimension:
        raise ValueError(
            f"the parameters are for {parameters.dimension} coordinates but the state has "
            f"{dimension}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )
    for solution in solutions:
        if len(solution) != dimension:
            raise ValueError(
                f"each solution must have {dimension} coordinates, got {len(solution)}"
            )

    # 2. New mean and the difference y = new_mean - old_mean
    mean_list = new_mean(solutions, fitnesses, parameters)
    y = [mean_list[i] - state.mean[i] for i in range(dimension)]

    # 3. Evolution path of the step size: z = C^{-1/2} * y
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    sqrt_inv_eigenvalues = [1.0 / math.sqrt(ev) if ev > 0 else 0.0 for ev in eigenvalues]

    # z[i] = sum_j B[i][j] * (1/sqrt(lambda_j)) * y[j]
    z = []
    for i in range(dimension):
        s = 0.0
        for j in range(dimension):
            s += basis[i][j] * sqrt_inv_eigenvalues[j] * y[j]
        z.append(s)

    # Update path_sigma
    cs_factor = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / state.sigma
    new_path_sigma = [
        (1 - parameters.cs) * state.path_sigma[i] + cs_factor * z[i]
        for i in range(dimension)
    ]

    # 4. hsig: decide whether to use the path of the covariance matrix
    evaluations = state.evaluations + parameters.popsize
    sum_ps2 = sum(v * v for v in new_path_sigma)
    expected_len_sq = 1 - (1 - parameters.cs) ** (2 * evaluations / parameters.popsize)
    if expected_len_sq > 0:
        hsig_check = sum_ps2 / dimension / expected_len_sq < 2 + 4 / (dimension + 1)
    else:
        hsig_check = False
    hsig = 1.0 if hsig_check else 0.0

    # 5. Evolution path of the covariance matrix
    cc_factor = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / state.sigma
    new_path_c = [
        (1 - parameters.cc) * state.path_c[i] + hsig * cc_factor * y[i]
        for i in range(dimension)
    ]

    # 6. Covariance matrix update
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    old_cov = state.covariance
    new_cov: list[list[float]] = []
    for i in range(dimension):
        row = [0.0] * dimension
        # (1 - c1a - cmu) * C[i][j] + c1 * path_c[i] * path_c[j]
        factor_old = 1 - c1a - parameters.cmu
        for j in range(dimension):
            row[j] += factor_old * old_cov[i][j] + parameters.c1 * new_path_c[i] * new_path_c[j]
        # Rank-mu update: sum over mu best solutions of w_k * d_k_i * d_k_j / sigma^2
        ranked_solutions = ranked(solutions, fitnesses)
        for k in range(parameters.mu):
            sol = ranked_solutions[k]
            di = float(sol[i]) - mean_list[i]
            wk_dk_i = parameters.weights[k] * di
            for j in range(dimension):
                dj = float(sol[j]) - mean_list[j]
                row[j] += parameters.cmu * wk_dk_i * dj / (state.sigma ** 2)
        new_cov.append(row)

    # 7. Step size update
    sigma_factor = math.exp(min(1, parameters.cs / parameters.damps * (sum_ps2 / dimension - 1) / 2))
    new_sigma = state.sigma * sigma_factor

    return State(
        mean=tuple(mean_list),
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in new_cov),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=evaluations,
    )


# Re-export names from dependencies that are used internally
from cmaregen.linalg import eigh  # noqa: E402
from cmaregen.parameters import StrategyParameters, strategy_parameters  # noqa: E402
from cmaregen.recombination import new_mean, ranked  # noqa: E402
