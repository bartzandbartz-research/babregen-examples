"""Prime numbers."""


def _upper_bound(n: int) -> int:
    """Return a provable upper bound for the n-th prime.

    For ``n == 1`` returns 2; otherwise uses the Rosser–Schoenfeld bound
    ``p_n < n * (ln(n) + ln(ln(n)))`` which holds for all ``n >= 6``, and
    falls back to a safe estimate for smaller values.

    Args:
        n: A positive integer index.

    Returns:
        int: An upper bound for the n-th prime, always at least 3.
    """
    if n == 1:
        return 2
    if n < 6:
        # p_5 = 11; use a generous bound that covers all small indices.
        return max(15, n * 4)
    import math

    ln_n = math.log(n)
    ln_ln_n = math.log(ln_n)
    # Rosser–Schoenfeld: p_n < n*(ln(n) + ln(ln(n))) for n >= 6.
    bound = int(n * (ln_n + ln_ln_n)) + 1
    return max(bound, 3)


def _sieve(limit: int) -> list[int]:
    """Return all primes up to and including *limit* using the Sieve of Eratosthenes.

    Args:
        limit: The upper bound (inclusive). Must be >= 2 for a non-empty result.

    Returns:
        list[int]: Sorted list of prime numbers <= *limit*.
    """
    if limit < 2:
        return []
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            # Mark multiples of i starting from i*i.
            start = i * i
            step = i
            sieve[start :: step] = bytearray(len(range(start, limit + 1, step)))
    return [i for i in range(2, limit + 1) if sieve[i]]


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
    # Reject bools before int check (bool is a subclass of int).
    if type(n) is bool:
        raise TypeError(f"n must be an int, got bool")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    # For small indices use a direct approach.
    if n <= 6:
        small_primes = [2, 3, 5, 7, 11, 13]
        return small_primes[n - 1]

    upper = _upper_bound(n)
    primes = _sieve(upper)
    # The sieve may produce more primes than needed; take the first n.
    if len(primes) >= n:
        return primes[n - 1]

    # Extremely unlikely fallback: extend by trial division from upper+1 upward.
    found = len(primes)
    candidate = upper + 1
    while found < n:
        is_prime = True
        root = int(candidate**0.5) + 1
        for p in primes:
            if p > root:
                break
            if candidate % p == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(candidate)
            found += 1
        candidate += 2

    return primes[n - 1]
