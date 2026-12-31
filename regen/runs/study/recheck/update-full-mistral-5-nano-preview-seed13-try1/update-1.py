"""The state of a CMA-ES and its update from the points of one step."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from cmaregen.linalg import dot as _dot
from cmaregen.linalg import eigh as _eigh
from cmaregen.linalg import eye as _eye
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
    values = tuple(float(value) for value in start)
    if not values:
        raise ValueError("start must contain at least one coordinate")

    step_size = float(sigma)
    if not step_size > 0.0:
        raise ValueError("sigma must be positive")

    dimension = len(values)
    identity = _eye(dimension)
    return State(
        mean=values,
        sigma=step_size,
        covariance=tuple(
            tuple(float(value) for value in row) for row in identity
        ),
        path_sigma=(0.0,) * dimension,
        path_c=(0.0,) * dimension,
        evaluations=0,
    )


def _inverse_root_product(
    covariance: Sequence[Sequence[float]], vector: Sequence[float]
) -> list[float]:
    """Return ``C**(-1/2) * vector`` using the eigendecomposition of `covariance`."""
    eigenvalues, basis = _eigh(covariance)
    projected = _dot(basis, vector, transpose=True)
    scaled = [
        projected[k] / math.sqrt(eigenvalues[k])
        for k in range(len(vector))
    ]
    return _dot(basis, scaled)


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
    dimension = parameters.dimension
    if len(state.mean) != dimension:
        raise ValueError("parameters.dimension does not fit the state mean")

    if (
        len(solutions) != parameters.popsize
        or len(fitnesses) != parameters.popsize
    ):
        raise ValueError("solutions and fitnesses must both have popsize entries")
    for solution in solutions:
        if len(solution) != dimension:
            raise ValueError("a solution does not have parameters.dimension coordinates")

    mean = _new_mean(solutions, fitnesses, parameters)
    old_mean = state.mean
    old_sigma = float(state.sigma)
    y = [mean[i] - old_mean[i] for i in range(dimension)]

    z = _inverse_root_product(state.covariance, y)
    new_evaluations = state.evaluations + parameters.popsize

    path_sigma_scale = math.sqrt(
        parameters.cs * (2 - parameters.cs) * parameters.mueff
    ) / old_sigma
    new_path_sigma = [
        (1.0 - parameters.cs) * state.path_sigma[i]
        + path_sigma_scale * z[i]
        for i in range(dimension)
    ]

    path_length_squared = sum(value * value for value in new_path_sigma)
    hsig_denominator = 1.0 - (1.0 - parameters.cs) ** (
        2 * new_evaluations / parameters.popsize
    )
    hsig = (
        path_length_squared / dimension / hsig_denominator
        < 2.0 + 4.0 / (dimension + 1)
    )

    path_c_scale = math.sqrt(
        parameters.cc * (2 - parameters.cc) * parameters.mueff
    ) / old_sigma
    new_path_c = [
        (1.0 - parameters.cc) * state.path_c[i]
        + (path_c_scale * y[i] if hsig else 0.0)
        for i in range(dimension)
    ]

    ordered = _ranked(solutions, fitnesses)
    displacements = [
        [ordered[k][i] - old_mean[i] for i in range(dimension)]
        for k in range(parameters.mu)
    ]

    c1a = parameters.c1 * (
        1.0
        - (1.0 - int(hsig)) * parameters.cc * (2.0 - parameters.cc)
    )
    old_c_factor = 1.0 - c1a - parameters.cmu
    sigma_squared = old_sigma * old_sigma

    covariance_rows = []
    for i in range(dimension):
        row = []
        for j in range(dimension):
            rank_mu = 0.0
            for k in range(parameters.mu):
                rank_mu += (
                    parameters.weights[k]
                    * displacements[k][i]
                    * displacements[k][j]
                )

            value = old_c_factor * state.covariance[i][j]
            value += parameters.c1 * new_path_c[i] * new_path_c[j]
            value += parameters.cmu * rank_mu / sigma_squared
            row.append(value)
        covariance_rows.append(tuple(row))

    sigma_exponent = min(
        1.0,
        parameters.cs / parameters.damps
        * (path_length_squared / dimension - 1.0)
        / 2.0,
    )
    new_sigma = old_sigma * math.exp(sigma_exponent)

    return State(
        mean=tuple(float(value) for value in mean),
        sigma=float(new_sigma),
        covariance=tuple(covariance_rows),
        path_sigma=tuple(float(value) for value in new_path_sigma),
        path_c=tuple(float(value) for value in new_path_c),
        evaluations=new_evaluations,
    )
