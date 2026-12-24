"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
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
    if len(start) == 0:
        raise ValueError("the start has no coordinates")
    if not sigma > 0:
        raise ValueError(f"sigma must be positive, got {sigma}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    covariance = tuple(tuple(row) for row in eye(dimension))
    zero = tuple(0.0 for _ in range(dimension))

    return State(
        mean=mean,
        sigma=float(sigma),
        covariance=covariance,
        path_sigma=zero,
        path_c=zero,
        evaluations=0,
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
    n = len(state.mean)

    # Validate dimension consistency with parameters
    if parameters.dimension != n:
        raise ValueError(
            f"parameters dimension {parameters.dimension} does not match "
            f"state mean length {n}"
        )

    # Validate solution count matches popsize
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions, got {len(solutions)}"
        )

    # Validate fitnesses count matches solutions count
    if len(fitnesses) != len(solutions):
        raise ValueError(
            f"solutions and fitnesses differ in length: "
            f"{len(solutions)} vs {len(fitnesses)}"
        )

    # Validate each solution has the right dimension
    for k, sol in enumerate(solutions):
        if len(sol) != n:
            raise ValueError(
                f"solution {k} has length {len(sol)}, expected {n}"
            )

    evaluations = state.evaluations + parameters.popsize
    mean_list = new_mean(solutions, fitnesses, parameters)
    y = minus(mean_list, list(state.mean))

    # Compute C**(-1/2) * y using eigendecomposition of covariance matrix
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    inv_sqrt_diag = [1.0 / math.sqrt(ev) if ev > 0 else 0.0 for ev in eigenvalues]

    # C**(-1/2) * y: first multiply by B^T, then scale by 1/sqrt(eigenvalues), then B
    z_bt = dot(basis, y, transpose=True)
    z_scaled = [inv_sqrt_diag[i] * z_bt[i] for i in range(n)]
    z = dot(basis, z_scaled)

    # Update path_sigma: (1 - cs) * old + sqrt(cs*(2-cs)*mueff)/sigma * z
    cs_factor = math.sqrt(parameters.cs * (2.0 - parameters.cs) * parameters.mueff) / state.sigma
    new_path_sigma = [
        (1.0 - parameters.cs) * float(state.path_sigma[i]) + cs_factor * float(z[i])
        for i in range(n)
    ]

    # Compute hsig: 1 if ||new_path_sigma||^2 is small enough, else 0
    psq = sum(v * v for v in new_path_sigma)
    factor = evaluations / parameters.popsize
    denominator = 1.0 - (1.0 - parameters.cs) ** (2.0 * factor)

    if denominator > 0:
        hsig_check = psq / n / denominator < 2.0 + 4.0 / (n + 1.0)
    else:
        hsig_check = False

    hsig = 1.0 if hsig_check else 0.0

    # Update path_c: (1 - cc) * old + hsig * sqrt(cc*(2-cc)*mueff)/sigma * y
    cc_factor = math.sqrt(parameters.cc * (2.0 - parameters.cc) * parameters.mueff) / state.sigma
    new_path_c = [
        (1.0 - parameters.cc) * float(state.path_c[i]) + hsig * cc_factor * float(y[i])
        for i in range(n)
    ]

    # Update covariance matrix
    c1a = parameters.c1 * (1.0 - (1.0 - hsig) * parameters.cc * (2.0 - parameters.cc))
    coeff_old = 1.0 - c1a - parameters.cmu
    old_cov = [list(row) for row in state.covariance]

    # Build the rank-one update: path_c * path_c^T, scaled by c1
    covariance_matrix = [
        [coeff_old * float(old_cov[i][j]) + parameters.c1 * new_path_c[i] * new_path_c[j]
         for j in range(n)]
        for i in range(n)
    ]

    # Build the rank-mu update: sum of weights[k] * d_k * d_k^T / sigma^2
    ranked_solutions = sorted(
        zip(solutions, fitnesses), key=lambda pair: pair[1]
    )[: parameters.mu]

    for k in range(parameters.mu):
        sol = [float(v) for v in ranked_solutions[k][0]]
        d_k = minus(sol, mean_list)
        wk = float(parameters.weights[k])
        for i in range(n):
            for j in range(n):
                covariance_matrix[i][j] += (
                    parameters.cmu * wk * d_k[i] * d_k[j] / (state.sigma ** 2)
                )

    # Enforce symmetry: use the mean of C[i][j] and C[j][i]
    for i in range(n):
        for j in range(i + 1, n):
            avg = 0.5 * (covariance_matrix[i][j] + covariance_matrix[j][i])
            covariance_matrix[i][j] = avg
            covariance_matrix[j][i] = avg

    # Update step size: sigma * exp(min(1, cs/damps * (||path_sigma||^2/N - 1) / 2))
    exponent_arg = parameters.cs / parameters.damps * (psq / n - 1.0) / 2.0
    new_sigma = state.sigma * math.exp(min(1.0, exponent_arg))

    return State(
        mean=tuple(mean_list),
        sigma=new_sigma,
        covariance=tuple(tuple(row) for row in covariance_matrix),
        path_sigma=tuple(new_path_sigma),
        path_c=tuple(new_path_c),
        evaluations=evaluations,
    )
