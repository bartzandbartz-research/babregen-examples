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
    dimension = len(start)
    if dimension == 0:
        raise ValueError("the start has no coordinates")
    if not sigma > 0:
        raise ValueError(f"the step size must be positive, got {sigma}")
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
        ```
    """
    n = len(state.mean)
    if parameters.dimension != n:
        raise ValueError(
            f"the parameters are for {parameters.dimension} coordinates, the state has {n}"
        )

    popsize = parameters.popsize
    mu = parameters.mu
    dimension = parameters.dimension

    # Validate solutions and fitnesses against the parameters. The checks happen before
    # any arithmetic: a wrong count must not surface as an IndexError in the loops below.
    if len(solutions) != popsize:
        raise ValueError(
            f"the step has {len(solutions)} points, the parameters expect {popsize}"
        )
    if len(fitnesses) != popsize:
        raise ValueError(
            f"there are {len(fitnesses)} fitness values for {popsize} points"
        )
    for k, solution in enumerate(solutions):
        if len(solution) != dimension:
            raise ValueError(
                f"solution {k} has {len(solution)} coordinates, the parameters expect "
                f"{dimension}"
            )

    # 2. The new mean is the weighted mean of the mu best points; `new_mean` re-ranks and
    # checks its arguments again, which costs a little but keeps the contract local.
    raw_mean = [float(value) for value in new_mean(solutions, fitnesses, parameters)]

    # y = new_mean - old_mean, the move of the mean in one step.
    y = minus(raw_mean, list(state.mean))

    # 3. The evolution path of the step size: (1 - cs) * p_sigma + sqrt(...) / s * z, with
    # z = C**(-1/2) * y computed through the eigenvalues and the basis of C.
    eigenvalues, basis = eigh([list(row) for row in state.covariance])

    inv_sqrt_y: list[float] = []
    for i in range(dimension):
        total = 0.0
        for k in range(dimension):
            if eigenvalues[k] > 0:
                total += basis[i][k] * y[k] / sqrt(eigenvalues[k])
        inv_sqrt_y.append(total)

    s = state.sigma
    p_cs = parameters.cs
    mueff = parameters.mueff
    cs_factor = sqrt(p_cs * (2 - p_cs) * mueff) / s

    new_path_sigma = [
        (1 - p_cs) * old + cs_factor * value
        for old, value in zip(state.path_sigma, inv_sqrt_y)
    ]

    # 4. hsig: the step size path is accepted unless it grew faster than a random walk.
    squared_sum = sum(value * value for value in new_path_sigma)
    if squared_sum == 0.0:
        hsig = 1.0
    else:
        denominator = 1 - (1 - p_cs) ** (2 * state.evaluations / popsize)
        threshold = 2 + 4 / (n + 1)
        if squared_sum / n / denominator < threshold:
            hsig = 1.0
        else:
            hsig = 0.0

    # 5. The evolution path of the covariance matrix, driven by y and gated by hsig.
    p_cc = parameters.cc
    cc_factor = sqrt(p_cc * (2 - p_cc) * mueff) / s
    new_path_c = [
        (1 - p_cc) * old + hsig * cc_factor * value
        for old, value in zip(state.path_c, y)
    ]

    # 6. The covariance matrix: the damping of C, plus the rank-one term and the rank-mu
    # term. The best mu points are taken in order of their fitness; `ranked` does this and
    # re-checks its arguments once more.
    from cmaregen.recombination import ranked

    best = ranked(solutions, fitnesses)
    c1a = parameters.c1 * (1 - (1 - hsig) * p_cc * (2 - p_cc))
    cmu = parameters.cmu
    weights = parameters.weights

    new_covariance: list[list[float]] = []
    for i in range(dimension):
        row = [0.0] * dimension
        for j in range(dimension):
            value = (1 - c1a - cmu) * state.covariance[i][j]
            value += parameters.c1 * new_path_c[i] * new_path_c[j]
            rank_mu_sum = 0.0
            for k in range(mu):
                solution = best[k]
                di = float(solution[i]) - raw_mean[i]
                dj = float(solution[j]) - raw_mean[j]
                rank_mu_sum += weights[k] * di * dj
            value += cmu * rank_mu_sum / (s * s)
            row[j] = value
        new_covariance.append(row)

    # 7. The step size: exp of a damped, capped multiple of the length of the path.
    new_sigma = s * exp(
        min(1.0, p_cs / parameters.damps * (squared_sum / n - 1) / 2)
    )

    return State(
        mean=tuple(raw_mean),
        sigma=float(new_sigma),
        covariance=tuple(tuple(row) for row in new_covariance),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=state.evaluations + popsize,
    )
