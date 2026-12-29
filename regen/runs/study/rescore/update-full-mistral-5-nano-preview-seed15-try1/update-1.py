"""The state of a CMA-ES and its update from the points of one step."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from cmaregen.linalg import eigh as _eigh
from cmaregen.parameters import StrategyParameters
from cmaregen.recombination import new_mean as _new_mean
from cmaregen.recombination import ranked as _ranked

__all__ = ["State", "initial_state", "tell"]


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
    mean = tuple(float(value) for value in start)
    if not mean:
        raise ValueError("start must contain at least one coordinate")
    sigma = float(sigma)
    if not sigma > 0.0:
        raise ValueError("sigma must be positive")

    dimension = len(mean)
    covariance = tuple(
        tuple(1.0 if i == j else 0.0 for j in range(dimension))
        for i in range(dimension)
    )
    zeros = (0.0,) * dimension
    return State(mean, sigma, covariance, zeros, zeros, 0)


def _inverse_root_times(
    matrix: Sequence[Sequence[float]], vector: Sequence[float]
) -> list[float]:
    """Return ``matrix**(-1/2) * vector`` for a symmetric positive definite matrix."""
    eigenvalues, basis = _eigh(matrix)
    dimension = len(vector)

    # Column k of basis is eigenvector k, so this is basis^T * vector.
    projected = [
        sum(vector[i] * basis[i][k] for i in range(dimension))
        for k in range(dimension)
    ]
    scaled = [
        projected[k] / math.sqrt(eigenvalues[k])
        for k in range(dimension)
    ]
    # Multiply by basis to obtain basis * diag(1/sqrt(d)) * basis^T * vector.
    return [
        sum(basis[i][k] * scaled[k] for k in range(dimension))
        for i in range(dimension)
    ]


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
    p = parameters
    dimension = len(state.mean)
    if p.dimension != dimension:
        raise ValueError("parameters and state have different dimensions")

    if len(solutions) != len(fitnesses):
        raise ValueError("solutions and fitnesses must have the same length")
    if len(solutions) != p.popsize:
        raise ValueError("the number of points does not fit popsize")
    for solution in solutions:
        if len(solution) != dimension:
            raise ValueError("a solution does not fit the state dimension")

    old_mean = state.mean
    old_sigma = state.sigma
    mean = tuple(float(value) for value in _new_mean(solutions, fitnesses, p))
    displacement = [mean[i] - old_mean[i] for i in range(dimension)]

    inverse_root_displacement = _inverse_root_times(
        state.covariance, displacement
    )
    sigma_path_factor = (
        math.sqrt(p.cs * (2.0 - p.cs) * p.mueff) / old_sigma
    )
    new_path_sigma = [
        (1.0 - p.cs) * state.path_sigma[i]
        + sigma_path_factor * inverse_root_displacement[i]
        for i in range(dimension)
    ]
    path_square = sum(value * value for value in new_path_sigma)

    evaluations = state.evaluations + p.popsize
    correction = 1.0 - (1.0 - p.cs) ** (
        2.0 * evaluations / p.popsize
    )
    hsig = (
        1.0
        if path_square / dimension / correction < 2.0 + 4.0 / (dimension + 1)
        else 0.0
    )

    covariance_path_factor = (
        math.sqrt(p.cc * (2.0 - p.cc) * p.mueff) / old_sigma
    )
    new_path_c = [
        (1.0 - p.cc) * state.path_c[i]
        + hsig * covariance_path_factor * displacement[i]
        for i in range(dimension)
    ]

    ordered = _ranked(solutions, fitnesses)
    rank_mu = [[0.0] * dimension for _ in range(dimension)]
    for k in range(p.mu):
        step = [ordered[k][i] - old_mean[i] for i in range(dimension)]
        weight = p.weights[k]
        # Fill both triangles with the same accumulated value, preserving symmetry.
        for i in range(dimension):
            for j in range(i, dimension):
                value = weight * step[i] * step[j]
                rank_mu[i][j] += value
                if i != j:
                    rank_mu[j][i] += value

    c1a = p.c1 * (
        1.0 - (1.0 - hsig) * p.cc * (2.0 - p.cc)
    )
    old_factor = 1.0 - c1a - p.cmu
    covariance = []
    for i in range(dimension):
        row = []
        for j in range(dimension):
            value = old_factor * state.covariance[i][j]
            value += p.c1 * new_path_c[i] * new_path_c[j]
            value += p.cmu * rank_mu[i][j] / (old_sigma ** 2)
            row.append(float(value))
        covariance.append(row)

    # Remove any last-bit asymmetry introduced by the order of multiplication.
    for i in range(dimension):
        for j in range(i + 1, dimension):
            value = (covariance[i][j] + covariance[j][i]) * 0.5
            covariance[i][j] = value
            covariance[j][i] = value

    sigma_exponent = min(
        1.0,
        p.cs / p.damps * (path_square / dimension - 1.0) / 2.0,
    )
    new_sigma = float(old_sigma * math.exp(sigma_exponent))

    return State(
        mean=mean,
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in covariance),
        path_sigma=tuple(float(value) for value in new_path_sigma),
        path_c=tuple(float(value) for value in new_path_c),
        evaluations=evaluations,
    )
