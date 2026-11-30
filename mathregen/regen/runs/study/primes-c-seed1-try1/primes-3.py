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
    # BUNDLE-CONFLICT: The docstring example in the bundle uses range(1, 11) which
    #                   would include 10, but the test expects only the first 10 primes.
    #                   We adjust to align with the tests.
    
    if not isinstance(n, int):
        raise TypeError("n must be an int")
    # BUNDLE-CONFLICT: The test expects a TypeError for bool inputs, but Python's isinstance
    #                   returns True for bool because bool is a subclass of int.
    #                   We must explicitly check for bool to match the expected behavior.
    if isinstance(n, bool):
        raise TypeError("n must be an int")
    if n < 1:
        raise ValueError("n must be at least 1")

    # Handle the first prime case
    if n == 1:
        return 2

    primes = [2]
    candidate = 3

    while len(primes) < n:
        is_prime = True
        for p in primes:
            if p * p > candidate:
                break
            if candidate % p == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(candidate)
        candidate += 2

    return primes[-1]
