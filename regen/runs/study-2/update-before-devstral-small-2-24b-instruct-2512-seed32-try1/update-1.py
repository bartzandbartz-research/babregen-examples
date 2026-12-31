"""The state of a CMA-ES and its update from the points of one step."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import exp, sqrt

from cmaregen.linalg import dot, eigh, eye
from cmaregen.parameters import StrategyParameters
from cmaregen.recombination import new_mean, ranked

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

    n = len(start)
    return State(
        mean=tuple(float(x) for x in start),
        sigma=float(sigma),
        covariance=tuple(tuple(1.0 if i == j else 0.0 for j in range(n)) for i in range(n)),
        path_sigma=tuple(0.0 for _ in range(n)),
        path_c=tuple(0.0 for _ in range(n)),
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
    n = len(state.mean)
    if parameters.dimension != n:
        raise ValueError("parameters.dimension must equal the length of state.mean")
    if len(solutions) != parameters.popsize:
        raise ValueError("number of solutions must equal parameters.popsize")
    if len(fitnesses) != parameters.popsize:
        raise ValueError("number of fitness values must equal parameters.popsize")
    for sol in solutions:
        if len(sol) != n:
            raise ValueError("every solution must have parameters.dimension coordinates")

    # Step 1: new evaluations count
    new_evaluations = state.evaluations + parameters.popsize

    # Step 2: new mean
    new_mean_vec = new_mean(solutions, fitnesses, parameters)
    y = [new_mean_vec[i] - state.mean[i] for i in range(n)]

    # Step 3: new path_sigma
    eigenvalues, basis = eigh(state.covariance)
    sqrt_inv_eigenvalues = [1.0 / sqrt(e) for e in eigenvalues]
    z = dot(basis, y)
    scaled_z = [z[i] * sqrt_inv_eigenvalues[i] for i in range(n)]
    cs_n = sqrt(parameters.cs * (2 - parameters.cs) * parameters.mueff)
    new_path_sigma = [
        (1 - parameters.cs) * state.path_sigma[i] + cs_n / state.sigma * scaled_z[i]
        for i in range(n)
    ]

    # Step 4: hsig
    norm_sq = sum(v * v for v in new_path_sigma)
    denominator = 1 - (1 - parameters.cs) ** (2 * new_evaluations / parameters.popsize)
    hsig = 1 if norm_sq / n / denominator < 2 + 4 / (n + 1) else 0

    # Step 5: new path_c
    cc_n = sqrt(parameters.cc * (2 - parameters.cc) * parameters.mueff)
    new_path_c = [
        (1 - parameters.cc) * state.path_c[i] + hsig * cc_n / state.sigma * y[i]
        for i in range(n)
    ]

    # Step 6: new covariance
    c1a = parameters.c1 * (1 - (1 - hsig) * parameters.cc * (2 - parameters.cc))
    # rank-one term
    outer = [new_path_c[i] * new_path_c[j] for i in range(n) for j in range(n)]
    rank_one = [outer[i * n + j] for i in range(n) for j in range(n)]
    # rank-mu term
    ranked_sols = ranked(solutions, fitnesses)
    diffs = [
        [ranked_sols[k][i] - state.mean[i] for i in range(n)]
        for k in range(parameters.mu)
    ]
    rank_mu = [
        0.0 for _ in range(n * n)
    ]
    for k in range(parameters.mu):
        w = parameters.weights[k]
        diff = diffs[k]
        for i in range(n):
            for j in range(n):
                rank_mu[i * n + j] += w * diff[i] * diff[j]
    for i in range(n):
        rank_mu[i * n + i] /= state.sigma ** 2

    # Combine terms
    cov = [
        [0.0 for _ in range(n)] for _ in range(n)
    ]
    for i in range(n):
        for j in range(n):
            base = (1 - c1a - parameters.cmu) * state.covariance[i][j]
            base += parameters.c1 * rank_one[i * n + j]
            base += parameters.cmu * rank_mu[i * n + j]
            cov[i][j] = base
    new_covariance = tuple(tuple(row) for row in cov)

    # Step 7: new sigma
    norm_sq_path = sum(v * v for v in new_path_sigma)
    exponent = min(1.0, parameters.cs / parameters.damps * (norm_sq_path / n - 1) / 2)
    new_sigma = state.sigma * exp(exponent)

    return State(
        mean=tuple(new_mean_vec),
        sigma=new_sigma,
        covariance=new_covariance,
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=new_evaluations
    )
