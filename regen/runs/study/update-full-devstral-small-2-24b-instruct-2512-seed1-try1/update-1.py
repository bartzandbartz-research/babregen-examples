"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from math import exp, sqrt

from cmaregen.linalg import dot, eigh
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
    if not start:
        raise ValueError("start must have at least one coordinate")
    if sigma <= 0:
        raise ValueError("sigma must be positive")

    mean = tuple(float(x) for x in start)
    n = len(mean)

    covariance = tuple(tuple(1.0 if i == j else 0.0 for j in range(n)) for i in range(n))
    path_sigma = tuple(0.0 for _ in range(n))
    path_c = tuple(0.0 for _ in range(n))

    return State(mean, float(sigma), covariance, path_sigma, path_c, 0)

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
    if len(state.mean) != parameters.dimension:
        raise ValueError("parameters.dimension must equal the length of state.mean")
    if len(solutions) != parameters.popsize:
        raise ValueError("number of solutions must be parameters.popsize")
    if len(fitnesses) != parameters.popsize:
        raise ValueError("number of fitness values must be parameters.popsize")
    for sol in solutions:
        if len(sol) != parameters.dimension:
            raise ValueError("each solution must have parameters.dimension coordinates")

    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = [new_mean_vec[i] - state.mean[i] for i in range(parameters.dimension)]

    eigenvalues, basis = eigh(state.covariance)
    sqrt_inv_eigenvalues = [1.0 / sqrt(eig) for eig in eigenvalues]
    z = dot(basis, y)
    for i in range(parameters.dimension):
        z[i] *= sqrt_inv_eigenvalues[i]
    z = dot(basis, z, transpose=True)

    csn = sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff)
    new_path_sigma = [
        (1 - parameters.cs) * state.path_sigma[i] + csn / state.sigma * z[i]
        for i in range(parameters.dimension)
    ]

    new_evaluations = state.evaluations + parameters.popsize
    norm_sq = sum(new_path_sigma[i] ** 2 for i in range(parameters.dimension))
    threshold = 2 + 4 / (parameters.dimension + 1)
    hsig = (
        1
        if norm_sq / parameters.dimension
             < threshold * (1 - (1 - parameters.cs) ** (2 * new_evaluations / parameters.popsize))
        else 0
    )

    ccn = sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff)
    new_path_c = [
        (1 - parameters.cc) * state.path_c[i] + hsig * ccn / state.sigma * y[i]
        for i in range(parameters.dimension)
    ]

    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    new_covariance = [
        [
            (1 - c1a - parameters.cmu) * state.covariance[i][j]
            for j in range(parameters.dimension)
        ]
        for i in range(parameters.dimension)
    ]

    # rank-one update
    for i in range(parameters.dimension):
        for j in range(parameters.dimension):
            new_covariance[i][j] += parameters.c1 * new_path_c[i] * new_path_c[j]

    # rank-mu update
    best_solutions = [solutions[i] for i in range(parameters.mu)]
    weights = parameters.weights
    for k in range(parameters.mu):
        dk = [best_solutions[k][i] - state.mean[i] for i in range(parameters.dimension)]
        for i in range(parameters.dimension):
            for j in range(i, parameters.dimension):
                new_covariance[i][j] += weights[k] * dk[i] * dk[j]
                new_covariance[j][i] = new_covariance[i][j]

    new_covariance = tuple(tuple(row) for row in new_covariance)

    exponent = min(1.0, parameters.cs / parameters.damps * (norm_sq / parameters.dimension - 1) / 2)
    new_sigma = state.sigma * exp(exponent)

    return State(
        tuple(new_mean_vec),
        new_sigma,
        new_covariance,
        tuple(new_path_sigma),
        tuple(new_path_c),
        new_evaluations
    )
