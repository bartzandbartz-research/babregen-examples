"""The state of a CMA-ES and its update from the points of one step."""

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
    if not (sigma > 0):
        raise ValueError(f"the step size must be positive, got {sigma}")

    n = len(start)
    identity = eye(n)
    return State(
        mean=tuple(float(x) for x in start),
        sigma=sigma,
        covariance=tuple(tuple(row) for row in identity),
        path_sigma=(0.0,) * n,
        path_c=(0.0,) * n,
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
    n = len(state.mean)

    # --- UPD-6: counts are checked where they enter ---------------------------
    if parameters.dimension != n:
        raise ValueError(
            f"the parameters have dimension {parameters.dimension}, "
            f"but the state has {n} coordinates"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )
    for k, solution in enumerate(solutions):
        if len(solution) != n:
            raise ValueError(
                f"solution {k} has {len(solution)} coordinates, expected {n}"
            )

    # --- 2. new mean and the move of the mean -------------------------------
    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_vec, list(state.mean))  # y_i = mean_new - m

    old_covariance = state.covariance
    s = state.sigma
    evaluations = state.evaluations + parameters.popsize

    # --- inverse square root of C via eigendecomposition --------------------
    eigenvalues, basis = eigh([list(row) for row in old_covariance])
    inv_sqrt_eig = [1.0 / math.sqrt(d) for d in eigenvalues]

    # z = C^{-1/2} * y  (in the eigenbasis)
    by = dot(basis, y)                        # B^T y
    z_eigen = [inv_sqrt_eig[i] * by[i] for i in range(n)]
    z = dot(basis, z_eigen, transpose=True)    # B (diag(1/sqrt(d)) (B^T y))

    # --- 3. evolution path of the step size --------------------------------
    cs_factor = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / s
    new_path_sigma = [
        (1 - parameters.cs) * old_ps + cs_factor * z[i]
        for i, old_ps in enumerate(state.path_sigma)
    ]

    # --- 4. hsig: is the path of the step size plausible? -------------------
    sum_sq_ps = sum(v * v for v in new_path_sigma)
    denom = 1 - (1 - parameters.cs) ** (2 * evaluations / parameters.popsize)
    if denom > 0 and sum_sq_ps / n / denom < 2 + 4 / (n + 1):
        hsig = 1.0
    else:
        hsig = 0.0

    # --- 5. evolution path of the covariance matrix --------------------------
    cc_factor = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / s
    new_path_c = [
        (1 - parameters.cc) * old_pc + hsig * cc_factor * y[i]
        for i, old_pc in enumerate(state.path_c)
    ]

    # --- 6. covariance matrix --------------------------------------------
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    scale_old = 1 - c1a - parameters.cmu
    s_sq = s * s

    new_covariance: list[list[float]] = []
    for i in range(n):
        row = [0.0] * n
        # scaled old covariance + rank-one update from path_c
        for j in range(n):
            val = scale_old * old_covariance[i][j] + parameters.c1 * new_path_c[i] * new_path_c[j]
            row[j] = val
        new_covariance.append(row)

    # Rank-mu update: sum over the mu best solutions.
    # d_k = x_{rank k} - m  (the old mean, not the new one).
    ranked_solutions = _ranked(solutions, fitnesses)
    for k in range(parameters.mu):
        wk = parameters.weights[k]
        d = minus(list(ranked_solutions[k]), list(state.mean))
        di0 = d[0] if n > 0 else 0.0
        for i in range(n):
            di = d[i]
            row_i = new_covariance[i]
            for j in range(n):
                row_i[j] += parameters.cmu * wk * di * d[j] / s_sq

    # --- 7. step size ---------------------------------------------------
    if denom > 0:
        exponent = min(1.0, parameters.cs / parameters.damps * (sum_sq_ps / n - 1) / 2)
    else:
        exponent = min(1.0, parameters.cs / parameters.damps * (sum_sq_ps / n - 1) / 2)
    new_sigma = s * math.exp(exponent)

    return State(
        mean=tuple(float(v) for v in new_mean_vec),
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in new_covariance),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=evaluations,
    )


def _ranked(
    solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]
) -> list[Sequence[float]]:
    """Return the solutions sorted by increasing fitness (best first).

    Args:
        solutions: The points of one step.
        fitnesses: The objective function value for each point, in the same order.

    Returns:
        list: A new list with the same solution objects, best first.

    Examples:
        ```{python}
        from cmaregen.update import _ranked
        print(_ranked([[0], [1], [2]], [3.0, 1.0, 2.0]))
        ```
    """
    paired = sorted(zip(solutions, fitnesses), key=lambda t: t[1])
    return [sol for sol, _ in paired]
