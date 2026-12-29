"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from math import exp, sqrt

from cmaregen.linalg import dot, eigh, eye, minus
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

def initial_state(start, sigma):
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
        raise ValueError("start must not be empty")
    if sigma <= 0.0:
        raise ValueError("sigma must be positive")

    return State(
        mean=tuple(float(x) for x in start),
        sigma=float(sigma),
        covariance=tuple(tuple(row) for row in eye(len(start))),
        path_sigma=tuple(0.0 for _ in start),
        path_c=tuple(0.0 for _ in start),
        evaluations=0,
    )

def tell(state, solutions, fitnesses, parameters):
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
    if parameters.dimension != len(state.mean):
        raise ValueError("parameters.dimension does not fit state.mean")
    if len(solutions) != parameters.popsize or len(fitnesses) != parameters.popsize:
        raise ValueError("number of solutions or fitnesses does not fit popsize")
    for solution in solutions:
        if len(solution) != parameters.dimension:
            raise ValueError("solution length does not fit dimension")

    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_vec, state.mean)

    eigenvalues, basis = eigh(state.covariance)
    sqrt_inv_eigenvalues = [1.0 / sqrt(e) for e in eigenvalues]
    z = dot(basis, y)
    z = dot([dot(row, sqrt_inv_eigenvalues) for row in basis], z)

    csn = sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff)
    new_path_sigma = [
        (1 - parameters.cs) * old + csn / state.sigma * zi
        for old, zi in zip(state.path_sigma, z)
    ]

    new_evaluations = state.evaluations + parameters.popsize
    hsig = (
        1.0
        if sum(zi * zi for zi in new_path_sigma) / parameters.dimension
        / (1 - (1 - parameters.cs) ** (2 * new_evaluations / parameters.popsize))
        < 2 + 4 / (parameters.dimension + 1)
        else 0.0
    )

    ccn = sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff)
    new_path_c = [
        (1 - parameters.cc) * old + hsig * ccn / state.sigma * yi
        for old, yi in zip(state.path_c, y)
    ]

    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    rank_one_update = [
        [parameters.c1 * pc_i * pc_j for pc_j in new_path_c]
        for pc_i in new_path_c
    ]
    rank_mu_sum = [
        sum(
            parameters.weights[k]
            * (solutions[ranked_k][i] - state.mean[i])
            * (solutions[ranked_k][j] - state.mean[j])
            for k, ranked_k in enumerate(range(parameters.mu))
        )
        for i in range(parameters.dimension)
    ]
    rank_mu_update = [
        [parameters.cmu * value / (state.sigma ** 2) for value in row]
        for row in rank_mu_sum
    ]
    new_covariance = [
        list(
            row_i + rank_one_update[i][j] + rank_mu_update[i][j]
            for j, row_i in enumerate(state.covariance)
        )
        for i in range(parameters.dimension)
    ]
    new_covariance = tuple(tuple(row) for row in new_covariance)

    new_sigma = state.sigma * exp(
        min(1.0, parameters.cs / parameters.damps * (sum(zi * zi for zi in new_path_sigma) / parameters.dimension - 1.0) / 2)
    )

    return State(
        mean=tuple(new_mean_vec),
        sigma=new_sigma,
        covariance=new_covariance,
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=new_evaluations,
    )
