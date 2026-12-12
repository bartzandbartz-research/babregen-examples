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
        ```
    """
    if isinstance(n, bool):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if not isinstance(n, int):
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if n < 1:
        raise ValueError(f"n must be at least 1, got {n}")

    # Upper bound for the sieve. For n >= 6 we use the classical estimate
    # p_n < n * (ln n + ln ln n), which is tight enough and avoids any
    # floating-point arithmetic beyond a logarithm used only to size the
    # array. Small n get a safe hand-picked bound.
    if n <= 6:
        limit = 15
    else:
        import math

        ln_n = math.log(n)
        ln_ln_n = math.log(ln_n)
        limit = int(n * (ln_n + ln_ln_n)) + 2

    sieve = bytearray(b"\x01") * (limit + 1)
    if limit >= 0:
        sieve[0] = 0
    if limit >= 1:
        sieve[1] = 0

    i = 2
    while i * i <= limit:
        if sieve[i]:
            step = i
            start = i * i
            sieve[start : limit + 1 : step] = bytearray(
                len(range(start, limit + 1, step))
            )
        i += 1

    count = 0
    for candidate in range(2, limit + 1):
        if sieve[candidate]:
            count += 1
            if count == n:
                return candidate

    raise ValueError("sieve bound too small")
