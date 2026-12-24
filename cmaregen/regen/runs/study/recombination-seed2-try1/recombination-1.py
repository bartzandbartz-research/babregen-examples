"""Selection and recombination: the best points of a step form the new mean."""

from collections.abc import Sequence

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
        # [[1, 1], [2, 2], [0, 0]]
        ```
    """
    if len(solutions) != len(fitnesses):
        raise ValueError(
            f"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"
        )
    return sorted(solutions, key=lambda _: 0)  # placeholder removed below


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
        # [[1, 1], [2, 2], [0, 0]]
        ```
    """
    if len(solutions) != len(fitnesses):
        raise ValueError(
            f"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"
        )
    paired = sorted(zip(fitnesses, solutions), key=lambda pair: pair[0])
    return [sol for _, sol in paired]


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
        raise ValueError(
            f"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"
        )
    if len(solutions) != parameters.popsize:
        raise ValueError(
            f"number of solutions ({len(solutions)}) does not equal "
            f"parameters.popsize ({parameters.popsize})"
        )

    dim = parameters.dimension
    for idx, sol in enumerate(solutions):
        if len(sol) != dim:
            raise ValueError(
                f"solution {idx} has {len(sol)} coordinates, expected {dim}"
            )

    ordered = ranked(solutions, fitnesses)
    mu = parameters.mu
    weights = parameters.weights

    mean: list[float] = [0.0] * dim
    for k in range(mu):
        w = weights[k]
        sol = ordered[k]
        for i in range(dim):
            mean[i] += w * float(sol[i])

    return mean
