# SPDX-License-Identifier: MIT
"""Prime numbers."""


def _is_prime(candidate: int) -> bool:
    """Return whether *candidate* is a prime number.

    Args:
        candidate: A positive integer to test for primality.

    Returns:
        bool: ``True`` if *candidate* is prime, ``False`` otherwise.
    """
    if candidate < 2:
        return False
    if candidate == 2 or candidate == 3:
        return True
    if candidate % 2 == 0 or candidate % 3 == 0:
        return False
    divisor = 5
    while divisor * divisor <= candidate:
        if candidate % divisor == 0 or candidate % (divisor + 2) == 0:
            return False
        divisor += 6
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

        print([nth_prime(n) for n in range(1, 11)])
        ```
    """
    if isinstance(n, bool):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    count = 0
    candidate = 2
    while True:
        if _is_prime(candidate):
            count += 1
            if count == n:
                return candidate
        candidate += 1
