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
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an integer")
    if n < 1:
        raise ValueError("n must be at least 1")

    count = 0
    candidate = 2
    while True:
        if _is_prime(candidate):
            count += 1
            if count == n:
                return candidate
        candidate += 1


def _is_prime(k: int) -> bool:
    """Check if an integer k >= 2 is prime.

    Returns True if k has no divisors other than 1 and itself,
    False otherwise.

    Args:
        k: An integer greater than or equal to 2.

    Returns:
        bool: True if k is prime, False otherwise.
    """
    if k < 2:
        return False
    if k == 2:
        return True
    if k % 2 == 0:
        return False

    limit = int(k**0.5) + 1
    for d in range(3, limit, 2):
        if k % d == 0:
            return False
    return True
