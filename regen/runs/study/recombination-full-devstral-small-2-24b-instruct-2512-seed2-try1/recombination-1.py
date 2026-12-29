"""Selection and recombination: the best points of a step form the new mean."""

from collections.abc import Sequence
from typing import cast

from cmaregen.parameters import StrategyParameters


def ranked(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]) -> list[Sequence[float]]:
    """Return the solutions in the order of their fitness, the smallest fitness first.

    The CMA-ES minimises, so the best solution is the first of the result. Solutions with
    equal fitness keep the order that they have in `solutions`. The arguments are not
    changed.

    Args:
        solutions: The points of one step.
        fitnesses: The value of the objective function for each point, in the same order.

    Returns:
        list: A new list with the same solutions, the best first.

    Raises:
        ValueError: If `solutions` and `fitnesses` differ in length.

    Examples:
        ```{python}
        from cmaregen.recombination import ranked

        print(ranked([[0, 0], [1, 1], [2, 2]], [5.0, 0.5, 3.0]))
        ```
    """
    if len(solutions) != len(fitnesses):
        raise ValueError("solutions and fitnesses have different lengths")
    indexed = sorted(
        ((fitness, i) for i, fitness in enumerate(fitnesses)),
        key=lambda x: (x[0], x[1]),
    )
    return [solutions[i] for _, i in indexed]


def new_mean(solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> list[float]:
    """Return the weighted mean of the `mu` best solutions of one step.

    The solutions are ranked as `ranked` does. Coordinate ``i`` of the result is the sum
    over ``k`` from 0 to ``parameters.mu - 1`` of ``parameters.weights[k]`` times
    coordinate ``i`` of the solution of rank ``k``. The other solutions do not count.

    Args:
        solutions: The points of one step, ``parameters.popsize`` sequences of
            ``parameters.dimension`` numbers.
        fitnesses: The value of the objective function for each point, in the same order.
        parameters: The strategy parameters; `mu`, `weights`, `popsize` and `dimension`
            are read.

    Returns:
        list[float]: The new mean, ``parameters.dimension`` numbers.

    Raises:
        ValueError: If `solutions` and `fitnesses` differ in length, if their number is
            not ``parameters.popsize``, or if a solution does not have
            ``parameters.dimension`` coordinates.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters
        from cmaregen.recombination import new_mean

        parameters = strategy_parameters(2, popsize=4)
        points = [[4, 0], [0, 0], [9, 9], [2, 2]]
        print(new_mean(points, [3.0, 1.0, 9.0, 2.0], parameters))
        ```
    """
    if len(solutions) != len(fitnesses):
        raise ValueError("solutions and fitnesses have different lengths")
    if len(solutions) != parameters.popsize:
        raise ValueError(f"solutions and fitnesses have {len(solutions)} entries, but popsize is {parameters.popsize}")
    dimension = parameters.dimension
    for sol in solutions:
        if len(sol) != dimension:
            raise ValueError(f"a solution has {len(sol)} coordinates, but dimension is {dimension}")

    ranked_sols = ranked(solutions, fitnesses)
    weights = parameters.weights
    mu = cast(int, len(weights))
    result: list[float] = []
    for i in range(dimension):
        total = 0.0
        for k in range(mu):
            total += weights[k] * ranked_sols[k][i]
        result.append(total)
    return result
