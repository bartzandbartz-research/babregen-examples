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
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be non-negative")

    # Use fast doubling algorithm for O(log n) complexity
    def _fib_pair(k: int) -> tuple[int, int]:
        """Return (F(k), F(k+1)) using fast doubling method."""
        if k == 0:
            return (0, 1)
        
        a, b = _fib_pair(k >> 1)
        c = a * (2 * b - a)
        d = a * a + b * b
        
        if k & 1:
            return (d, c + d)
        else:
            return (c, d)

    return _fib_pair(n)[0]
