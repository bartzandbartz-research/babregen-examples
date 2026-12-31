"""The state of a CMA-ES and its update from the points of one step."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from cmaregen.linalg import dot, eigh, eye
from cmaregen.parameters import StrategyParameters
from cmaregen.recombination import new_mean, ranked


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
    step_size = float(sigma)
    if not step_size > 0.0:
        raise ValueError("sigma must be positive")

    dimension = len(mean)
    return State(
        mean=mean,
        sigma=step_size,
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
        raise ValueError("parameters and state have different dimensions")
    if (
        len(solutions) != parameters.popsize
        or len(fitnesses) != parameters.popsize
    ):
        raise ValueError("the numbers of solutions and fitness values must fit popsize")
    if any(len(solution) != dimension for solution in solutions):
        raise ValueError("each solution must have one coordinate per dimension")

    old_mean = tuple(float(value) for value in state.mean)
    old_sigma = float(state.sigma)
    old_path_sigma = tuple(float(value) for value in state.path_sigma)
    old_path_c = tuple(float(value) for value in state.path_c)

    mean = tuple(
        float(value)
        for value in new_mean(solutions, fitnesses, parameters)
    )
    y = [mean[i] - old_mean[i] for i in range(dimension)]

    # Multiply by C**(-1/2), using columns of the eigenvector basis.
    eigenvalues, basis = eigh(state.covariance)
    projected = dot(basis, y, transpose=True)
    scaled = [
        projected[k] / math.sqrt(eigenvalues[k])
        for k in range(dimension)
    ]
    z = dot(basis, scaled)

    path_sigma_factor = (
        math.sqrt(parameters.cs * (2.0 - parameters.cs) * parameters.mueff)
        / old_sigma
    )
    new_path_sigma = tuple(
        (1.0 - parameters.cs) * old_path_sigma[i]
        + path_sigma_factor * z[i]
        for i in range(dimension)
    )

    evaluations = state.evaluations + parameters.popsize
    path_norm = sum(value * value for value in new_path_sigma)
    hsig_denominator = 1.0 - (1.0 - parameters.cs) ** (
        2.0 * evaluations / parameters.popsize
    )
    hsig = (
        1.0
        if path_norm / dimension / hsig_denominator
        < 2.0 + 4.0 / (dimension + 1)
        else 0.0
    )

    path_c_factor = (
        math.sqrt(parameters.cc * (2.0 - parameters.cc) * parameters.mueff)
        / old_sigma
    )
    new_path_c = tuple(
        (1.0 - parameters.cc) * old_path_c[i]
        + hsig * path_c_factor * y[i]
        for i in range(dimension)
    )

    ordered = ranked(solutions, fitnesses)
    best = ordered[:parameters.mu]
    displacements = [
        [float(point[i]) - old_mean[i] for i in range(dimension)]
        for point in best
    ]

    c1a = parameters.c1 * (
        1.0
        - (1.0 - hsig) * parameters.cc * (2.0 - parameters.cc)
    )
    old_covariance_factor = 1.0 - c1a - parameters.cmu
    sigma_squared = old_sigma ** 2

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
            value = (
                old_covariance_factor * state.covariance[i][j]
                + parameters.c1 * new_path_c[i] * new_path_c[j]
                + parameters.cmu * rank_mu / sigma_squared
            )
            row.append(float(value))
        covariance_rows.append(tuple(row))

    exponent = min(
        1.0,
        parameters.cs
        / parameters.damps
        * (path_norm / dimension - 1.0)
        / 2.0,
    )
    new_sigma = old_sigma * math.exp(exponent)

    return State(
        mean=mean,
        sigma=float(new_sigma),
        covariance=tuple(covariance_rows),
        path_sigma=new_path_sigma,
        path_c=new_path_c,
        evaluations=evaluations,
    )
