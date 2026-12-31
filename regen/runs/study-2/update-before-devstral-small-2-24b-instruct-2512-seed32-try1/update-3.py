"""The state of a CMA-ES and its update from the points of one step."""

from collections.abc import Sequence
from dataclasses import dataclass
import math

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
        raise ValueError("start must not be empty")
    if sigma <= 0.0:
        raise ValueError("sigma must be positive")

    mean = tuple(float(x) for x in start)
    covariance = tuple(tuple(row) for row in eye(len(start)))
    return State(mean, float(sigma), covariance,
                 tuple(float(0.0) for _ in start),
                 tuple(float(0.0) for _ in start), 0)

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
    if parameters.dimension != len(state.mean):
        raise ValueError("parameters.dimension must equal the length of state.mean")
    if len(solutions) != parameters.popsize or len(fitnesses) != parameters.popsize:
        raise ValueError("solutions and fitnesses must have length parameters.popsize")
    if any(len(s) != parameters.dimension for s in solutions):
        raise ValueError("each solution must have length parameters.dimension")

    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = minus(new_mean_vec, state.mean)

    eigenvalues, basis = eigh(state.covariance)
    sqrt_inv_eigenvalues = [1.0 / math.sqrt(d) for d in eigenvalues]
    z = dot(basis, y)
    z_scaled = [z[i] * sqrt_inv_eigenvalues[i] for i in range(len(z))]
    z_final = dot([list(row) for row in basis], z_scaled)

    csn = math.sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff)
    new_path_sigma = [0.0] * len(state.mean)
    for i in range(len(new_path_sigma)):
        new_path_sigma[i] = (1 - parameters.cs) * state.path_sigma[i] + csn / state.sigma * z_final[i]

    new_evaluations = state.evaluations + parameters.popsize
    square_path_sigma = sum(v * v for v in new_path_sigma)
    norm_factor = 1.0 - (1 - parameters.cs) ** (2 * new_evaluations / parameters.popsize)
    hsig = 1 if square_path_sigma / len(state.mean) / norm_factor < 2 + 4 / (len(state.mean) + 1) else 0

    ccn = math.sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff)
    new_path_c = [0.0] * len(state.mean)
    for i in range(len(new_path_c)):
        new_path_c[i] = (1 - parameters.cc) * state.path_c[i] + hsig * ccn / state.sigma * y[i]

    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    new_covariance = [list(row) for row in state.covariance]
    for i in range(len(new_covariance)):
        for j in range(len(new_covariance[i])):
            new_covariance[i][j] *= (1 - c1a - parameters.cmu)

    rank_one_update = [0.0] * len(new_covariance[0])
    for i in range(len(rank_one_update)):
        rank_one_update[i] = parameters.c1 * new_path_c[i]
    for i in range(len(new_covariance)):
        for j in range(len(new_covariance[i])):
            new_covariance[i][j] += rank_one_update[i] * new_path_c[j]

    best_solutions = solutions[:parameters.mu]
    for k in range(parameters.mu):
        d_k = minus(best_solutions[k], state.mean)
        weight = parameters.weights[k]
        for i in range(len(new_covariance)):
            for j in range(len(new_covariance[i])):
                new_covariance[i][j] += parameters.cmu * weight * d_k[i] * d_k[j] / (state.sigma ** 2)

    new_covariance = tuple(tuple(row) for row in new_covariance)

    square_path_sigma /= len(state.mean)
    sigma_change = min(1.0, parameters.cs / parameters.damps * (square_path_sigma - 1) / 2)
    new_sigma = state.sigma * math.exp(sigma_change)

    return State(
        tuple(new_mean_vec),
        new_sigma,
        new_covariance,
        tuple(new_path_sigma),
        tuple(new_path_c),
        new_evaluations
    )
