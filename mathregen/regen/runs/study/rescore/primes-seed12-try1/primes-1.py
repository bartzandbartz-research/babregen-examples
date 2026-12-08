# SPDX-License-Identifier: MIT
"""Prime numbers."""


def _sieve(limit: int) -> list[int]:
    """Return every prime up to *limit* via the Sieve of Eratosthenes.

    Args:
        limit: Upper bound (inclusive) for candidate primes.

    Returns:
        list[int]: Sorted list of primes in ``[2, limit]``.
    """
    if limit < 2:
        return []
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start : limit + 1 : step] = bytearray(len(range(start, limit + 1, step)))
    return [i for i in range(2, limit + 1) if sieve[i]]


def _upper_bound(n: int) -> int:
    """Return a provable upper bound on the *n*-th prime.

    For ``n >= 6`` we use the explicit Rosser–Schoenfeld bound
    ``p_n < n * (ln(n) + ln(ln(n)))``; for smaller *n* a safe constant suffices.

    Args:
        n: Index of the desired prime, at least 1.

    Returns:
        int: An integer upper bound on the *n*-th prime.
    """
    import math as _math

    if n <= 5:
        return 100
    ln_n = _math.log(n)
    ln_ln_n = _math.log(ln_n)
    # Use a small additive margin to be safe for edge cases.
    bound = int(n * (ln_n + ln_ln_n)) + 2
    return max(bound, 100)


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

    limit = _upper_bound(n)
    primes_list = _sieve(limit)
    # The sieve may return fewer primes than expected for very small n;
    # fall back to trial division if needed (should not happen with the bound).
    while len(primes_list) < n:
        limit *= 2
        primes_list = _sieve(limit)
    return primes_list[n - 1]
