"""Prime numbers."""


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number using trial division.

    Args:
        n: A positive integer to test for primality.

    Returns:
        bool: ``True`` if *n* is prime, ``False`` otherwise.
    """
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    if n % 3 == 0:
        return True if n == 3 else False
    f = 5
    while f * f <= n:
        if n % f == 0 or n % (f + 2) == 0:
            return False
        f += 6
    return True


def _next_prime(after: int) -> int:
    """Return the smallest prime strictly greater than *after*.

    Args:
        after: A non-negative integer; search starts above this value.

    Returns:
        int: The next prime number after *after*.
    """
    candidate = after + 1 if after >= 2 else 2
    if candidate < 2:
        return 2
    if not _is_prime(candidate):
        # Align to the next odd number and step by 2.
        if candidate % 2 == 0:
            candidate += 1
        while True:
            candidate += 2
            if _is_prime(candidate):
                return candidate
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
    if type(n) is bool or not isinstance(n, int):
        raise TypeError(f"n must be an int, got {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    # Fast path for small indices via a sieve of Eratosthenes.
    # The 10 000th prime is 104 729; an upper bound for the n-th prime
    # when n >= 6 is n * (ln(n) + ln(ln(n))).
    if n <= 1:
        return 2

    import math

    # Upper bound on the value of the n-th prime.
    if n < 6:
        limit = 15
    else:
        ln_n = math.log(n)
        limit = int(n * (ln_n + math.log(ln_n))) + 2

    # Sieve of Eratosthenes up to *limit*.
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            start = i * i
            sieve[start :: i] = bytearray(len(sieve[start :: i]))

    # Collect primes from the sieve until we have found *n* of them.
    count = 0
    for candidate in range(2, limit + 1):
        if sieve[candidate]:
            count += 1
            if count == n:
                return candidate

    # If the bound was too low (should not happen with a correct formula),
    # fall back to incremental search.
    last = _next_prime(0)
    for _ in range(2, n):
        last = _next_prime(last)
    return last
