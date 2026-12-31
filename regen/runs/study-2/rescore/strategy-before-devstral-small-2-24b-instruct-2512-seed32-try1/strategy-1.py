"""The CMA-ES as a loop: sample points, evaluate them, update the state, until a stop."""

from dataclasses import dataclass
from random import Random
from typing import Callable, Sequence

import cmaregen.linalg as linalg
import cmaregen.parameters as parameters
import cmaregen.update as update

@dataclass(frozen=True)
class Result:
    """The outcome of `fmin`.

    Args:
        x: The best point that was evaluated, a ``tuple`` of floats.
        f: Its value of the objective function.
        evaluations: Number of calls of the objective function.
        iterations: Number of steps.
        stop: Why the loop ended: ``"ftarget"``, ``"maxfevals"``, ``"tolfun"``,
            ``"tolx"`` or ``"condition"``.

    Examples:
        ```{python}
        from cmaregen.objectives import sphere
        from cmaregen.strategy import fmin

        result = fmin(sphere, [1.0, 1.0], 0.5, seed=1, ftarget=1e-6)
        print(result.stop, result.f <= 1e-6)
        ```
    """
    x: tuple[float, ...]
    f: float
    evaluations: int
    iterations: int
    stop: str

def ask(state: update.State, strategy_params: parameters.StrategyParameters, rng: Random) -> list[list[float]]:
    """Sample the points of one step from the distribution of `state`.

    A point is ``mean + sigma * B * (sqrt(d) * z)``: ``d`` are the eigenvalues and ``B``
    is the basis of the covariance matrix as `cmaregen.linalg.eigh` returns them, the
    product of ``sqrt(d)`` and ``z`` is taken coordinate by coordinate, and ``z`` holds N
    standard normal numbers. Every such number is one call ``rng.normalvariate(0, 1)``,
    and `rng` is used for nothing else: N calls for each point, the points one after the
    other.

    Args:
        state: The current state.
        strategy_params: The strategy parameters; `popsize` is read.
        rng: The source of the random numbers, for example ``random.Random(1)``.

    Returns:
        list[list[float]]: ``strategy_params.popsize`` points of N floats.

    Examples:
        ```{python}
        import random

        from cmaregen.parameters import strategy_parameters
        from cmaregen.strategy import ask
        from cmaregen.update import initial_state

        points = ask(initial_state([0, 0], 1), strategy_parameters(2), random.Random(1))
        print(len(points), len(points[0]))
        ```
    """
    dimension = strategy_params.dimension
    popsize = strategy_params.popsize

    # Compute sqrt(d) * B^T
    eigenvalues, basis = linalg.eigh(state.covariance)
    sqrt_d = [e ** 0.5 for e in eigenvalues]
    scaled_basis = [[sqrt_d[i] * basis[i][j] for i in range(dimension)] for j in range(dimension)]

    # Sample points
    points = []
    for _ in range(popsize):
        draws = [rng.normalvariate(0, 1) for _ in range(dimension)]
        point = linalg.plus(state.mean, [state.sigma * sum(scaled_basis[i][j] * draws[j] for j in range(dimension)) for i in range(dimension)])
        points.append(point)

    return points

def fmin(objective: Callable[[list[float]], float], start: Sequence[float], sigma: float, *, seed: int = 1,
         popsize: int | None = None, ftarget: float | None = None, maxfevals: int | None = None) -> Result:
    """Minimise `objective` with the CMA-ES, from `start` with the step size `sigma`.

    Each step samples ``popsize`` points with `ask` from ``random.Random(seed)``, calls
    `objective` once for each point in their order, and updates the state with
    `cmaregen.update.tell`. After a step the loop ends with the first reason of this list
    that holds:

    - ``"ftarget"``: `ftarget` is given and the best value of the step is at most it;
    - ``"maxfevals"``: at least `maxfevals` points were evaluated;
    - ``"condition"``: the largest eigenvalue of the covariance matrix is more than 1e14
      times the smallest;
    - ``"tolfun"``: the worst and the best value of the step differ by less than 1e-12;
    - ``"tolx"``: ``sigma * sqrt(largest eigenvalue)`` is smaller than 1e-11.

    Args:
        objective: The function to minimise; it gets a point as a list of floats.
        start: The first mean, a sequence of at least one number.
        sigma: The first step size, a positive number.
        seed: The seed of the random numbers. Equal arguments give an equal result.
        popsize: Number of points for each step, or ``None`` for the default of
            `cmaregen.parameters.strategy_parameters`.
        ftarget: A value of the objective that is good enough, or ``None``.
        maxfevals: The budget of evaluations, or ``None`` for
            ``int(100 * popsize + 150 * (N + 3)**2 * popsize**0.5)``.

    Returns:
        Result: The best point of all steps, its value, the counts and the reason.

    Raises:
        TypeError: As `cmaregen.parameters.strategy_parameters` for `popsize`.
        ValueError: If `start` is empty, `sigma` is not positive or `popsize` is smaller
            than 2.

    Examples:
        ```{python}
        from cmaregen.objectives import rosenbrock
        from cmaregen.strategy import fmin

        result = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1)
        print([round(value, 4) for value in result.x], result.stop)
        ```
    """
    # Validate arguments
    if not start:
        raise ValueError("start must be a non-empty sequence")
    if sigma <= 0:
        raise ValueError("sigma must be positive")

    # Get strategy parameters
    strategy_params = parameters.strategy_parameters(len(start), popsize)

    if maxfevals is None:
        N = len(start)
        maxfevals = int(100 * strategy_params.popsize + 150 * (N + 3)**2 * strategy_params.popsize**0.5)

    # Initialize state and tracking
    rng = Random(seed)
    state = update.initial_state(start, sigma)
    best_f = float('inf')
    best_x = None

    evaluations = 0
    iterations = 0

    while True:
        # Ask for points and evaluate
        points = ask(state, strategy_params, rng)
        fitnesses = [objective(point) for point in points]
        evaluations += len(points)

        # Track best solution
        for point, fitness in zip(points, fitnesses):
            if fitness < best_f:
                best_f = fitness
                best_x = tuple(point)

        # Check stopping conditions
        if ftarget is not None and min(fitnesses) <= ftarget:
            stop = "ftarget"
            break

        if evaluations >= maxfevals:
            stop = "maxfevals"
            break

        # Check condition on eigenvalues
        eigenvalues, _ = linalg.eigh(state.covariance)
        if max(eigenvalues) > 1e14 * min(eigenvalues):
            stop = "condition"
            break

        # Check tolfun
        if max(fitnesses) - min(fitnesses) < 1e-12:
            stop = "tolfun"
            break

        # Check tolx
        if sigma * max(eigenvalues)**0.5 < 1e-11:
            stop = "tolx"
            break

        # Update state
        state = update.tell(state, points, fitnesses, strategy_params)
        iterations += 1

    return Result(
        x=best_x,
        f=best_f,
        evaluations=evaluations,
        iterations=iterations,
        stop=stop
    )
