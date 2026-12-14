"""Prime numbers."""


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number.

    Uses trial division by 2 and odd integers up to ``sqrt(n)``.

    Args:
        n: A non-negative integer to test.

    Returns:
        bool: True if *n* is prime, False otherwise.
    """
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def _next_prime(after: int) -> int:
    """Return the smallest prime strictly greater than *after*.

    Args:
        after: A non-negative integer bound.

    Returns:
        int: The next prime number after *after*.
    """
    candidate = after + 1
    if candidate == 4:
        return 5
    if candidate <= 2:
        candidate = 2
    elif candidate % 2 == 0:
        candidate += 1
    while not _is_prime(candidate):
        candidate += 2
    return candidate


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

        print([nth_prime(n) for n in range(1, 11)])
        ```
    """
    if isinstance(n, bool):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    prime = 1
    for _ in range(n):
        prime = _next_prime(prime)
    return prime
