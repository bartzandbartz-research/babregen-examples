"""Prime numbers."""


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
        # [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        ```
    """
    if type(n) is not int:
        raise TypeError(f"n must be an int, got {type(n).__name__!r}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    # Upper bound for the sieve.  For k >= 6 the inequality holds:
    #   p_k < k * (ln(k) + ln(ln(k))).
    # It is checked so that a very small n still gets a safe limit.
    import math

    if n <= 5:
        limit = 15
    else:
        log_k = math.log(n)
        limit = int(n * (log_k + math.log(log_k))) + 2

    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = sieve[1] = 0

    i = 2
    while i * i <= limit:
        if sieve[i]:
            start = i * i
            for j in range(start, limit + 1, i):
                sieve[j] = 0
        i += 1

    count = 0
    for candidate in range(2, limit + 1):
        if sieve[candidate]:
            count += 1
            if count == n:
                return candidate

    # Should be unreachable because of the upper-bound estimate above.
    raise RuntimeError(f"upper bound {limit} was too small for n={n}")
