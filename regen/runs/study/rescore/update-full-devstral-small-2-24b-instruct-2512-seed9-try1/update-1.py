"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from typing import Sequence

from cmaregen.linalg import dot, eigh, eye, minus, plus
from cmaregen.parameters import StrategyParameters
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
        raise ValueError("start is empty")
    if sigma <= 0.0:
        raise ValueError("sigma is not positive")

    mean = tuple(float(x) for x in start)
    covariance = tuple(tuple(row) for row in eye(len(start)))
    path_sigma = tuple(0.0 for _ in start)
    path_c = tuple(0.0 for _ in start)

    return State(
        mean=mean,
        sigma=float(sigma),
        covariance=covariance,
        path_sigma=path_sigma,
        path_c=path_c,
        evaluations=0
    )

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
    # Check dimensions and counts
    if len(state.mean) != parameters.dimension:
        raise ValueError("parameters.dimension does not match the state")
    if len(solutions) != parameters.popsize:
        raise ValueError("number of solutions does not fit the parameters")
    if len(fitnesses) != parameters.popsize:
        raise ValueError("number of fitness values does not fit the parameters")
    for solution in solutions:
        if len(solution) != parameters.dimension:
            raise ValueError("solution length does not fit the dimension")

    # New mean
    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_vec, state.mean)

    # Path sigma
    eigenvalues, basis = eigh(state.covariance)
    sqrt_inv_eig = [1.0 / (d ** 0.5) if d > 0 else float('inf') for d in eigenvalues]
    # BUNDLE-CONFLICT: The original code had a wrong implementation of the matrix multiplication for z
    # Correct implementation: multiply basis by diag(sqrt_inv_eig) and then transpose
    temp = []
    for i in range(parameters.dimension):
        row = [basis[i][j] * sqrt_inv_eig[j] for j in range(parameters.dimension)]
        temp.append(row)
    z = dot(temp, y)
    csn = (parameters.cs * (2 - parameters.cs) * parameters.mueff) ** 0.5 / state.sigma
    path_sigma = plus(
        [state.path_sigma[i] * (1 - parameters.cs) for i in range(parameters.dimension)],
        [csn * z[i] for i in range(parameters.dimension)]
    )

    # hsig
    norm_squared = sum(path_sigma[i] ** 2 for i in range(parameters.dimension))
    denominator = parameters.dimension * (1 - (1 - parameters.cs) ** ((2 * state.evaluations + parameters.popsize) / parameters.popsize))
    hsig = 1.0 if norm_squared / denominator < 2 + 4 / (parameters.dimension + 1) else 0.0

    # Path c
    ccn = (parameters.cc * (2 - parameters.cc) * parameters.mueff) ** 0.5 / state.sigma
    path_c = plus(
        [state.path_c[i] * (1 - parameters.cc) for i in range(parameters.dimension)],
        [hsig * ccn * y[i] for i in range(parameters.dimension)]
    )

    # Covariance
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    rank_one = [parameters.c1 * path_c[i] * path_c[j] for i in range(parameters.dimension) for j in range(parameters.dimension)]
    rank_mu = [[0.0] * parameters.dimension for _ in range(parameters.dimension)]
    ranked_solutions = sorted(zip(solutions, fitnesses), key=lambda x: x[1])[:parameters.mu]
    for k in range(parameters.mu):
        d_k = minus(list(ranked_solutions[k][0]), state.mean)
        for i in range(parameters.dimension):
            for j in range(parameters.dimension):
                rank_mu[i][j] += parameters.weights[k] * d_k[i] * d_k[j]
    for i in range(parameters.dimension):
        for j in range(parameters.dimension):
            rank_mu[i][j] *= parameters.cmu / (state.sigma ** 2)

    covariance = [[0.0] * parameters.dimension for _ in range(parameters.dimension)]
    for i in range(parameters.dimension):
        for j in range(parameters.dimension):
            covariance[i][j] = (
                (1 - c1a - parameters.cmu) * state.covariance[i][j] +
                rank_one[i * parameters.dimension + j] +
                rank_mu[i][j]
            )

    # Sigma
    norm_squared = sum(path_sigma[i] ** 2 for i in range(parameters.dimension))
    sigma = state.sigma * (
        (norm_squared / parameters.dimension - 1) / 2
    ) ** min(1.0, parameters.cs / parameters.damps)

    return State(
        mean=tuple(new_mean_vec),
        sigma=float(sigma),
        covariance=tuple(tuple(row) for row in covariance),
        path_sigma=tuple(path_sigma),
        path_c=tuple(path_c),
        evaluations=state.evaluations + parameters.popsize
    )
