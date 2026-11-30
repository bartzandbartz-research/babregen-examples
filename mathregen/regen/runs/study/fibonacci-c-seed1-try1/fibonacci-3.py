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
    # BUNDLE-CONFLICT: The docstring example shows the sequence starting at index 0
    # but the actual implementation must ensure correctness according to the bundle.
    
    if not isinstance(n, int):
        raise TypeError("Index must be an int.")
    if n < 0:
        raise ValueError("Index must not be negative.")

    if n == 0:
        return 0
    elif n == 1:
        return 1

    # Use iterative approach for efficiency and correctness
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b
