# SPDX-License-Identifier: MIT
"""Prime numbers."""


def _sieve_of_eratosthenes(limit: int) -> list[int]:
    """Return every prime up to *limit* inclusive.

    Args:
        limit: Upper bound for the sieve, at least 2.

    Returns:
        list[int]: Primes in increasing order.
    """
    sieve = bytearray([1]) * (limit + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            step = i
            start = i * i
            sieve[start : limit + 1 : step] = bytearray(len(range(start, limit + 1, step)))
    return [i for i in range(2, limit + 1) if sieve[i]]


def _is_prime(n: int) -> bool:
    """Return whether *n* is a prime number.

    Args:
        n: Candidate integer to test.

    Returns:
        bool: True if *n* is prime.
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
        raise TypeError(f"nth_prime() argument must be an int, not {type(n).__name__!r}")
    if n < 1:
        raise ValueError("nth_prime() index must be at least 1")

    # Upper bound for the sieve to find the n-th prime.
    # For n >= 6: p_n < n * (ln(n) + ln(ln(n)))
    if n < 6:
        limit = 15
    else:
        import math

        log_n = math.log(n)
        log_log_n = math.log(log_n)
        # Use integer arithmetic to be safe with very large n,
        # but for sieve bound a rough float is fine as long as we add margin.
        limit = int(n * (log_n + log_log_n)) + 1

    while True:
        primes = _sieve_of_eratosthenes(limit)
        if len(primes) >= n:
            return primes[n - 1]
        # Expand the bound and try again.
        limit *= 2
