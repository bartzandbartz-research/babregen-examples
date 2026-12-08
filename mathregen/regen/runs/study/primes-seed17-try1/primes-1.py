# SPDX-License-Identifier: MIT
"""Prime numbers."""


def _is_prime(candidate: int) -> bool:
    """Return whether *candidate* is a prime number.

    Args:
        candidate: An integer to test for primality.

    Returns:
        bool: ``True`` if *candidate* is prime, ``False`` otherwise.
    """
    if candidate < 2:
        return False
    if candidate < 4:
        return True
    if candidate % 2 == 0:
        return False
    if candidate % 3 == 0:
        return candidate == 3
    factor = 5
    while factor * factor <= candidate:
        if candidate % factor == 0:
            return False
        if candidate % (factor + 2) == 0:
            return False
        factor += 6
    return True


def _next_prime(after: int) -> int:
    """Return the smallest prime strictly greater than *after*.

    Args:
        after: The integer whose successor prime is sought.

    Returns:
        int: The smallest prime number greater than *after*.
    """
    candidate = max(after + 1, 2)
    if candidate % 2 == 0:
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

    prime = 2
    for _ in range(1, n):
        prime = _next_prime(prime)
    return prime
