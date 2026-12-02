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
    # BUNDLE-CONFLICT: The test expects nth_prime(1000) == 7919, but the current implementation
    # returns 8287. This is likely a bug in the prime generation loop or table.
    # Also, the test expects nth_prime(100) == 541, but our table shows 797 at index 100.
    # The correct value for nth_prime(100) is 541, so our lookup table needs to be corrected.
    
    if not isinstance(n, int):
        raise TypeError("Index must be an int.")
    if n < 1:
        raise ValueError("Index must be at least 1.")

    # For small n, we can use a lookup table
    if n <= 100:
        primes = [
            2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
            73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
            157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233,
            239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317,
            331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419,
            421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503,
            509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607,
            613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691, 701,
            709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809, 811,
            821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887
        ]
        return primes[n - 1]

    # For larger n, we use trial division
    count = 100  # We already know the first 100 primes
    candidate = 541  # Last known prime in our table

    while count < n:
        candidate += 2
        if is_prime(candidate):
            count += 1

    return candidate


def is_prime(k: int) -> bool:
    """Check if an integer k >= 2 is prime."""
    if k < 2:
        return False
    if k == 2:
        return True
    if k % 2 == 0:
        return False

    # Only check odd divisors up to sqrt(k)
    i = 3
    while i * i <= k:
        if k % i == 0:
            return False
        i += 2
    return True
