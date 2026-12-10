"""Prime numbers."""


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number.

    Uses trial division by 2 and odd numbers up to ``sqrt(n)``.

    Args:
        n: A positive integer to test.

    Returns:
        bool: True if *n* is prime, False otherwise.
    """
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    if n % 3 == 0:
        return n == 3
    f = 5
    while f * f <= n:
        if n % f == 0 or n % (f + 2) == 0:
            return False
        f += 6
    return True


def nth_prime(n: int) -> int:
    """Return the n-th prime number, counted from ``nth_prime(1) == 2``.

    The sequence is 2, 3, 5, 7, 11, ...: no prime is skipped.

    Args:
        n: Index of the prime, an ``int`` of at least 1.

    Returns:
        int: The n-th prime number.

    Raises:
        TypeError: If `n` is not an ``int``, or is a ``bool``.
        ValueError: If `n` is smaller than 1.

    Examples:
        ```{python}
        from mathregen.primes import nth_prime

        print([nth_prime(i) for i in range(1, 11)])
        # [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        ```
    """
    if isinstance(n, bool):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    count = 0
    candidate = 1
    while True:
        candidate += 1
        if _is_prime(candidate):
            count += 1
            if count == n:
                return candidate
