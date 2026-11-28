"""Unit tests of mathregen.primes.

They test the private helper `_is_prime`, so they are coupled to this implementation: a
regenerated module that finds primes another way needs new unit tests.
"""

from mathregen.primes import _is_prime, nth_prime


def test_is_prime_rejects_everything_below_two():
    assert not any(_is_prime(k) for k in (-7, -1, 0, 1))


def test_is_prime_on_small_numbers():
    assert [k for k in range(20) if _is_prime(k)] == [2, 3, 5, 7, 11, 13, 17, 19]


def test_is_prime_rejects_squares_of_primes():
    assert not any(_is_prime(p * p) for p in (2, 3, 5, 7, 11, 13))


def test_the_first_prime_is_two():
    assert nth_prime(1) == 2
