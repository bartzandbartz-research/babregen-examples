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
    sigma_value = float(sigma)
    if not (sigma_value > 0.0):
        raise ValueError(f"the step size must be positive, got {sigma!r}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    zero = tuple(0.0 for _ in range(dimension))
    covariance = tuple(tuple(row) for row in eye(dimension))
    return State(mean=mean, sigma=sigma_value, covariance=covariance, path_sigma=zero, path_c=zero, evaluations=0)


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
    _check_fit(dimension, solutions, fitnesses, parameters)

    old_mean = [float(value) for value in state.mean]
    sigma = float(state.sigma)
    evaluations = state.evaluations + parameters.popsize

    new_mean_value = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_value, old_mean)

    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    inverse_sqrt_diagonal = [1.0 / math.sqrt(value) for value in eigenvalues]

    # C**(-1/2) * y  ==  B * diag(1/sqrt(d)) * B^T * y
    z = _apply_basis(basis, inverse_sqrt_diagonal, dot(basis, y, transpose=True), transpose_first=False)

    cs_factor = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / sigma
    path_sigma = [
        (1.0 - parameters.cs) * old + cs_factor * value
        for old, value in zip(state.path_sigma, z)
    ]

    hsig = 1 if _hsig(path_sigma, dimension, evaluations, parameters) else 0

    cc_factor = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / sigma
    path_c = [
        (1.0 - parameters.cc) * old + hsig * cc_factor * value
        for old, value in zip(state.path_c, y)
    ]

    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))

    ranked_solutions = _ranked_best(solutions, fitnesses, parameters)
    rank_mu_term = _rank_mu_covariance(ranked_solutions, old_mean, dimension, sigma, parameters)

    covariance = []
    for i in range(dimension):
        row = [0.0] * dimension
        path_c_i = path_c[i]
        rank_mu_row = rank_mu_term[i]
        for j in range(dimension):
            value = (1 - c1a - parameters.cmu) * state.covariance[i][j]
            value += parameters.c1 * path_c_i * path_c[j]
            value += parameters.cmu * rank_mu_row[j] / (sigma * sigma)
            row[j] = value
        covariance.append(tuple(row))

    new_sigma = sigma * math.exp(min(1.0, parameters.cs / parameters.damps * (_sum_of_squares(path_sigma) / dimension - 1) / 2))

    return State(
        mean=tuple(float(value) for value in new_mean_value),
        sigma=float(new_sigma),
        covariance=tuple(covariance),
        path_sigma=tuple(float(value) for value in path_sigma),
        path_c=tuple(float(value) for value in path_c),
        evaluations=evaluations,
    )


def _check_fit(dimension: int, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> None:
    if parameters.dimension != dimension:
        raise ValueError(f"parameters expect {parameters.dimension} coordinates but the state has {dimension}")
    if len(solutions) != parameters.popsize:
        raise ValueError(f"expected {parameters.popsize} solutions, got {len(solutions)}")
    if len(fitnesses) != parameters.popsize:
        raise ValueError(f"expected {parameters.popsize} fitness values, got {len(fitnesses)}")
    for k, sol in enumerate(solutions):
        if len(sol) != dimension:
            raise ValueError(f"solution {k} has {len(sol)} coordinates but the state expects {dimension}")


def _ranked_best(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> list[list[float]]:
    from cmaregen.recombination import ranked as _ranked_fn
    all_ranked = _ranked_fn(solutions, fitnesses)
    return [[float(v) for v in sol] for sol in all_ranked[:parameters.mu]]


def _apply_basis(basis: list[list[float]], diagonal: Sequence[float], vector: Sequence[float], transpose_first: bool=False) -> list[float]:
    """Multiply ``basis * diag(diagonal) * vector`` (with an optional transposed basis)."""
    n = len(vector)
    if transpose_first:
        # B^T * v : the sum over rows i of basis[i][j] * v[i]
        result = [0.0] * n
        for j in range(n):
            s = 0.0
            for i in range(n):
                s += basis[i][j] * vector[i]
            result[j] = s
        return result
    else:
        # B * (diagonal * v) : the sum over columns j of basis[i][j] * diagonal[j] * v[j]
        result = [0.0] * n
        for i in range(n):
            s = 0.0
            bi = basis[i]
            for j in range(n):
                s += bi[j] * diagonal[j] * vector[j]
            result[i] = s
        return result


def _sum_of_squares(v: Sequence[float]) -> float:
    return sum(x * x for x in v)


def _hsig(path_sigma: list[float], dimension: int, evaluations: int, parameters: StrategyParameters) -> bool:
    ssq = _sum_of_squares(path_sigma) / dimension
    denominator = 1 - (1 - parameters.cs) ** (2 * evaluations / parameters.popsize)
    if denominator <= 0:
        return False
    threshold = 2 + 4 / (dimension + 1)
    return ssq / denominator < threshold


def _rank_mu_covariance(ranked_solutions: list[list[float]], old_mean: list[float], dimension: int, sigma: float, parameters: StrategyParameters) -> list[list[float]]:
    result = [[0.0] * dimension for _ in range(dimension)]
    s2 = sigma * sigma
    for k in range(parameters.mu):
        w = parameters.weights[k]
        sol = ranked_solutions[k]
        d = [sol[i] - old_mean[i] for i in range(dimension)]
        for i in range(dimension):
            di = d[i]
            row = result[i]
            for j in range(dimension):
                row[j] += w * di * d[j]
    return result
