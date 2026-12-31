"""The state of a CMA-ES and its update from the points of one step."""

from collections.abc import Sequence
from dataclasses import dataclass

import cmaregen.linalg as linalg
import cmaregen.parameters as parameters
import cmaregen.recombination as recombination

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
        raise ValueError("Start must not be empty.")
    if sigma <= 0.0:
        raise ValueError("Step size must be positive.")

    return State(
        mean=tuple(float(x) for x in start),
        sigma=float(sigma),
        covariance=tuple(tuple(row) for row in linalg.eye(len(start))),
        path_sigma=tuple(0.0 for _ in start),
        path_c=tuple(0.0 for _ in start),
        evaluations=0,
    )

def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: parameters.StrategyParameters) -> State:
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
        raise ValueError("Parameters dimension does not match state mean length.")
    if len(solutions) != parameters.popsize:
        raise ValueError("Number of solutions does not match population size.")
    if len(fitnesses) != parameters.popsize:
        raise ValueError("Number of fitness values does not match population size.")
    for sol in solutions:
        if len(sol) != parameters.dimension:
            raise ValueError("Solution length does not match dimension.")

    new_mean = recombination.new_mean(solutions, fitnesses, parameters)
    y = linalg.minus(new_mean, state.mean)

    # Path sigma update
    eigenvalues, basis = linalg.eigh(state.covariance)
    sqrt_inv_eig = [1.0 / (e**0.5) for e in eigenvalues]
    z = linalg.dot(basis, sqrt_inv_eig)
    z_scaled = [z_val * e for z_val, e in zip(z, eigenvalues)]
    path_sigma = linalg.plus(
        [p * (1 - parameters.cs) for p in state.path_sigma],
        [
            (parameters.cs * (2 - parameters.cs) * parameters.mueff) ** 0.5
            / state.sigma * z_val
            for z_val in z_scaled
        ],
    )

    # Path c and covariance updates
    sum_path_sigma_sq = sum(p**2 for p in path_sigma)
    hsig = (
        1.0
        if sum_path_sigma_sq / parameters.dimension
        < 2 + 4 / (parameters.dimension + 1)
        else 0.0
    )

    path_c = linalg.plus(
        [p * (1 - parameters.cc) for p in state.path_c],
        [
            hsig
            * (parameters.cc * (2 - parameters.cc) * parameters.mueff) ** 0.5
            / state.sigma
            * y_val
            for y_val in y
        ],
    )

    ranked_sols = recombination.ranked(solutions, fitnesses)
    best_sols = ranked_sols[: parameters.mu]
    rank_mu_sum = []
    for sol in best_sols:
        d_k = linalg.minus(sol, state.mean)
        rank_mu_sum.append([w * d_k_i for w, d_k_i in zip(parameters.weights, d_k)])
    rank_mu_matrix = [
        [sum(r_i * r_j for r_i, r_j in zip(row_i, row_j)) / (state.sigma**2)
         for row_j in rank_mu_sum]
        for row_i in rank_mu_sum
    ]

    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    covariance = [
        [state.covariance[i][j] * (1 - c1a - parameters.cmu) for j in range(parameters.dimension)]
        for i in range(parameters.dimension)
    ]
    covariance = [
        [covariance[i][j] + parameters.c1 * path_c[i] * path_c[j] for j in range(parameters.dimension)]
        for i in range(parameters.dimension)
    ]
    covariance = [
        [covariance[i][j] + parameters.cmu * rank_mu_matrix[i][j] for j in range(parameters.dimension)]
        for i in range(parameters.dimension)
    ]

    # Sigma update
    sigma = state.sigma * e ** min(1.0, parameters.cs / parameters.damps * (sum_path_sigma_sq / parameters.dimension - 1) / 2)

    return State(
        mean=tuple(new_mean),
        sigma=sigma,
        covariance=tuple(tuple(row) for row in covariance),
        path_sigma=tuple(path_sigma),
        path_c=tuple(path_c),
        evaluations=state.evaluations + parameters.popsize,
    )
