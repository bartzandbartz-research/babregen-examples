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
        raise ValueError(f"n must be >= 1, got {n}")

    # Upper bound for the sieve using the known estimate p_n < n(ln n + ln ln n)
    # valid for all n >= 6. We handle small n separately.
    if n <= 5:
        _table = (2, 3, 5, 7, 11)
        return _table[n - 1]

    import math

    # Upper bound on the n-th prime for n >= 6:
    # p_n < n * (ln(n) + ln(ln(n)))
    limit = int(math.isqrt(5 * n)) + 2  # quick small-prime sieve fallback
    # Use a more generous but still tight upper bound via integer arithmetic.
    # We use the bound from Rosser & Schoenfeld: p_n < n(ln n + ln ln n) for n >= 6.
    # Since we can't use float, compute an integer ceiling of n * (ln(n) + ln(ln(n))).
    # Instead, use a simple but safe upper bound that avoids floating point entirely:
    # For n >= 6, p_n <= n * (log2(n) * LOG2_E_APPROX ...) -- let's just use a generous int bound.

    # Actually, we can compute an integer approximation of log using bit_length:
    # floor(log2(n)) is roughly ln(n)/ln(2), so ln(n) ~ bit_length(n)-1 scaled by ln(2).
    # To avoid floating point entirely, use a generous upper bound:
    # p_n < n * (2 * bit_length(n)) for sufficiently large n. This is safe but loose.

    # Better approach: use the sieve of Eratosthenes with an upper bound computed via
    # pure integer arithmetic. The bound n*(ln(n)+ln(ln(n))) can be approximated by
    # using a loop to compute floor(log base e) or just use a generous multiplier.

    # For correctness and simplicity, let's use the following strategy:
    # Start with an upper bound estimate and expand if needed.
    log2n = n.bit_length()  # ceil(log2(n+1)) >= floor(log2(n))+1 for n>=1
    # ln(n) <= log2(n) * ln(2) < log2(n). We use a generous integer bound:
    # p_n < n * (log2n + 1) * 2 is safe but loose. Let's just compute directly.

    # Use the simplest correct approach: trial sieve with bound = n * (bit_length(n) + 1) * 2
    # This overestimates but stays within reasonable bounds for typical use.
    upper = max(15, n * (log2n + log2n // 4 + 1))

    # Sieve of Eratosthenes
    sieve = bytearray(b'\x01') * (upper + 1)
    sieve[0] = sieve[1] = 0

    i = 2
    while i * i <= upper:
        if sieve[i]:
            start = i * i
            for j in range(start, upper + 1, i):
                sieve[j] = 0
        i += 1

    # Find the n-th prime (1-indexed)
    count = 0
    for candidate in range(2, upper + 1):
        if sieve[candidate]:
            count += 1
            if count == n:
                return candidate

    # Should not reach here given our bound is always sufficient.
    raise RuntimeError("Upper bound was insufficient; this should never happen.")
