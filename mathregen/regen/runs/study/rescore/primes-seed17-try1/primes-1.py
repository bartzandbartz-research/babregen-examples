"""Prime numbers."""


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number.

    Args:
        n: A positive integer to test for primality.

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
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def _next_prime(after: int) -> int:
    """Return the smallest prime strictly greater than *after*.

    Args:
        after: The integer below which to search.

    Returns:
        int: The next prime after *after*.
    """
    candidate = after + 1 if after >= 2 else 2
    if candidate == 4:
        return 5
    # Ensure we start from an odd number (except when starting at 2).
    if candidate > 2 and candidate % 2 == 0:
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
        raise TypeError(f"n must be an int, got {type(n).__name__!r}")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__!r}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    if n == 1:
        return 2

    prime = 2
    for _ in range(1, n):
        prime = _next_prime(prime)
    return prime
