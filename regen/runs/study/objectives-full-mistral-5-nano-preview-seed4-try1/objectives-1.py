"""Test functions for an optimiser: each maps a point to a number that is to be minimised."""

from collections.abc import Sequence

__all__ = ["sphere", "elli", "tablet", "rosenbrock"]


def sphere(x: Sequence[float]) -> float:
    """Return the sum of the squares of the coordinates of `x`.

    The minimum is 0 at the origin.

    Args:
        x: The point, a sequence of at least one number.

    Returns:
        float: ``x[0]**2 + x[1]**2 + ...``.

    Raises:
        ValueError: If `x` is empty.

    Examples:
        ```{python}
        from cmaregen.objectives import sphere

        print(sphere([3, 4]))
        ```
    """
    if len(x) == 0:
        raise ValueError("x must contain at least one coordinate")
    return sum((coordinate**2 for coordinate in x), 0.0)


def elli(x: Sequence[float]) -> float:
    """Return the value of the ellipsoid function at `x`.

    Coordinate ``i`` of ``n`` has the weight ``1e6 ** (i / (n - 1))``: the first weight is
    1, the last is 1e6, and the value is the sum of ``weight * x[i]**2``. The minimum is 0
    at the origin.

    Args:
        x: The point, a sequence of at least two numbers.

    Returns:
        float: The weighted sum of the squares.

    Raises:
        ValueError: If `x` has fewer than two coordinates.

    Examples:
        ```{python}
        from cmaregen.objectives import elli

        print(elli([1, 1, 1]))
        ```
    """
    n = len(x)
    if n < 2:
        raise ValueError("x must contain at least two coordinates")
    denominator = n - 1
    return sum(
        (
            1e6 ** (index / denominator) * coordinate**2
            for index, coordinate in enumerate(x)
        ),
        0.0,
    )


def tablet(x: Sequence[float]) -> float:
    """Return the value of the tablet function at `x`.

    The first coordinate has the weight 1e6 and every other coordinate the weight 1; the
    value is the sum of ``weight * x[i]**2``. The minimum is 0 at the origin.

    Args:
        x: The point, a sequence of at least one number.

    Returns:
        float: ``1e6 * x[0]**2 + x[1]**2 + ...``.

    Raises:
        ValueError: If `x` is empty.

    Examples:
        ```{python}
        from cmaregen.objectives import tablet

        print(tablet([1, 2]))
        ```
    """
    if len(x) == 0:
        raise ValueError("x must contain at least one coordinate")
    return sum(
        (
            (1e6 if index == 0 else 1.0) * coordinate**2
            for index, coordinate in enumerate(x)
        ),
        0.0,
    )


def rosenbrock(x: Sequence[float]) -> float:
    """Return the value of the Rosenbrock function at `x`.

    The value is the sum over ``i`` from 0 to ``n - 2`` of
    ``100 * (x[i]**2 - x[i + 1])**2 + (x[i] - 1)**2``. The minimum is 0 at the point whose
    coordinates are all 1.

    Args:
        x: The point, a sequence of at least two numbers.

    Returns:
        float: The value of the function.

    Raises:
        ValueError: If `x` has fewer than two coordinates.

    Examples:
        ```{python}
        from cmaregen.objectives import rosenbrock

        print(rosenbrock([1, 1, 1]), rosenbrock([0, 0]))
        ```
    """
    n = len(x)
    if n < 2:
        raise ValueError("x must contain at least two coordinates")
    return sum(
        (
            100 * (x[index] ** 2 - x[index + 1]) ** 2
            + (x[index] - 1) ** 2
            for index in range(n - 1)
        ),
        0.0,
    )
