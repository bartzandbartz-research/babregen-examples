# SPDX-License-Identifier: MIT
"""Prime numbers."""


def _is_prime(candidate: int) -> bool:
    """Return whether *candidate* is a prime number.

    Uses trial division by odd divisors up to ``sqrt(candidate)``.  The caller has
    already ensured that *candidate* >= 2, so the special cases for 0, 1 and
    negative numbers are not handled here.

    Args:
        candidate: An integer of at least 2 to test for primality.

    Returns:
        bool: ``True`` if *candidate* is prime, ``False`` otherwise.
    """
    if candidate < 2:
        return False
    if candidate == 2 or candidate == 3:
        return True
    if candidate % 2 == 0:
        return False
    root = int(candidate**0.5) + 1
    divisor = 3
    while divisor <= root:
        if candidate % divisor == 0:
            return False
        divisor += 2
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
        raise TypeError(f"n must be an int, not bool (got {n!r})")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    if n == 1:
        return 2

    # Start from the first odd prime and test candidates in order.
    count = 1  # primes found so far (we already "know" about 2)
    candidate = 3
    while True:
        if _is_prime(candidate):
            count += 1
            if count == n:
                return candidate
        candidate += 2
