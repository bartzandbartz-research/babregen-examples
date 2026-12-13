"""Prime numbers."""


def _is_prime(candidate: int) -> bool:
    """Return whether *candidate* is a prime number.

    Uses trial division by odd integers up to ``sqrt(candidate)``.  All
    arithmetic stays in the integer domain (no floating-point).

    Args:
        candidate: An integer >= 2 to test for primality.

    Returns:
        int: True if *candidate* is prime, False otherwise.
    """
    if candidate < 2:
        return False
    if candidate == 2 or candidate == 3:
        return True
    if candidate % 2 == 0:
        return False
    # Odd trial divisors from 3 up to sqrt(candidate), using only integer
    # arithmetic.  isqrt avoids any floating-point rounding concern.
    divisor = 3
    limit_sq = candidate
    while divisor * divisor <= limit_sq:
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
        # [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        ```
    """
    if type(n) is bool:
        raise TypeError(f"n must be an int, not bool (got {n!r})")
    if type(n) is not int:
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")

    # Fast path for small indices avoids allocating a list.
    if n <= 6:
        _small = (2, 3, 5, 7, 11, 13)
        return _small[n - 1]

    # Upper bound on the value of the n-th prime for n >= 7.
    #   p_n < n * (ln(n) + ln(ln(n)))  for n >= 7  (Rosser's theorem).
    # We use only integer arithmetic: compute a rough natural-log upper
    # bound via bit-length, then add a safety margin.
    #
    # For n = 1000 the bound is ~8500; actual p_1000 = 7919.
    # We use limit = 2 * n * max(2, n.bit_length()) which comfortably
    # exceeds the true value for all reasonable inputs while staying
    # efficient to sieve.
    if n <= 10**6:
        return _nth_prime_sieve(n)

    # For very large indices fall back to incremental trial division.
    count = 0
    candidate = 2
    while True:
        if _is_prime(candidate):
            count += 1
            if count == n:
                return candidate
        candidate += 1 if candidate == 2 else 2


def _nth_prime_sieve(n: int) -> int:
    """Return the n-th prime using a segmented sieve.

    Args:
        n: Index (>= 1) of the desired prime.

    Returns:
        int: The n-th prime number.
    """
    # Upper bound for the n-th prime (n >= 7):
    #   p_n < n * (ln(n) + ln(ln(n)))
    # We approximate with integers only using bit_length as a proxy for log2,
    # then convert: ln(n) ~ n.bit_length() * ln(2).  A generous constant is
    # used so the bound always exceeds p_n.
    bl = max(2, n.bit_length())
    limit = 2 * n * (bl + 4)

    if limit < 15:
        limit = 15

    sieve = bytearray(b'\x01') * (limit + 1)
    sieve[0] = 0
    sieve[1] = 0

    # Mark composites.  Only odd multiples need marking beyond what the
    # small-prime loop covers, but for simplicity and correctness we use a
    # standard sieve of Eratosthenes up to sqrt(limit).
    sqrt_limit_sq = limit
    d = 2
    while d * d <= sqrt_limit_sq:
        if sieve[d]:
            # Mark multiples of d starting from d*d, step by d.
            start = d * d
            for multiple in range(start, limit + 1, d):
                sieve[multiple] = 0
        d += 1

    count = 0
    for i in range(2, limit + 1):
        if sieve[i]:
            count += 1
            if count == n:
                return i

    # Should never reach here given the upper bound above.
    raise RuntimeError("sieve limit too small")
