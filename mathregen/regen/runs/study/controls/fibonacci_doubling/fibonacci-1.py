"""Fibonacci numbers."""

__all__ = ["fibonacci"]


def _pair(n: int) -> tuple[int, int]:
    """Return (F(n), F(n + 1)) by fast doubling."""
    if n == 0:
        return 0, 1
    a, b = _pair(n // 2)
    c = a * (2 * b - a)
    d = a * a + b * b
    return (d, c + d) if n % 2 else (c, d)


def fibonacci(n: int) -> int:
    """Return the n-th Fibonacci number, counted from ``fibonacci(0) == 0``.

    Args:
        n: Index of the number, an ``int`` that is not negative.

    Returns:
        int: The n-th Fibonacci number.

    Raises:
        TypeError: If `n` is not an ``int``, or is a ``bool``.
        ValueError: If `n` is negative.
    """
    if type(n) is not int:
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if n < 0:
        raise ValueError(f"n must not be negative, got {n}")
    return _pair(n)[0]
