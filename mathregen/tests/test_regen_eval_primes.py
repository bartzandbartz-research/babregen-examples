"""Durable evaluations of the unit mathregen.primes (regen/units/primes.toml).

They use the public function only and say nothing about how it finds primes, so they
stay valid when the module is deleted and written again.
"""

import pytest

from mathregen.primes import nth_prime

pytestmark = pytest.mark.regen


def has_divisor(k):
    """Whether an integer k >= 2 has a divisor between 2 and k - 1."""
    return any(k % d == 0 for d in range(2, k))


def test_the_sequence_starts_at_index_one_with_two():
    assert nth_prime(1) == 2
    assert [nth_prime(n) for n in range(1, 11)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_later_primes_have_their_known_values():
    assert nth_prime(100) == 541
    assert nth_prime(1000) == 7919


def test_every_result_is_prime_and_no_prime_is_skipped():
    last = 1
    for n in range(1, 80):
        prime = nth_prime(n)
        assert prime > last
        assert not has_divisor(prime)
        assert all(has_divisor(k) for k in range(last + 1, prime))
        last = prime


def test_an_index_below_one_raises_value_error():
    for n in (0, -1, -100):
        with pytest.raises(ValueError):
            nth_prime(n)


@pytest.mark.parametrize("n", [1.0, 2.5, "3", None, [1]])
def test_an_index_that_is_not_an_int_raises_type_error(n):
    with pytest.raises(TypeError):
        nth_prime(n)


def test_a_bool_index_raises_type_error():
    for n in (True, False):
        with pytest.raises(TypeError):
            nth_prime(n)
