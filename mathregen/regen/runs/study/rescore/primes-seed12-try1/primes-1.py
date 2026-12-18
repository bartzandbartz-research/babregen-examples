"""Prime numbers."""


def _sieve_upper_bound(n: int) -> int:
    """Return an upper bound for the n-th prime number.

    For ``n >= 6``, ``p_n < n * (ln(n) + ln(ln(n)))`` holds; a small constant
    margin covers the asymptotic regime near ``n == 6``.

    Args:
        n: Index of the prime, an ``int`` of at least 1.

    Returns:
        int: An integer strictly greater than the n-th prime number.
    """
    if n < 6:
        return 15
    ln_n = _ln(n)
    ln_ln_n = _ln(ln_n)
    return int(n * (ln_n + ln_ln_n)) + 2


def _ln(x: int) -> float:
    """Return the natural logarithm of a positive integer.

    Args:
        x: A positive ``int``.

    Returns:
        float: ``math.log(x)``, used only to size a sieve bound, never as a result.
    """
    import math

    return math.log(x)


def _sieve(limit: int) -> list[int]:
    """Return every prime number up to and including *limit*.

    Uses the Sieve of Eratosthenes with odd-only storage for speed.

    Args:
        limit: An ``int`` upper bound (inclusive).

    Returns:
        list[int]: A sorted list of primes in ``[2, limit]``.
    """
    if limit < 2:
        return []
    # sieve[i] represents the integer 2*i + 1; index 0 is 1 (not prime).
    size = (limit - 1) // 2  # number of odd integers in [3, limit]
    sieve = bytearray(b"\x01") * size
    if size > 0:
        sieve[0] = 0  # mark 1 as not prime
    for i in range(1, size):
        val = 2 * i + 1
        if sieve[i]:
            # Mark multiples of val starting from val^2.
            start = (val * val - 1) // 2
            if start < size:
                step = val
                for j in range(start, size, step):
                    sieve[j] = 0
    return [2] + [2 * i + 1 for i in range(1, size) if sieve[i]]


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
    if type(n) is bool:
        raise TypeError(f"n must be an int, not a bool; got {type(n).__name__}")
    if type(n) is not int:
        raise TypeError(f"n must be an int, not {type(n).__name__}")
    if n < 1:
        raise ValueError(f"Index must be at least 1, but got {n}.")

    limit = _sieve_upper_bound(n)
    primes = _sieve(limit)
    return primes[n - 1]
