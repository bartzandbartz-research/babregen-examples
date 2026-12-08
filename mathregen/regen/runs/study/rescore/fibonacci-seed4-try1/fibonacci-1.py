# SPDX-License-Identifier: MIT
"""Fibonacci numbers."""


def fibonacci(n: int) -> int:
    """Return the n-th Fibonacci number, counted from ``fibonacci(0) == 0``.

    The sequence is 0, 1, 1, 2, 3, 5, 8, ...: every value is the sum of the two before
    it. The result is exact for every index, because only integers are added.

    Args:
        n: Index of the number, an ``int`` that is not negative.

    Returns:
        int: The n-th Fibonacci number.

    Raises:
        TypeError: If `n` is not an ``int``, or is a ``bool``.
        ValueError: If `n` is negative.

    Examples:
        ```{python}
        from mathregen.fibonacci import fibonacci

        print([fibonacci(n) for n in range(10)])
        ```
    """
    if isinstance(n, bool):
        raise TypeError(f"n must be an int, not a bool; got {type(n).__name__}")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if n < 0:
        raise ValueError(f"n must not be negative, but is {n}")

    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
