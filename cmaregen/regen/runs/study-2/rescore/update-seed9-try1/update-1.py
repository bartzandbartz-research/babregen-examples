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
    dimension = len(start)
    if dimension == 0:
        raise ValueError("start is empty")
    if not (sigma > 0):
        raise ValueError(f"sigma must be positive, got {sigma!r}")

    mean = tuple(float(value) for value in start)
    covariance = tuple(
        tuple(1.0 if i == j else 0.0 for j in range(dimension))
        for i in range(dimension)
    )
    zero_path = tuple([0.0] * dimension)

    return State(
        mean=mean,
        sigma=float(sigma),
        covariance=covariance,
        path_sigma=zero_path,
        path_c=zero_path,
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
    n = parameters.dimension

    # Validate shapes before any arithmetic so that the errors are raised consistently.
    if len(state.mean) != n:
        raise ValueError(
            f"state has dimension {len(state.mean)} but parameters require {n}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )
    for i, sol in enumerate(solutions):
        if len(sol) != n:
            raise ValueError(
                f"solution {i} has length {len(sol)}, expected {n}"
            )

    # 1. evaluations and 2. new mean ----------------------------------------
    evals = state.evaluations + parameters.popsize
    new_mean_vec = new_mean(solutions, fitnesses, parameters)

    # y = new_mean - old_mean -------------------------------------------------
    y = minus(new_mean_vec, list(state.mean))

    s = state.sigma  # old step size

    # Eigendecomposition of C for the inverse square root --------------------
    cov_matrix: Matrix = [list(row) for row in state.covariance]
    eigenvalues, basis = eigh(cov_matrix)

    # z = C**(-1/2) * y   via  B * diag(1/sqrt(d)) * B^T * y
    # Step-by-step: first compute B^T * y, scale by 1/sqrt(d), then multiply by B.
    bt_y = _matvec_transpose(basis, y)
    scaled_bt_y = [bt_y[i] / math.sqrt(eigenvalues[i]) for i in range(n)]
    z = _matvec(basis, scaled_bt_y)

    # 3. evolution path of the step size ------------------------------------
    cs_factor = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / s
    new_path_sigma: list[float] = []
    for i in range(n):
        val = ((1 - parameters.cs) * state.path_sigma[i] + cs_factor * z[i])
        new_path_sigma.append(val)

    # 4. hsig ------------------------------------------------------------------
    path_sq_sum = sum(v * v for v in new_path_sigma)
    denom = 1 - (1 - parameters.cs) ** (2 * evals / parameters.popsize)
    ratio = path_sq_sum / n / denom if denom != 0 else float("inf")
    hsig = 1.0 if ratio < 2 + 4 / (n + 1) else 0.0

    # 5. evolution path of the covariance matrix ---------------------------------
    cc_factor = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / s
    new_path_c: list[float] = []
    for i in range(n):
        val = ((1 - parameters.cc) * state.path_c[i] + hsig * cc_factor * y[i])
        new_path_c.append(val)

    # 6. covariance matrix ---------------------------------------------------------
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    decay = 1 - c1a - parameters.cmu

    # Rank-mu term: weighted sum of outer products of best solutions minus old mean.
    ranked_solutions = ranked(solutions, fitnesses)
    mu = parameters.mu
    weights = parameters.weights

    new_cov: Matrix = [[0.0] * n for _ in range(n)]

    # (1 - c1a - cmu) * C  +  c1 * path_c * path_c^T  +  cmu/s^2 * sum(w_k * d_k * d_k^T)
    inv_s_sq = 1.0 / (s * s)

    for i in range(n):
        pi = new_path_c[i]
        yi_scaled = y[i]
        for j in range(n):
            val = decay * cov_matrix[i][j]
            val += parameters.c1 * pi * new_path_c[j]
            # rank-mu contribution
            mu_sum = 0.0
            for k in range(mu):
                sol_k = ranked_solutions[k]
                di = float(sol_k[i]) - state.mean[i]
                dj = float(sol_k[j]) - state.mean[j]
                mu_sum += weights[k] * di * dj
            val += parameters.cmu * mu_sum * inv_s_sq
            new_cov[i][j] = val

    # 7. step size ------------------------------------------------------------------
    sigma_exponent = min(1.0, parameters.cs / parameters.damps * (path_sq_sum / n - 1) / 2)
    new_sigma = s * math.exp(sigma_exponent)

    return State(
        mean=tuple(new_mean_vec),
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in new_cov),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=evals,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _matvec(matrix: Matrix, vector: Sequence[float]) -> list[float]:
    """Return the product of a matrix (list of rows) with a column vector."""
    n_rows = len(matrix)
    result = []
    for i in range(n_rows):
        row = matrix[i]
        val = 0.0
        for j, v in enumerate(vector):
            val += row[j] * v
        result.append(val)
    return result


def _matvec_transpose(matrix: Matrix, vector: Sequence[float]) -> list[float]:
    """Return B^T * vector where matrix is stored as rows (B[i][j])."""
    n_rows = len(matrix)
    if n_rows == 0:
        return []
    n_cols = len(matrix[0])
    result = [0.0] * n_cols
    for i in range(n_rows):
        row = matrix[i]
        vi = vector[i]
        for j in range(n_cols):
            result[j] += row[j] * vi
    return result


# ---------------------------------------------------------------------------
# Imports used inside tell -- these come from the allowed dependencies.
# We re-import here at module level so the names are available in the function scope.
# ---------------------------------------------------------------------------
from cmaregen.linalg import eigh, minus  # noqa: E402 – after helper definitions above is fine; they are used by name inside tell.
from cmaregen.parameters import StrategyParameters  # noqa: E402
from cmaregen.recombination import new_mean, ranked  # noqa: E402
