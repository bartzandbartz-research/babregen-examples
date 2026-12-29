"""The state of a CMA-ES and its update from the points of one step."""

from dataclasses import dataclass
from typing import Sequence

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
        raise ValueError("start must not be empty")
    if sigma <= 0.0:
        raise ValueError("sigma must be positive")

    identity = tuple(tuple(1.0 if i == j else 0.0 for j in range(len(start))) for i in range(len(start)))
    return State(
        mean=tuple(float(x) for x in start),
        sigma=float(sigma),
        covariance=identity,
        path_sigma=tuple(0.0 for _ in range(len(start))),
        path_c=tuple(0.0 for _ in range(len(start))),
        evaluations=0
    )

def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters_: parameters.StrategyParameters) -> State:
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
        parameters_: The strategy parameters for N coordinates.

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
    # Validate dimensions and counts
    if parameters_.dimension != len(state.mean):
        raise ValueError("parameters.dimension must equal the length of state.mean")
    if len(solutions) != parameters_.popsize or len(fitnesses) != parameters_.popsize:
        raise ValueError("solutions and fitnesses must have length parameters.popsize")
    for sol in solutions:
        if len(sol) != parameters_.dimension:
            raise ValueError("each solution must have length parameters.dimension")

    # New mean
    new_mean_vec = recombination.new_mean(solutions, fitnesses, parameters_)
    new_mean_tuple = tuple(new_mean_vec)
    y = linalg.minus(new_mean_vec, state.mean)

    # Path sigma update
    eigenvalues, basis = linalg.eigh(state.covariance)
    inv_sqrt_c = _inv_sqrt_matrix(eigenvalues, basis)
    z = linalg.dot(inv_sqrt_c, y)
    cs_numerator = (parameters_.cs * (2 - parameters_.cs) * parameters_.mueff) ** 0.5
    new_path_sigma = linalg.plus(
        [x * (1 - parameters_.cs) for x in state.path_sigma],
        [(cs_numerator / state.sigma) * z_val for z_val in z]
    )
    new_path_sigma_tuple = tuple(new_path_sigma)

    # hsig
    sum_sq_path_sigma = sum(x * x for x in new_path_sigma)
    N = parameters_.dimension
    old_evaluations = state.evaluations
    hsig = 1 if (sum_sq_path_sigma / N) < (
        2 + 4 / (N + 1)
    ) else 0

    # Path c update
    cc_numerator = (parameters_.cc * (2 - parameters_.cc) * parameters_.mueff) ** 0.5
    new_path_c = linalg.plus(
        [x * (1 - parameters_.cc) for x in state.path_c],
        [(hsig * cc_numerator / state.sigma) * y_val for y_val in y]
    )
    new_path_c_tuple = tuple(new_path_c)

    # Covariance update
    c1a = parameters_.c1 * (1 - hsig * parameters_.cc * (2 - parameters_.cc))
    ranked_sols = recombination.ranked(solutions, fitnesses)
    rank_mu_terms = []
    for k in range(parameters_.mu):
        d_k = linalg.minus(ranked_sols[k], state.mean)
        rank_mu_terms.append([w * d_k_val for w, d_k_val in zip([parameters_.weights[k]] * N, d_k)])
    sum_rank_mu = [0.0] * N
    for term in rank_mu_terms:
        sum_rank_mu = linalg.plus(sum_rank_mu, term)
    cov_terms = [
        [(1 - c1a - parameters_.cmu) * state.covariance[i][j] for j in range(N)]
        for i in range(N)
    ]
    cov_terms = [
        linalg.plus(cov_terms[i], [parameters_.c1 * new_path_c_tuple[i] * new_path_c_tuple[j] for j in range(N)])
        for i in range(N)
    ]
    cov_terms = [
        linalg.plus(cov_terms[i], [parameters_.cmu * sum_rank_mu_val / (state.sigma ** 2) for sum_rank_mu_val in sum_rank_mu])
        for i in range(N)
    ]
    new_covariance = tuple(tuple(row) for row in cov_terms)

    # Step size update
    sum_sq_new_path_sigma = sum(x * x for x in new_path_sigma)
    exponent = min(1.0, parameters_.cs / parameters_.damps * (sum_sq_new_path_sigma / N - 1) / 2)
    new_sigma = state.sigma * (e ** exponent)

    return State(
        mean=new_mean_tuple,
        sigma=new_sigma,
        covariance=new_covariance,
        path_sigma=new_path_sigma_tuple,
        path_c=new_path_c_tuple,
        evaluations=state.evaluations + parameters_.popsize
    )

def _inv_sqrt_matrix(eigenvalues: list[float], basis: list[list[float]]) -> list[list[float]]:
    """Return the matrix C^{-1/2} = B * diag(1/sqrt(d)) * B^T."""
    inv_sqrt_diag = [[1.0 / (e ** 0.5) if i == j else 0.0 for j in range(len(eigenvalues))] for i in range(len(eigenvalues))]
    return linalg.dot(linalg.dot(basis, inv_sqrt_diag), basis, transpose=True)
