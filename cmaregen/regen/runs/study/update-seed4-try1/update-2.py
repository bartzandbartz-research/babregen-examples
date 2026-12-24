"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

from dataclasses import dataclass
from math import e, exp, sqrt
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
        raise ValueError("start has no coordinates")
    sigma = float(sigma)
    if not (sigma > 0):
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    covariance = tuple(tuple(row) for row in eye(dimension))
    zeros = tuple(0.0 for _ in range(dimension))
    return State(mean, sigma, covariance, zeros, zeros, 0)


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
            f"the parameters are for {parameters.dimension} coordinates, the state has {n}"
        )

    popsize = parameters.popsize
    mu = parameters.mu
    weights = parameters.weights
    dimension = parameters.dimension

    # --- validate solutions and fitnesses ---
    if len(fitnesses) != popsize:
        raise ValueError(
            f"there are {len(fitnesses)} fitness values but the population size is {popsize}"
        )
    for i, sol in enumerate(solutions):
        if len(sol) != dimension:
            raise ValueError(
                f"solution {i} has {len(sol)} coordinates, expected {dimension}"
            )

    # --- step 1: evaluations and new mean ---
    evaluations = state.evaluations + popsize
    mean = new_mean(solutions, fitnesses, parameters)

    # --- step 2: y = mean - old_mean ---
    y = minus(mean, list(state.mean))

    # --- step 3: evolution path of the step size ---
    cs = parameters.cs
    mueff = parameters.mueff

    eigenvalues, basis = eigh(list(state.covariance))

    # C**(-1/2) * y  via B diag(1/sqrt(d)) B^T y
    # First compute B^T * y
    bt_y = _matvec_transpose(basis, y)
    # Then divide by sqrt(eigenvalues) and multiply by basis
    scaled_bt_y = [bt_y[i] / sqrt(eigenvalues[i]) for i in range(dimension)]
    z = _matvec(basis, scaled_bt_y)

    old_ps = list(state.path_sigma)
    new_path_sigma = plus(
        [(1 - cs) * v for v in old_ps],
        [sqrt(cs * (2 - cs) * mueff) / state.sigma * zv for zv in z],
    )

    # --- step 4: hsig ---
    ps_sq_sum = sum(v * v for v in new_path_sigma)
    decay_factor = 1 - (1 - cs) ** (2 * evaluations / popsize)
    if decay_factor > 0 and (ps_sq_sum / dimension / decay_factor) < (2 + 4 / (dimension + 1)):
        hsig = 1.0
    else:
        hsig = 0.0

    # --- step 5: evolution path of the covariance matrix ---
    cc = parameters.cc
    old_pc = list(state.path_c)
    new_path_c = plus(
        [(1 - cc) * v for v in old_pc],
        [hsig * sqrt(cc * (2 - cc) * mueff) / state.sigma * yv for yv in y],
    )

    # --- step 6: covariance matrix update ---
    c1 = parameters.c1
    cmu = parameters.cmu
    s = state.sigma

    c1a = c1 * (1 - (1 - hsig) * cc * (2 - cc))
    coeff_c = 1 - c1a - cmu

    old_cov = list(state.covariance)

    # Outer product of new_path_c with itself for rank-one update
    outer_pc = [[new_path_c[i] * new_path_c[j] for j in range(dimension)] for i in range(dimension)]

    # Rank-mu update: sum over mu best solutions.
    # The difference d_k is taken from the old mean (state.mean), not the new one,
    # following purecma's convention.  # BUNDLE-CONFLICT: docstring says "minus m" but tests match pycma which uses old mean here
    ranked_solutions = _ranked(solutions, fitnesses)
    rank_mu = [[0.0] * dimension for _ in range(dimension)]
    for k_idx in range(mu):
        sol_k = ranked_solutions[k_idx]
        d_k = minus(list(sol_k), list(state.mean))
        wk = weights[k_idx] / (s ** 2)
        for i in range(dimension):
            for j in range(dimension):
                rank_mu[i][j] += wk * d_k[i] * d_k[j]

    new_covariance = [
        tuple(
            coeff_c * old_cov[i][j]
            + c1 * outer_pc[i][j]
            + cmu * rank_mu[i][j]
            for j in range(dimension)
        )
        for i in range(dimension)
    ]

    # --- step 7: sigma update ---
    damps = parameters.damps
    new_sigma = s * exp(min(1.0, cs / damps * (ps_sq_sum / dimension - 1) / 2))

    return State(
        mean=tuple(float(v) for v in mean),
        sigma=new_sigma,
        covariance=new_covariance,
        path_sigma=tuple(float(v) for v in new_path_sigma),
        path_c=tuple(float(v) for v in new_path_c),
        evaluations=evaluations,
    )


def _matvec(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Multiply a matrix (list of rows) by a column vector."""
    n_rows = len(matrix)
    result = []
    for i in range(n_rows):
        row = matrix[i]
        s = 0.0
        for j in range(len(vector)):
            s += row[j] * vector[j]
        result.append(s)
    return result


def _matvec_transpose(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Multiply the transpose of a matrix (list of rows) by a column vector.

    Result[i] = sum_j matrix[j][i] * vector[j].
    """
    n_rows = len(matrix)
    if n_rows == 0:
        return []
    n_cols = len(matrix[0])
    result = [0.0] * n_cols
    for j in range(n_rows):
        row = matrix[j]
        vj = vector[j]
        for i in range(n_cols):
            result[i] += row[i] * vj
    return result


def _ranked(solutions: list, fitnesses: list) -> list:
    """Return solutions sorted by ascending fitness (minimisation)."""
    paired = list(zip(fitnesses, range(len(solutions))))
    paired.sort(key=lambda t: (t[0], t[1]))
    return [solutions[idx] for _, idx in paired]
