"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from math import exp, sqrt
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
        raise ValueError("the start has no coordinates")
    sigma = float(sigma)
    if not (sigma > 0):
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    covariance = tuple(tuple(row) for row in eye(dimension))
    zeros = tuple(0.0 for _ in range(dimension))

    return State(
        mean=mean,
        sigma=sigma,
        covariance=covariance,
        path_sigma=zeros,
        path_c=zeros,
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
        raise ValueError(
            f"the parameters are for {parameters.dimension} coordinates, "
            f"the state has {dimension}"
        )
    popsize = parameters.popsize
    mu = parameters.mu
    if len(solutions) != popsize:
        raise ValueError(f"expected {popsize} solutions, got {len(solutions)}")
    if len(fitnesses) != popsize:
        raise ValueError(
            f"expected {popsize} fitness values, got {len(fitnesses)}"
        )

    new_mean_value = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_value, list(state.mean))

    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    inverse_root_basis = [
        [column / sqrt(eigenvalue) for column in column_values]
        for eigenvalue, column_values in zip(eigenvalues, basis)
    ]
    z = dot(basis, dot(inverse_root_basis, y, transpose=True))

    cs_factor = sqrt(parameters.cs * (2.0 - parameters.cs) * parameters.mueff) / state.sigma
    path_sigma = [
        (1.0 - parameters.cs) * old + cs_factor * moved
        for old, moved in zip(state.path_sigma, z)
    ]

    evaluations = state.evaluations + popsize
    squared_path = sum(value * value for value in path_sigma) / dimension
    denominator = 1.0 - (1.0 - parameters.cs) ** (2 * evaluations / popsize)
    hsig = 1.0 if squared_path / denominator < 2.0 + 4.0 / (dimension + 1) else 0.0

    cc_factor = sqrt(parameters.cc * (2.0 - parameters.cc) * parameters.mueff) / state.sigma
    path_c = [
        (1.0 - parameters.cc) * old + hsig * cc_factor * moved
        for old, moved in zip(state.path_c, y)
    ]

    c1a = parameters.c1 * (1.0 - (1.0 - hsig) * parameters.cc * (2.0 - parameters.cc))
    best = sorted(zip(solutions, fitnesses), key=lambda pair: pair[1])[:mu]
    covariance = [
        [(1.0 - c1a - parameters.cmu) * state.covariance[i][j] for j in range(dimension)]
        for i in range(dimension)
    ]

    old_mean = state.mean
    sigma_squared = state.sigma ** 2
    for weight, solution in zip(parameters.weights, best):
        difference = minus(list(solution), list(old_mean))
        coefficient = parameters.cmu * float(weight) / sigma_squared
        for i in range(dimension):
            row_i = covariance[i]
            moved_i = difference[i]
            if moved_i == 0.0:
                continue
            scale = coefficient * moved_i
            for j in range(i, dimension):
                row_i[j] += scale * difference[j]

    factor_c1 = parameters.c1
    for i in range(dimension):
        row_i = covariance[i]
        pc_i = path_c[i]
        fi = factor_c1 * pc_i
        for j in range(i + 1, dimension):
            row_i[j] += fi * path_c[j]

    symmetry_factor = 0.5 if hsig else 1.0
    for i in range(1, dimension):
        row_i = covariance[i]
        moved_i = path_c[i]
        for j in range(i):
            value = factor_c1 * pc_i * moved_i + (row_i[j] - covariance[j][i]) * symmetry_factor
            row_i[j] = value
            covariance[j][i] = value

    new_sigma = state.sigma * exp(
        min(1.0, parameters.cs / parameters.damps * (squared_path - 1.0) / 2.0)
    )

    return State(
        mean=tuple(float(value) for value in new_mean_value),
        sigma=float(new_sigma),
        covariance=tuple(tuple(row) for row in covariance),
        path_sigma=tuple(path_sigma),
        path_c=tuple(path_c),
        evaluations=evaluations,
    )
