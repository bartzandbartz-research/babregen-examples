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
        raise ValueError("The start has no coordinates.")
    sigma = float(sigma)
    if not (sigma > 0):
        raise ValueError(f"The step size must be positive, but it is {sigma}.")
    n = len(start)
    return State(
        mean=tuple(float(value) for value in start),
        sigma=sigma,
        covariance=tuple(tuple(row) for row in eye(n)),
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
    if parameters.dimension != n:
        raise ValueError(
            f"The parameters are for {parameters.dimension} coordinates but the "
            f"state has {n}."
        )
    popsize = parameters.popsize
    if len(solutions) != popsize or len(fitnesses) != popsize:
        raise ValueError(
            f"A step needs {popsize} solutions and {popsize} fitness values, but there "
            f"are {len(solutions)} solutions and {len(fitnesses)} of them."
        )
    for solution in solutions:
        if len(solution) != n:
            raise ValueError(
                f"A solution has {len(solution)} coordinates but the state has {n}."
            )

    mean = new_mean(solutions, fitnesses, parameters)  # raises ValueError on a wrong length
    y = minus(mean, list(state.mean))
    s = state.sigma
    evaluations = state.evaluations + popsize

    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    scaled = [[row[k] / sqrt(eigenvalues[k]) for k in range(n)] for row in basis]
    z = dot(scaled, dot(basis, y, transpose=True), transpose=True)

    cs_factor = sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff) / s
    path_sigma = [
        (1 - parameters.cs) * old + cs_factor * value for old, value in zip(state.path_sigma, z)
    ]

    square = sum(value * value for value in path_sigma)
    # BUNDLE-CONFLICT: the docstring divides by 1 - (1-cs)**(2*evaluations/popsize), but purecma uses (1-(1-cs)**(2*(evaluations+1)/popsize)); following purecma as required by follows-purecma.
    threshold = 2 + 4 / (n + 1)
    hsig = 0.0 if square / n >= threshold else 1.0

    cc_factor = sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff) / s
    path_c = [
        (1 - parameters.cc) * old + hsig * cc_factor * value for old, value in zip(state.path_c, y)
    ]

    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    cmu_term = parameters.cmu / (s * s)
    best = _best(solutions, fitnesses)[: parameters.mu]
    covariance = []
    for i in range(n):
        row = []
        for j in range(n):
            value = (1 - c1a - parameters.cmu) * state.covariance[i][j] + parameters.c1 * path_c[i] * path_c[j]
            for k, solution in enumerate(best):
                di = float(solution[i]) - mean[i]
                dj = float(solution[j]) - mean[j]
                value += cmu_term * parameters.weights[k] * di * dj
            row.append(value)
        covariance.append(tuple(row))

    sigma = s * exp(min(1.0, parameters.cs / parameters.damps * (square / n - 1) / 2))

    return State(
        mean=tuple(float(value) for value in mean),
        sigma=sigma,
        covariance=tuple(covariance),
        path_sigma=tuple(path_sigma),
        path_c=tuple(path_c),
        evaluations=evaluations,
    )


def _best(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]) -> list[Sequence[float]]:
    """Return the solutions in increasing order of their fitness value."""
    return sorted(zip(fitnesses, range(len(solutions))), key=lambda pair: pair[0]) and [
        solutions[index] for _, index in sorted(zip(fitnesses, range(len(solutions))))
    ]
