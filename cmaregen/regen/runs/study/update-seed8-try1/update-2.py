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
        raise ValueError("the start has no coordinates")
    sigma = float(sigma)
    if not (sigma > 0):
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    return State(
        mean=tuple(float(value) for value in start),
        sigma=sigma,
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
        ```
    """
    dimension = len(state.mean)
    if parameters.dimension != dimension:
        raise ValueError(
            f"the parameters are made for {parameters.dimension} coordinates, "
            f"but the state has {dimension}"
        )

    popsize = parameters.popsize
    mu = parameters.mu
    if len(solutions) != popsize:
        raise ValueError(
            f"expected {popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != popsize:
        raise ValueError(
            f"expected {popsize} fitness values, got {len(fitnesses)}"
        )
    for index, solution in enumerate(solutions):
        if len(solution) != dimension:
            raise ValueError(
                f"solution {index} has {len(solution)} coordinates, expected {dimension}"
            )

    # --- new mean and move of the mean ----------------------------------------
    new_mean_vec = [float(v) for v in new_mean(solutions, fitnesses, parameters)]
    y = [float(v) for v in minus(new_mean_vec, state.mean)]

    sigma = state.sigma
    evaluations = state.evaluations + popsize

    # --- eigenvalue decomposition of the old covariance matrix ------------------
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    inv_sqrt_eigenvalues = [1.0 / math.sqrt(ev) for ev in eigenvalues]

    # C**(-1/2) * y  ==  B * diag(1/sqrt(d)) * B^T * y
    bt_y = [sum(basis[i][k] * y[i] for i in range(dimension)) for k in range(dimension)]
    z = [
        sum(basis[i][k] * inv_sqrt_eigenvalues[k] * bt_y[k] for k in range(dimension))
        for i in range(dimension)
    ]

    # --- evolution path of the step size --------------------------------------
    cs = parameters.cs
    factor_sigma = math.sqrt(cs * (2.0 - cs) * parameters.mueff) / sigma
    new_path_sigma = [
        (1.0 - cs) * state.path_sigma[i] + factor_sigma * z[i]
        for i in range(dimension)
    ]

    # --- hsig ----------------------------------------------------------------
    sum_psq = sum(v * v for v in new_path_sigma)
    denominator = 1.0 - (1.0 - cs) ** (2.0 * evaluations / popsize)
    if denominator > 0:
        hsig_value = sum_psq / dimension / denominator < 2.0 + 4.0 / (dimension + 1.0)
    else:
        hsig_value = True

    # --- evolution path of the covariance matrix --------------------------------
    cc = parameters.cc
    factor_c = math.sqrt(cc * (2.0 - cc) * parameters.mueff) / sigma
    if hsig_value:
        new_path_c = [
            (1.0 - cc) * state.path_c[i] + factor_c * y[i]
            for i in range(dimension)
        ]
    else:
        new_path_c = [(1.0 - cc) * v for v in state.path_c]

    # --- covariance matrix update ------------------------------------------------
    c1a = parameters.c1 * (
        1.0 - (1.0 - int(hsig_value)) * cc * (2.0 - cc)
    )
    cmu = parameters.cmu
    weights = parameters.weights

    # rank-mu term: sum_k w_k * d_k * d_k^T / sigma**2
    # where d_k is the k-th best solution minus the new mean
    ranked_solutions = [list(s) for s in _ranked(solutions, fitnesses)]
    rank_mu_term = [[0.0] * dimension for _ in range(dimension)]
    inv_sigma_sq = 1.0 / (sigma * sigma)

    # The purecma implementation accumulates the whole rank-mu term as a single sum of
    # outer products and divides by sigma**2 once, which avoids an intermediate rounding
    # per element. We do the same: accumulate w_k * d_k[i] * d_k[j], divide at the end.
    for k in range(mu):
        w_k = weights[k]
        d_k = [float(v) for v in minus(ranked_solutions[k], new_mean_vec)]
        for i in range(dimension):
            di = d_k[i]
            row_i = rank_mu_term[i]
            if i == 0:
                # first iteration: accumulate all j >= 0 (full symmetry)
                for j in range(dimension):
                    row_i[j] += w_k * di * d_k[j]
            else:
                # fill only the upper triangle; mirror below after the loop
                for j in range(i, dimension):
                    row_i[j] += w_k * di * d_k[j]

    # Mirror the lower triangle from the upper one (for i > 0 rows) and scale by inv_sigma_sq.
    # After the accumulation above, rank_mu_term[i][j] for j >= i holds the raw sum;
    # we need to set [j][i] = [i][j] for all pairs, then multiply every entry by inv_sigma_sq.
    if dimension > 1:
        for i in range(dimension):
            for j in range(i + 1, dimension):
                rank_mu_term[j][i] += rank_mu_term[i][j]

    # --- assemble new covariance matrix -----------------------------------------
    old_covariance = state.covariance
    coefficient_c = 1.0 - c1a - cmu
    new_covariance_list: list[list[float]] = []
    for i in range(dimension):
        row = [0.0] * dimension
        for j in range(dimension):
            val = coefficient_c * old_covariance[i][j]
            val += parameters.c1 * new_path_c[i] * new_path_c[j]
            val += cmu * rank_mu_term[i][j] * inv_sigma_sq
            row[j] = val
        new_covariance_list.append(row)

    # --- step size update -----------------------------------------------------
    new_sigma = sigma * math.exp(
        min(1.0, cs / parameters.damps * (sum_psq / dimension - 1.0) / 2.0)
    )

    return State(
        mean=tuple(new_mean_vec),
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in new_covariance_list),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=evaluations,
    )


def _ranked(
    solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]
) -> list[list[float]]:
    """Return the solutions sorted by ascending fitness (minimisation).

    Args:
        solutions: The points of one step.
        fitnesses: The objective value for each point, in the same order.

    Returns:
        list: Solutions sorted best-first as lists.
    """
    paired = sorted(zip(fitnesses, solutions), key=lambda pair: pair[0])
    return [list(s) for _, s in paired]
