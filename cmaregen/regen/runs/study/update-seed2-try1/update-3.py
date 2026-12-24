"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from cmaregen.linalg import dot, eigh, minus, plus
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
    dimension = len(start)
    if dimension == 0:
        raise ValueError("the start has no coordinates")
    sigma_value = float(sigma)
    if not math.isfinite(sigma_value) or sigma_value <= 0.0:
        raise ValueError("sigma is not positive")

    mean = tuple(float(v) for v in start)
    covariance = _identity(dimension)
    zero = tuple(0.0 for _ in range(dimension))
    return State(mean, sigma_value, covariance, zero, zero, 0)


def tell(
    state: State,
    solutions: Sequence[Sequence[float]],
    fitnesses: Sequence[float],
    parameters: StrategyParameters,
) -> State:
    """Return the state after one step.

    With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
    old step size and ``C`` for the old covariance matrix, the new state is:

    1. ``evaluations``: the old number plus ``p.popsize``.
    2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
    3. ``path_sigma``: ``(1-p.cs)*path_sigma + sqrt(p.cs*(2-p.cs)*p.mueff)/s * z``, where
       ``z = C^{-1/2} * y``.
    4. hsig is 1 if the chi-squared test passes, else 0.
    5. ``path_c``: ``(1-p.cc)*path_c + hsig*sqrt(p.cc*(2-p.cc)*p.mueff)/s * y``.
    6. covariance updated with rank-one and rank-mu terms.
    7. ``sigma`` scaled by the exponential of the damped step-size change.

    Args:
        state: The state from which the solutions were sampled.
        solutions: The points of the step, ``p.popsize`` sequences of N numbers.
        fitnesses: The value of the objective function for each point, in the same order.
        parameters: The strategy parameters for N coordinates.

    Returns:
        State: The new state. `state` is not changed.

    Raises:
        ValueError: If dimensions or lengths do not fit.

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
    _check_inputs(parameters, dimension, solutions, fitnesses)

    # --- new mean ---
    mean_list = new_mean(solutions, fitnesses, parameters)
    y = minus(mean_list, list(state.mean))

    # --- eigen-decomposition of C and z = C^{-1/2} * y ---
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    z = _inverse_sqrt_apply(eigenvalues, basis, y)

    cs = float(parameters.cs)
    cc = float(parameters.cc)
    c1 = float(parameters.c1)
    cmu = float(parameters.cmu)
    mueff = float(parameters.mueff)
    popsize = int(parameters.popsize)
    mu = int(parameters.mu)
    sigma_old = float(state.sigma)

    evaluations_new = state.evaluations + popsize

    # --- evolution path for step size (step 3) ---
    cs_factor = math.sqrt(cs * (2.0 - cs) * mueff) / sigma_old
    new_path_sigma_list = plus(
        [(1.0 - cs) * v for v in state.path_sigma],
        [cs_factor * v for v in z],
    )

    # --- hsig (step 4) ---
    square_ps = sum(v * v for v in new_path_sigma_list)
    hsig = _compute_hsig(square_ps, dimension, evaluations_new, popsize, cs)

    # --- evolution path for covariance matrix (step 5) ---
    cc_factor = math.sqrt(cc * (2.0 - cc) * mueff) / sigma_old
    new_path_c_list = plus(
        [(1.0 - cc) * v for v in state.path_c],
        [hsig * cc_factor * v for v in y],
    )

    # --- covariance matrix update (step 6) ---
    c1a = c1 * (1.0 - (1.0 - hsig) * cc * (2.0 - cc))
    new_covariance = _update_covariance(
        [list(row) for row in state.covariance],
        new_path_c_list,
        solutions,
        mean_list,
        parameters,
        mu,
        cmu,
        c1a,
        sigma_old,
        fitnesses,
    )

    # --- step size update (step 7) ---
    sigma_new = sigma_old * math.exp(
        min(1.0, cs / float(parameters.damps) * (square_ps / dimension - 1.0) / 2.0)
    )

    return State(
        tuple(float(v) for v in mean_list),
        float(sigma_new),
        _to_tuple_matrix(new_covariance),
        tuple(float(v) for v in new_path_sigma_list),
        tuple(float(v) for v in new_path_c_list),
        evaluations_new,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _check_inputs(
    parameters: StrategyParameters,
    dimension: int,
    solutions: Sequence[Sequence[float]],
    fitnesses: Sequence[float],
) -> None:
    if len(parameters.weights) != parameters.mu:
        raise ValueError("weights length does not match mu")
    if parameters.dimension != dimension:
        raise ValueError(
            f"parameters expect {parameters.dimension} coordinates but state has {dimension}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )


def _identity(dimension: int) -> tuple[tuple[float, ...], ...]:
    return tuple(
        tuple(1.0 if i == j else 0.0 for j in range(dimension))
        for i in range(dimension)
    )


def _inverse_sqrt_apply(
    eigenvalues: Sequence[float],
    basis: Sequence[Sequence[float]],
    vector: Sequence[float],
) -> list[float]:
    """Return C^{-1/2} * vector using B diag(1/sqrt(d)) B^T."""
    scaled = [v / math.sqrt(ev) for v, ev in zip(vector, eigenvalues)]
    return dot(basis, scaled, transpose=True)


def _compute_hsig(
    square_path_sigma: float,
    dimension: int,
    evaluations: int,
    popsize: int,
    cs: float,
) -> float:
    if square_path_sigma == 0.0:
        return 0.0
    factor = 1.0 - (1.0 - cs) ** (2 * evaluations / popsize)
    if factor <= 0.0:
        return 0.0
    threshold = 2.0 + 4.0 / (dimension + 1.0)
    chi = square_path_sigma / dimension / factor
    return 1.0 if chi < threshold else 0.0


def _update_covariance(
    covariance: list[list[float]],
    path_c: Sequence[float],
    solutions: Sequence[Sequence[float]],
    mean: Sequence[float],
    parameters: StrategyParameters,
    mu: int,
    cmu: float,
    c1a: float,
    sigma_old: float,
    fitnesses: Sequence[float],
) -> list[list[float]]:
    """Return the new covariance matrix after one step."""
    dimension = len(mean)
    weights = parameters.weights

    # Rank solutions by fitness (ascending), take top mu.
    ranked_indices = sorted(range(len(fitnesses)), key=lambda k: fitnesses[k])
    top_mu_indices = ranked_indices[:mu]

    steps: list[list[float]] = [
        minus(list(solutions[idx]), list(mean)) for idx in top_mu_indices
    ]

    factor_old = 1.0 - c1a - cmu
    sigma_sq = sigma_old * sigma_old

    result: list[list[float]] = []
    for i in range(dimension):
        row: list[float] = []
        for j in range(dimension):
            val = factor_old * covariance[i][j]
            val += c1a * path_c[i] * path_c[j]
            rank_mu = sum(
                float(weights[k]) * steps[k][i] * steps[k][j] for k in range(mu)
            )
            val += cmu * rank_mu / sigma_sq
            row.append(val)
        result.append(row)

    return _symmetrize(result)


def _symmetrize(matrix: list[list[float]]) -> list[list[float]]:
    n = len(matrix)
    return [
        [0.5 * (float(matrix[i][j]) + float(matrix[j][i])) if i != j else float(matrix[i][j])
         for j in range(n)]
        for i in range(n)
    ]


def _to_tuple_matrix(rows: list[list[float]]) -> tuple[tuple[float, ...], ...]:
    return tuple(tuple(float(v) for v in row) for row in rows)
