"""The CMA-ES as a loop: sample points, evaluate them, update the state, until a stop."""


import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from cmaregen.linalg import dot, eigh
from cmaregen.parameters import StrategyParameters, strategy_parameters
from cmaregen.update import State, initial_state, tell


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


def ask(state: State, parameters: StrategyParameters, rng: random.Random) -> list[list[float]]:
    """Sample the points of one step from the distribution of `state`.

    A point is ``mean + sigma * B * (sqrt(d) * z)``: ``d`` are the eigenvalues and ``B``
    is the basis of the covariance matrix as `cmaregen.linalg.eigh` returns them, the
    product of ``sqrt(d)`` and ``z`` is taken coordinate by coordinate, and ``z`` holds N
    standard normal numbers. Every such number is one call ``rng.normalvariate(0, 1)``,
    and `rng` is used for nothing else: N calls for each point, the points one after the
    other.

    Args:
        state: The current state.
        parameters: The strategy parameters; `popsize` is read.
        rng: The source of the random numbers, for example ``random.Random(1)``.

    Returns:
        list[list[float]]: ``parameters.popsize`` points of N floats.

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
    eigenvalues, basis = eigh(state.covariance)
    roots = [math.sqrt(value) for value in eigenvalues]
    dimension = len(state.mean)
    points = []

    for _ in range(parameters.popsize):
        draws = [rng.normalvariate(0, 1) for _ in range(dimension)]
        scaled_draws = [
            root * draw for root, draw in zip(roots, draws)
        ]
        displacement = dot(basis, scaled_draws)
        points.append([
            state.mean[i] + state.sigma * displacement[i]
            for i in range(dimension)
        ])

    return points


def fmin(
    objective: Callable[[list[float]], float],
    start: Sequence[float],
    sigma: float,
    *,
    seed: int = 1,
    popsize: int | None = None,
    ftarget: float | None = None,
    maxfevals: int | None = None,
) -> Result:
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
    state = initial_state(start, sigma)
    parameters = strategy_parameters(len(state.mean), popsize)
    population_size = parameters.popsize
    dimension = len(state.mean)

    if maxfevals is None:
        maxfevals = int(
            100 * population_size
            + 150 * (dimension + 3) ** 2 * population_size ** 0.5
        )

    rng = random.Random(seed)
    best_x: tuple[float, ...] | None = None
    best_f = math.inf
    evaluations = 0
    iterations = 0

    while True:
        points = ask(state, parameters, rng)
        fitnesses = []

        for point in points:
            value = objective(point)
            fitnesses.append(value)
            candidate = tuple(point)
            if (
                best_x is None
                or value < best_f
                or (value == best_f and candidate < best_x)
            ):
                best_x = candidate
                best_f = value

        step_best = min(fitnesses)
        step_worst = max(fitnesses)
        iterations += 1
        evaluations += population_size
        state = tell(state, points, fitnesses, parameters)

        if ftarget is not None and step_best <= ftarget:
            stop = "ftarget"
        elif evaluations >= maxfevals:
            stop = "maxfevals"
        else:
            eigenvalues, _ = eigh(state.covariance)
            largest = eigenvalues[-1]
            smallest = eigenvalues[0]

            if largest > 1e14 * smallest:
                stop = "condition"
            elif step_worst - step_best < 1e-12:
                stop = "tolfun"
            elif state.sigma * math.sqrt(largest) < 1e-11:
                stop = "tolx"
            else:
                continue

        break

    if best_x is None:
        raise RuntimeError("the loop did not evaluate a point")

    return Result(
        x=best_x,
        f=float(best_f),
        evaluations=evaluations,
        iterations=iterations,
        stop=stop,
    )
