"""The state of a CMA-ES and its update from the points of one step."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import exp, sqrt

from cmaregen.linalg import eigh, eye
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
    covariance = tuple(
        tuple(float(value) for value in row) for row in eye(dimension)
    )
    zeros = (0.0,) * dimension
    return State(
        mean=mean,
        sigma=step_size,
        covariance=covariance,
        path_sigma=zeros,
        path_c=zeros,
        evaluations=0,
    )


def _inverse_sqrt_product(
    matrix: Sequence[Sequence[float]], vector: Sequence[float]
) -> list[float]:
    """Return ``matrix**(-1/2) * vector`` using the eigenbasis of `matrix`."""
    eigenvalues, basis = eigh(matrix)
    dimension = len(vector)

    # Coordinates of vector in the eigenbasis: basis^T * vector.
    projected = [
        sum(basis[row][column] * vector[row] for row in range(dimension))
        for column in range(dimension)
    ]
    scaled = [
        value / sqrt(eigenvalues[column])
        for column, value in enumerate(projected)
    ]

    # Transform back: basis * diag(1 / sqrt(eigenvalues)) * basis^T * vector.
    return [
        sum(basis[row][column] * scaled[column] for column in range(dimension))
        for row in range(dimension)
    ]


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
    p = parameters
    dimension = len(state.mean)

    if p.dimension != dimension:
        raise ValueError("parameters.dimension does not fit the state mean")
    if len(solutions) != p.popsize or len(fitnesses) != p.popsize:
        raise ValueError("the numbers of solutions and fitness values must fit popsize")
    for solution in solutions:
        if len(solution) != dimension:
            raise ValueError("a solution does not have the state dimension")

    evaluations = state.evaluations + p.popsize
    mean_values = new_mean(solutions, fitnesses, p)
    ordered = ranked(solutions, fitnesses)

    # All updates in this step use the old mean, step size, and covariance.
    y = [mean_values[i] - state.mean[i] for i in range(dimension)]
    z = _inverse_sqrt_product(state.covariance, y)

    path_sigma_factor = sqrt(p.cs * (2.0 - p.cs) * p.mueff) / state.sigma
    path_sigma = [
        (1.0 - p.cs) * state.path_sigma[i] + path_sigma_factor * z[i]
        for i in range(dimension)
    ]
    path_sigma_square = sum(value * value for value in path_sigma)

    correction = 1.0 - (1.0 - p.cs) ** (
        2.0 * evaluations / p.popsize
    )
    hsig = int(
        path_sigma_square / dimension / correction
        < 2.0 + 4.0 / (dimension + 1)
    )

    path_c_factor = sqrt(p.cc * (2.0 - p.cc) * p.mueff) / state.sigma
    path_c = [
        (1.0 - p.cc) * state.path_c[i]
        + hsig * path_c_factor * y[i]
        for i in range(dimension)
    ]

    # Accumulate the unnormalised rank-mu sum; its division by sigma**2 is
    # applied when the covariance entry is formed.
    rank_mu = [[0.0] * dimension for _ in range(dimension)]
    for k in range(p.mu):
        d_k = [ordered[k][i] - state.mean[i] for i in range(dimension)]
        weight = p.weights[k]
        for i in range(dimension):
            for j in range(dimension):
                rank_mu[i][j] += weight * d_k[i] * d_k[j]

    c1a = p.c1 * (1.0 - (1.0 - hsig) * p.cc * (2.0 - p.cc))
    old_factor = 1.0 - c1a - p.cmu
    sigma_squared = state.sigma ** 2
    covariance = [[0.0] * dimension for _ in range(dimension)]
    for i in range(dimension):
        for j in range(dimension):
            value = old_factor * state.covariance[i][j]
            value += p.c1 * path_c[i] * path_c[j]
            value += p.cmu * rank_mu[i][j] / sigma_squared
            covariance[i][j] = float(value)

    # Remove possible last-bit asymmetry from the two multiplication orders.
    for i in range(dimension):
        for j in range(i + 1, dimension):
            average = (covariance[i][j] + covariance[j][i]) / 2.0
            covariance[i][j] = average
            covariance[j][i] = average

    exponent = min(
        1.0,
        p.cs / p.damps * (path_sigma_square / dimension - 1.0) / 2.0,
    )
    new_sigma = state.sigma * exp(exponent)

    return State(
        mean=tuple(float(value) for value in mean_values),
        sigma=float(new_sigma),
        covariance=tuple(tuple(row) for row in covariance),
        path_sigma=tuple(float(value) for value in path_sigma),
        path_c=tuple(float(value) for value in path_c),
        evaluations=evaluations,
    )
