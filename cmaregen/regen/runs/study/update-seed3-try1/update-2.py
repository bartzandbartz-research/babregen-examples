"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from math import exp, isfinite, sqrt
from typing import Sequence

from cmaregen.linalg import dot, eigh, eye, minus, plus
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
        raise ValueError(f"start has no coordinates: {list(start)!r}")
    sigma = float(sigma)
    if not isfinite(sigma) or sigma <= 0:
        raise ValueError(f"sigma must be positive, got {sigma!r}")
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
        # [-0.6937 0. ] 4
        ```
    """
    n = len(state.mean)
    if parameters.dimension != n:
        raise ValueError(
            f"parameters are for {parameters.dimension} coordinates, the state has {n}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"a step needs {parameters.popsize} solutions, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"a step needs {parameters.popsize} fitness values, got {len(fitnesses)}"
        )

    mu = parameters.mu
    best = [list(solution) for solution in _best(solutions, fitnesses, mu)]
    steps = []  # the mu best points minus the new mean, as rows
    for k in range(mu):
        point = best[k]
        if len(point) != n:
            raise ValueError(
                f"solution {k} has {len(point)} coordinates, expected {n}"
            )
        steps.append(minus(point, state.mean))

    new_mean_value = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_value, state.mean)  # the move of the mean

    eigenvalues, basis = eigh(state.covariance)
    inv_sqrt_eigenvalue = [1.0 / sqrt(value) for value in eigenvalues]
    scaled = [[row[i] * inv_sqrt_eigenvalue[i] for i in range(n)] for row in basis]
    z = dot(scaled, y, transpose=True)  # C**(-1/2) * y

    cs = parameters.cs
    csn = sqrt(cs * (2 - cs) * parameters.mueff) / state.sigma
    path_sigma = plus(
        [(1 - cs) * value for value in state.path_sigma],
        [csn * value for value in z],
    )
    hsig = _hsig(path_sigma, n, state.evaluations + parameters.popsize, parameters)

    cc = parameters.cc
    ccn = sqrt(cc * (2 - cc) * parameters.mueff) / state.sigma
    path_c = plus(
        [(1 - cc) * value for value in state.path_c],
        [hsig * ccn * value for value in y],
    )

    covariance = _covariance(state.covariance, steps, path_c, n, hsig, parameters)

    psq = sum(value * value for value in path_sigma)
    sigma = state.sigma * exp(min(1.0, cs / parameters.damps * (psq / n - 1) / 2))

    return State(
        mean=tuple(float(value) for value in new_mean_value),
        sigma=float(sigma),
        covariance=covariance,
        path_sigma=tuple(path_sigma),
        path_c=tuple(path_c),
        evaluations=state.evaluations + parameters.popsize,
    )


def _best(
    solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], mu: int
) -> list[list[float]]:
    """Return the rows of `solutions` with the `mu` smallest values of `fitnesses`.

    Args:
        solutions: The points of one step.
        fitnesses: The value of the objective function for each point, in the same order.
        mu: Number of the best points wanted.

    Returns:
        list[list[float]]: The rows of the best points, the smallest fitness first; ties
            keep their order among themselves.

    Raises:
        ValueError: If `solutions` and `fitnesses` differ in length or if `mu` is not at
            least 1.

    Examples:
        ```{python}
        from cmaregen.update import _best

        print(_best([[0, 0], [9, 9]], [3.0, 1.0], 1))
        # [[0, 0]]
        ```
    """
    if len(solutions) != len(fitnesses):
        raise ValueError(
            f"{len(solutions)} solutions and {len(fitnesses)} fitness values"
        )
    if mu < 1:
        raise ValueError(f"a step needs at least one selected solution, got {mu}")
    order = sorted(range(len(solutions)), key=lambda k: (fitnesses[k], k))
    return [list(solutions[k]) for k in order[:mu]]


def _hsig(
    path_sigma: Sequence[float], n: int, evaluations: int, parameters: StrategyParameters
) -> float:
    """Return the factor that decides whether the covariance matrix takes the rank-one term.

    The length of the new evolution path of the step size is compared with the square root
    of its expectation after `evaluations` points were sampled from a normal distribution
    with the covariance matrix C and the step size sigma. A long step makes the ratio large,
    then no rank-one term is added, because such a step says nothing about the distribution.

    Args:
        path_sigma: The new evolution path of the step size.
        n: Number of coordinates.
        evaluations: Number of points that were evaluated so far, after this step.
        parameters: The strategy parameters; `cs` and `popsize` are read.

    Returns:
        float: 1.0 for an ordinary path length and 0.0 for a very long one.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters
        from cmaregen.update import _hsig

        p = strategy_parameters(2, popsize=4)
        print(_hsig([0.1, 0.0], 2, 4, p), _hsig([50.0, 0.0], 2, 4, p))
        # 1.0 0.0
        ```
    """
    cs = parameters.cs
    length_sq = sum(value * value for value in path_sigma) / n
    if evaluations == 0:
        return 1.0
    expected = 1 - (1 - cs) ** (2 * evaluations / parameters.popsize)
    threshold = 2 + 4 / (n + 1)
    if expected <= 0 or length_sq / expected < threshold * threshold:
        return 1.0
    return 0.0


def _covariance(
    covariance: Sequence[Sequence[float]],
    steps: Sequence[Sequence[float]],
    path_c: Sequence[float],
    n: int,
    hsig: float,
    parameters: StrategyParameters,
) -> tuple[tuple[float, ...], ...]:
    """Return the new covariance matrix: ``(1 - c1a - cmu) * C + c1 * pc pc^T + rank-mu``.

    Args:
        covariance: The old covariance matrix as a sequence of rows.
        steps: The mu best points minus the new mean, as rows; row ``k`` belongs to weight
            ``parameters.weights[k]``.
        path_c: The new evolution path of the covariance matrix.
        n: Number of coordinates.
        hsig: 1.0 or 0.0, whether the rank-one term counts at all.
        parameters: The strategy parameters; `c1`, `cmu` and `cc` are read.

    Returns:
        tuple[tuple[float, ...], ...]: The new covariance matrix, a tuple of tuples.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters
        from cmaregen.update import _covariance

        p = strategy_parameters(2, popsize=4)
        c = _covariance(((1.0, 0.0), (0.0, 1.0)), [[1.0, 0.0]], [0.0, 0.0], 2, 0.0, p)
        print(round(c[0][0], 6))
        # 0.754896
        ```
    """
    c1 = parameters.c1
    cmu = parameters.cmu
    cc = parameters.cc
    factor = (1 - c1 * (1 - (1 - hsig) * cc * (2 - cc)) - cmu) / n
    rows = []
    for i in range(n):
        row = []
        for j in range(n):
            value = factor * covariance[i][j] + c1 * path_c[i] * path_c[j]
            for k, weight in enumerate(parameters.weights[: len(steps)]):
                step = steps[k]
                if i < len(step) and j < len(step):
                    value += cmu * weight * step[i] * step[j] / n
            row.append(value)
        rows.append(tuple(row))
    return tuple(rows)
