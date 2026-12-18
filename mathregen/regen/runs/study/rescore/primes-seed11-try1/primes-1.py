"""Prime numbers."""


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number.

    Args:
        n: A non-negative integer to test.

    Returns:
        bool: True if *n* is prime, False otherwise.
    """
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def _trial_division_nth_prime(n: int) -> int:
    """Return the n-th prime by trial division.

    Args:
        n: Index of the prime, at least 1.

    Returns:
        int: The n-th prime number.
    """
    count = 0
    candidate = 2
    while True:
        if _is_prime(candidate):
            count += 1
            if count == n:
                return candidate
        candidate += 1


def _sieve_upper_bound(n: int) -> int:
    """Return an upper bound for the n-th prime using known estimates.

    For small *n* a simple quadratic bound is used; for larger values the
    formula ``n * (ln(n) + ln(ln(n)))`` provides a tight estimate that is
    always >= p_n for n >= 6.

    Args:
        n: Index of the prime, at least 1.

    Returns:
        int: An integer upper bound on the n-th prime.
    """
    if n <= 5:
        return 15
    # Use a safe upper bound that works for all n >= 6.
    # p_n < n * (ln(n) + ln(ln(n)))  for n >= 6.
    log_n = _ln_int(n)
    log_log_n = _ln_int(log_n) if log_n > 1 else 2
    bound = n * (log_n + log_log_n)
    # Add a safety margin of 10% plus a small constant.
    return int(bound * 11 // 10) + 10


def _ln_int(n: int) -> int:
    """Return an integer approximation of ln(n), slightly over-estimated.

    This is used only for computing sieve bounds, so a rough estimate that
    errs on the high side is acceptable.

    Args:
        n: A positive integer >= 2.

    Returns:
        int: An over-estimate of the natural logarithm of *n*.
    """
    # Find floor(log2(n)) by bit length, then scale: ln(n) ~ log2(n) * ln(2).
    bits = n.bit_length() - 1  # floor(log2(n))
    if bits <= 0:
        return 1
    # ln(2) ~= 0.693; over-estimate by using ceil(bits * 0.7) + 1.
    return (bits * 7 + 9) // 10 + 1


def _sieve_nth_prime(n: int) -> int:
    """Return the n-th prime using a sieve of Eratosthenes.

    Args:
        n: Index of the prime, at least 1.

    Returns:
        int: The n-th prime number.
    """
    limit = _sieve_upper_bound(n)
    if limit < 2:
        limit = 2
    sieve = bytearray(b'\x01') * (limit + 1)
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
    # Should never reach here; fall back to trial division.
    return _trial_division_nth_prime(n)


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
        raise TypeError(f"Index must be an int, not {type(n).__name__}")
    if not isinstance(n, int):
        raise TypeError(f"Index must be an int, not {type(n).__name__}")
    if n < 1:
        raise ValueError(f"Index must be at least 1, got {n}")

    # Use trial division for small indices; switch to sieve for larger ones.
    if n <= 50_000:
        return _trial_division_nth_prime(n)
    return _sieve_nth_prime(n)
