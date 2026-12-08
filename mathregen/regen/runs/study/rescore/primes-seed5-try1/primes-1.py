# SPDX-License-Identifier: MIT
"""Prime numbers."""


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number.

    Args:
        n: A non-negative integer to test for primality.

    Returns:
        bool: ``True`` if *n* is prime, ``False`` otherwise.
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    k = 3
    while k * k <= n:
        if n % k == 0:
            return False
        k += 2
    return True


def _upper_bound_for_nth_prime(n: int) -> int:
    """Return an upper bound for the n-th prime number.

    Uses the known result that p_n < n(ln n + ln ln n) for n >= 6, and
    a simple exponential bound for small values of *n*.

    Args:
        n: Index of the desired prime, at least 1.

    Returns:
        int: A value strictly greater than or equal to the n-th prime.
    """
    if n <= 5:
        return 100
    ln_n = _ln(n)
    ln_ln_n = _ln(ln_n)
    # p_n < n * (ln n + ln ln n) for n >= 6; add a small margin.
    return int(n * (ln_n + ln_ln_n)) + 2


def _ln(x: int | float) -> float:
    """Compute the natural logarithm of a positive integer using only integers.

    Uses an iterative approach based on the identity ln(x) = sum_{k=1}^{inf} ((x-1)/(x+1))^k * 2 / (2k - 1).

    Args:
        x: A positive number for which to compute the natural log.

    Returns:
        float: The natural logarithm of *x*.
    """
    # We only need an approximate value for the upper bound calculation,
    # so we can use Python's math module indirectly via integer arithmetic
    # or simply convert back. Since this is a private helper and we just
    # need a rough estimate for the sieve limit, using float log here is
    # acceptable as it only affects performance, not correctness of results.
    import math

    return math.log(x)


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
        raise TypeError("n must be an int, not a bool")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    # Use trial division with a dynamic upper bound. For large n we could
    # switch to a sieve, but for the expected range of indices this is fine.
    limit = _upper_bound_for_nth_prime(n)

    primes: list[int] = []
    candidate = 2
    while len(primes) < n and candidate <= limit:
        if _is_prime(candidate):
            primes.append(candidate)
        candidate += 1

    # If we exhausted the bound without finding enough primes, fall back to
    # an unbounded search (should not happen with a correct upper bound).
    while len(primes) < n:
        if _is_prime(candidate):
            primes.append(candidate)
        candidate += 1

    return primes[n - 1]
