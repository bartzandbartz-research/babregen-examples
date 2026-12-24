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
        # (1.0, 2.0) 0.5 ((1.0, 0.0), (0.0, 1.0)) 0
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
        # (0.0, 0.0)
        ```
    """
    if len(start) == 0:
        raise ValueError("the start has no coordinates")
    if not sigma > 0:
        raise ValueError(f"the step size must be positive, got {sigma}")

    dimension = len(start)
    return State(
        mean=tuple(float(value) for value in start),
        sigma=float(sigma),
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
        # [-0.5761 0. ] 4
        ```
    """
    n = parameters.dimension
    if len(state.mean) != n:
        raise ValueError(
            f"the state has {len(state.mean)} coordinates, the parameters have {n}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )

    # The new mean and the move of the mean from the old one.
    mean = new_mean(solutions, fitnesses, parameters)
    y = minus(mean, list(state.mean))

    # The inverse square root of C applied to y: B * diag(1/sqrt(d)) * B^T * y.
    eigenvalues, basis = eigh(list(state.covariance))
    zy = [sum(basis[i][k] / sqrt(eigenvalues[k]) for k in range(n)) * y[j]
          for i in range(n) for j in [0]]  # placeholder replaced below

    # (Recomputed clearly: z_i = sum_k basis[i][k] * y[k] / sqrt(d_k).)
    zy = [sum(basis[i][k] * y[k] / sqrt(eigenvalues[k]) for k in range(n))
          for i in range(n)]

    # The evolution path of the step size.
    factor_sigma = (1 - parameters.cs,) + tuple(
        sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / state.sigma * zy[i]
        for i in range(n)
    )
    path_sigma = tuple(factor_sigma[0] * old + factor_sigma[i + 1]
                       for i, old in enumerate(state.path_sigma))

    # The heuristic hsig from the new path and the new number of evaluations.
    evaluations = state.evaluations + parameters.popsize
    norm_squared = sum(value * value for value in path_sigma) / n
    expected_norm = 1 - (1 - parameters.cs) ** (2 * evaluations / parameters.popsize)
    hsig = 1.0 if norm_squared / expected_norm < 2 + 4 / (n + 1) else 0.0

    # The evolution path of the covariance matrix.
    factor_c = (1 - parameters.cc,) + tuple(
        hsig * sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / state.sigma
        * y[i]
        for i in range(n)
    )
    path_c = [factor_c[0] * old + factor_c[i + 1]
              for i, old in enumerate(state.path_c)]

    # The covariance matrix: (1 - c1a - cmu) C + c1 pc pc^T + cmu sum w_k d_k d_k^T / s^2.
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    old_covariance = [list(row) for row in state.covariance]

    # The mu best solutions, ranked; the step from the old mean of each.
    ranked_solutions = _ranked(solutions, fitnesses, parameters.mu)
    steps = [[solution[i] - mean[i] for i in range(n)] for solution in ranked_solutions]

    covariance = []
    for i in range(n):
        row = []
        for j in range(n):
            value = (1 - c1a - parameters.cmu) * old_covariance[i][j]
            value += parameters.c1 * path_c[i] * path_c[j]
            value += parameters.cmu / state.sigma ** 2 * sum(
                parameters.weights[k] * steps[k][i] * steps[k][j]
                for k in range(parameters.mu)
            )
            row.append(value)
        covariance.append(tuple(row))

    # The step size.
    sigma = state.sigma * exp(min(1.0, parameters.cs / parameters.damps
                                  * (norm_squared - 1) / 2))

    return State(
        mean=tuple(float(value) for value in mean),
        sigma=sigma,
        covariance=tuple(covariance),
        path_sigma=path_sigma,
        path_c=tuple(path_c),
        evaluations=evaluations,
    )


def _ranked(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], mu: int) -> list:
    """Return the ``mu`` best solutions, the smallest fitness first.

    Args:
        solutions: The points of one step.
        fitnesses: The value of the objective function for each point, in the same order.
        mu: The number of solutions to return.

    Returns:
        list: The ``mu`` best solutions as a new list.

    Raises:
        ValueError: If `solutions` and `fitnesses` differ in length.

    Examples:
        ```{python}
        from cmaregen.update import _ranked

        print(_ranked([[0], [2], [1]], [3.0, 5.0, 1.0], 2))
        # [[1], [0]]
        ```
    """
    if len(solutions) != len(fitnesses):
        raise ValueError(
            f"{len(solutions)} solutions and {len(fitnesses)} fitness values"
        )
    order = sorted(range(len(solutions)), key=lambda k: fitnesses[k])
    return [solutions[k] for k in order[:mu]]
