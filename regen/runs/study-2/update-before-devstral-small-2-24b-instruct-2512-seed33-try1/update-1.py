"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from math import exp, sqrt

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
    covariance = tuple(tuple(row) for row in eye(len(start)))
    return State(mean, float(sigma), covariance, tuple(float(0) for _ in start), tuple(float(0) for _ in start), 0)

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
    for solution in solutions:
        if len(solution) != parameters.dimension:
            raise ValueError("every solution must have parameters.dimension coordinates")

    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_vec, state.mean)

    eigenvalues, basis = eigh(state.covariance)
    # Compute C^{-1/2} * y
    z = dot(basis, y)
    for i in range(len(eigenvalues)):
        if eigenvalues[i] > 0:
            z[i] /= sqrt(eigenvalues[i])
    z = dot(basis, z, transpose=True)

    cs_sqrt = sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff)
    new_path_sigma = [
        (1 - parameters.cs) * old + cs_sqrt / state.sigma * z_i
        for old, z_i in zip(state.path_sigma, z)
    ]

    # Compute hsig
    norm_path_sigma = sum(z_i ** 2 for z_i in new_path_sigma)
    norm_factor = parameters.popsize * state.evaluations
    if norm_factor > 0:
        norm_path_sigma /= (1 - (1 - parameters.cs) ** (2 * state.evaluations / parameters.popsize))
    hsig = 1 if norm_path_sigma < 2 + 4 / (parameters.dimension + 1) else 0

    cc_sqrt = sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff)
    new_path_c = [
        (1 - parameters.cc) * old + hsig * cc_sqrt / state.sigma * y_i
        for old, y_i in zip(state.path_c, y)
    ]

    # Update covariance matrix
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    covariance_update = [
        list(row) for row in state.covariance
    ]
    for i in range(parameters.dimension):
        for j in range(parameters.dimension):
            covariance_update[i][j] = (1 - c1a - parameters.cmu) * state.covariance[i][j]

    # Add rank-one update
    for i in range(parameters.dimension):
        for j in range(parameters.dimension):
            covariance_update[i][j] += parameters.c1 * new_path_c[i] * new_path_c[j]

    # Add rank-mu update
    ranked_solutions = sorted(zip(solutions, fitnesses), key=lambda x: x[1])[:parameters.mu]
    for k in range(parameters.mu):
        d_k = minus(ranked_solutions[k][0], state.mean)
        weight = parameters.weights[k]
        for i in range(parameters.dimension):
            for j in range(parameters.dimension):
                covariance_update[i][j] += parameters.cmu * weight * d_k[i] * d_k[j] / (state.sigma ** 2)

    # Update step size
    new_sigma = state.sigma * exp(min(1.0, parameters.cs / parameters.damps * (norm_path_sigma - 1) / 2))

    return State(
        tuple(new_mean_vec),
        new_sigma,
        tuple(tuple(row) for row in covariance_update),
        tuple(new_path_sigma),
        tuple(new_path_c),
        state.evaluations + parameters.popsize
    )
