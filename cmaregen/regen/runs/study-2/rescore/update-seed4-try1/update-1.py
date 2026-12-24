"""The state of a CMA-ES and its update from the points of one step."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from cmaregen.linalg import dot, eigh, minus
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
        raise ValueError("start must have at least one coordinate")
    if not (sigma > 0):
        raise ValueError(f"the step size must be positive, got {sigma!r}")

    dimension = len(start)
    mean = tuple(float(value) for value in start)
    sigma_f = float(sigma)
    covariance = _identity(dimension)
    zeros = (0.0,) * dimension
    return State(
        mean=mean,
        sigma=sigma_f,
        covariance=covariance,
        path_sigma=zeros,
        path_c=zeros,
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
    _check_fit(state, solutions, fitnesses, parameters)

    n = parameters.dimension
    popsize = parameters.popsize
    mu = parameters.mu
    weights = parameters.weights
    mueff = parameters.mueff
    cc = parameters.cc
    cs = parameters.cs
    c1 = parameters.c1
    cmu = parameters.cmu
    damps = parameters.damps

    evaluations = state.evaluations + popsize

    # --- Mean and the move away from it -----------------------------------
    mean_list = new_mean(solutions, fitnesses, parameters)
    y = minus(mean_list, list(state.mean))  # y = new_mean - old_mean

    # --- Step size path --------------------------------------------------
    eigenvalues, basis = eigh([list(row) for row in state.covariance])
    inverse_sqrt_eigenvalues = [1.0 / math.sqrt(value) for value in eigenvalues]

    # z = C**(-1/2) * y  with C = B diag(eig) B^T, so
    # C**(-1/2) = B diag(1/sqrt(eig)) B^T.
    projected = _apply_basis(basis, y, transpose=True)
    scaled_projected = [value * inv for value, inv in zip(projected, inverse_sqrt_eigenvalues)]
    z = _apply_basis(basis, scaled_projected, transpose=False)

    cs_factor = math.sqrt(cs * (2 - cs) * mueff) / state.sigma
    old_path_sigma = list(state.path_sigma)
    new_path_sigma_list = [
        (1 - cs) * old + cs_factor * value for old, value in zip(old_path_sigma, z)
    ]

    # --- hsig and the covariance path -------------------------------------
    norm_sq_path_sigma = sum(value * value for value in new_path_sigma_list)
    denominator = 1 - (1 - cs) ** (2 * evaluations / popsize)
    if denominator <= 0:
        hsig = 0.0
    else:
        threshold = 2 + 4 / (n + 1)
        hsig = 1.0 if norm_sq_path_sigma / n / denominator < threshold else 0.0

    cc_factor = math.sqrt(cc * (2 - cc) * mueff) / state.sigma
    old_path_c = list(state.path_c)
    new_path_c_list = [
        (1 - cc) * old + hsig * cc_factor * value for old, value in zip(old_path_c, y)
    ]

    # --- Covariance matrix ------------------------------------------------
    c1a = c1 * (1 - (1 - hsig) * cc * (2 - cc))
    scale_old_covariance = 1 - c1a - cmu
    old_covariance = [list(row) for row in state.covariance]

    new_covariance_list: list[list[float]] = []
    for i in range(n):
        row = [scale_old_covariance * value for value in old_covariance[i]]
        new_covariance_list.append(row)

    # Rank-one update with the new path of the covariance matrix.
    for i in range(n):
        coefficient_i = c1 * new_path_c_list[i]
        row = new_covariance_list[i]
        for j in range(i, n):
            value = coefficient_i * new_path_c_list[j]
            row[j] += value
            if j != i:
                new_covariance_list[j][i] += value

    # Rank-mu update with the mu best points. The steps are measured from the old mean.
    inverse_sigma_sq = 1 / (state.sigma * state.sigma)

    # purecma does not re-sort for the rank-mu term: it takes the first `mu` entries of
    # `solutions`, in their original order, and multiplies each by weights[k]. Sorting
    # them again would change which point gets which weight.
    for k in range(mu):
        solution = solutions[k]
        weight = weights[k]
        step_k = minus(list(solution), list(state.mean))
        for i in range(n):
            coefficient_i = cmu * weight * inverse_sigma_sq * step_k[i]
            row = new_covariance_list[i]
            for j in range(i, n):
                value = coefficient_i * step_k[j]
                row[j] += value
                if j != i:
                    new_covariance_list[j][i] += value

    # --- Step size --------------------------------------------------------
    exponent_argument = cs / damps * (norm_sq_path_sigma / n - 1) / 2
    sigma = state.sigma * math.exp(min(1.0, exponent_argument))

    return State(
        mean=tuple(float(value) for value in mean_list),
        sigma=float(sigma),
        covariance=_rows_to_tuples(new_covariance_list),
        path_sigma=_to_float_tuple(new_path_sigma_list),
        path_c=_to_float_tuple(new_path_c_list),
        evaluations=evaluations,
    )


def _check_fit(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> None:
    """Raise ValueError when the state, the points or the parameters do not fit."""
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} solutions for this step, got {len(solutions)}"
        )
    if len(fitnesses) != parameters.popsize:
        raise ValueError(
            f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
        )

    n = parameters.dimension
    if len(state.mean) != n:
        raise ValueError(
            f"the state has dimension {len(state.mean)}, but the parameters use {n}"
        )
    for solution in solutions:
        if len(solution) != n:
            raise ValueError(f"every solution must have {n} coordinates")


def _identity(dimension: int) -> tuple[tuple[float, ...], ...]:
    """Return the identity matrix as a tuple of tuples."""
    return _rows_to_tuples(_eye_list(dimension))


def _eye_list(dimension: int) -> list[list[float]]:
    """Return the identity matrix as a list of lists."""
    if dimension < 1:
        raise ValueError(f"the dimension must be positive, got {dimension}")
    return [[1.0 if i == j else 0.0 for j in range(dimension)] for i in range(dimension)]


def _rows_to_tuples(matrix: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    """Return a matrix as nested tuples of floats."""
    return tuple(_to_float_tuple(row) for row in matrix)


def _to_float_tuple(values: Sequence[float]) -> tuple[float, ...]:
    """Return one sequence of numbers as a tuple of floats."""
    return tuple(float(value) for value in values)


def _apply_basis(basis: Sequence[Sequence[float]], vector: Sequence[float], transpose: bool) -> list[float]:
    """Apply ``B`` or ``B^T`` to a vector.

    Args:
        basis: The eigenvectors as columns, given as rows of the matrix.
        vector: A vector whose length fits `basis`.
        transpose: Whether ``B^T`` is applied instead of ``B``.

    Returns:
        list[float]: The product with one coordinate for each row or column used.

    Raises:
        ValueError: If the length of `vector` does not fit `basis`.
    """
    if transpose:
        return dot(basis, vector, transpose=True)
    return dot(basis, vector, transpose=False)
