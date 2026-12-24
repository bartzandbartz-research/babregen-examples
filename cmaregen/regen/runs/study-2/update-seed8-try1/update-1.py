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
    if not sigma > 0:
        raise ValueError(f"sigma must be positive, got {sigma}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    covariance = tuple(tuple(row) for row in eye(dimension))
    paths = tuple(0.0 for _ in range(dimension))

    return State(
        mean=mean,
        sigma=float(sigma),
        covariance=covariance,
        path_sigma=paths,
        path_c=paths,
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

    if len(state.mean) != n:
        raise ValueError(
            f"parameters have dimension {n}, but the state has "
            f"{len(state.mean)} coordinates"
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
                f"solution {i} has {len(sol)} coordinates, expected {n}"
            )

    evaluations = state.evaluations + parameters.popsize
    old_mean = list(state.mean)
    s = state.sigma

    new_mean_list = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_list, old_mean)

    # Eigendecomposition of the covariance matrix for C**(-1/2)
    eigenvalues, basis = eigh([list(row) for row in state.covariance])

    # z = C**(-1/2) * y  via B @ diag(1/sqrt(d)) @ B^T @ y
    # First compute B^T @ y (a vector), then scale by 1/sqrt(d), then multiply by B.
    bt_y: list[float] = []
    for k in range(n):
        val = sum(basis[i][k] * float(y[i]) for i in range(n))
        bt_y.append(val)

    # Scale each component by 1/sqrt(eigenvalue), clamping tiny/negative values
    scaled_bt_y: list[float] = []
    for k in range(n):
        ev = eigenvalues[k]
        if ev > 0:
            inv_sqrt = 1.0 / math.sqrt(ev)
        else:
            inv_sqrt = 0.0
        scaled_bt_y.append(bt_y[k] * inv_sqrt)

    # Now multiply by basis matrix B to get z
    z: list[float] = []
    for i in range(n):
        val = sum(basis[i][k] * scaled_bt_y[k] for k in range(n))
        z.append(val)

    # Update path_sigma
    cs_factor = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / s
    new_path_sigma: list[float] = []
    for i in range(n):
        val = (1 - parameters.cs) * state.path_sigma[i] + cs_factor * z[i]
        new_path_sigma.append(val)

    # Compute hsig using the NEW path_sigma and NEW evaluations count
    sum_ps2 = sum(v * v for v in new_path_sigma)
    denom = 1.0 - (1.0 - parameters.cs) ** (2.0 * evaluations / parameters.popsize)
    if denom > 0:
        ratio = sum_ps2 / n / denom
    else:
        ratio = float("inf")

    hsig = 1.0 if ratio < 2.0 + 4.0 / (n + 1) else 0.0

    # Update path_c
    cc_factor = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / s
    new_path_c: list[float] = []
    for i in range(n):
        val = (1 - parameters.cc) * state.path_c[i] + hsig * cc_factor * float(y[i])
        new_path_c.append(val)

    # Update covariance matrix
    c1a = parameters.c1 * (1.0 - (1.0 - hsig) * parameters.cc * (2.0 - parameters.cc))
    coeff_old = 1.0 - c1a - parameters.cmu

    new_covariance: list[list[float]] = []
    for i in range(n):
        row: list[float] = []
        for j in range(n):
            val = coeff_old * state.covariance[i][j]
            # Rank-one update: c1 * path_c_i * path_c_j
            val += parameters.c1 * new_path_c[i] * new_path_c[j]
            row.append(val)
        new_covariance.append(row)

    # Rank-mu update: cmu * sum(weights[k] * d_k_i * d_k_j) / s**2
    ranked_solutions = _ranked_for_update(solutions, fitnesses, parameters.mu)
    for k in range(parameters.mu):
        sol = ranked_solutions[k]
        w = parameters.weights[k]
        # d_k = solution_k - old_mean (the mean BEFORE the step)
        for i in range(n):
            dk_i = float(sol[i]) - old_mean[i]
            for j in range(n):
                new_covariance[i][j] += (
                    parameters.cmu * w * dk_i * (float(sol[j]) - old_mean[j])
                    / (s * s)
                )

    # Convert to tuples of tuples
    covariance_tuple = tuple(tuple(row) for row in new_covariance)

    # Update sigma
    ps2_over_n = sum_ps2 / n
    exponent = parameters.cs / parameters.damps * (ps2_over_n - 1.0) / 2.0
    exponent = min(1.0, exponent)
    new_sigma = s * math.exp(exponent)

    mean_tuple = tuple(float(v) for v in new_mean_list)
    path_sigma_tuple = tuple(float(v) for v in new_path_sigma)
    path_c_tuple = tuple(float(v) for v in new_path_c)

    return State(
        mean=mean_tuple,
        sigma=new_sigma,
        covariance=covariance_tuple,
        path_sigma=path_sigma_tuple,
        path_c=path_c_tuple,
        evaluations=evaluations,
    )


def _ranked_for_update(
    solutions: Sequence[Sequence[float]],
    fitnesses: Sequence[float],
    mu: int,
) -> list[Sequence[float]]:
    """Return the `mu` best solutions (smallest fitness first), as a new list.

    Args:
        solutions: The points of one step.
        fitnesses: The objective value for each point, in the same order.
        mu: Number of best solutions to return.

    Returns:
        list: A new list with the `mu` best solutions.

    Examples:
        ```{python}
        from cmaregen.update import _ranked_for_update

        print(_ranked_for_update([[3], [1], [2]], [3.0, 1.0, 2.0], 2))
        ```
    """
    indexed = list(enumerate(fitnesses))
    indexed.sort(key=lambda pair: pair[1])
    return [solutions[idx] for idx, _ in indexed[:mu]]
