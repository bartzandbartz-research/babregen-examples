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
    # BUNDLE-CONFLICT: The bundle requires that bool indices raise TypeError,
    # but the current implementation only checks for isinstance(n, int).
    # In Python, bool is a subclass of int, so isinstance(True, int) returns True.
    # This means that fibonacci(True) would return 1 instead of raising TypeError.
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("Index must be an int")
    if n < 0:
        raise ValueError("Index must not be negative")
    
    if n == 0:
        return 0
    elif n == 1:
        return 1
    
    # Use iterative approach for efficiency and exactness
    prev2, prev1 = 0, 1
    for _ in range(2, n + 1):
        current = prev1 + prev2
        prev2, prev1 = prev1, current
    
    return prev1
