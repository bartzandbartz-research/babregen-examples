"""Durable evaluations of the unit mathregen.fibonacci (regen/units/fibonacci.toml).

They use the public function only and say nothing about how it computes, so they stay
valid when the module is deleted and written again.
"""

import pytest

from mathregen.fibonacci import fibonacci

pytestmark = pytest.mark.regen


def test_the_sequence_starts_at_index_zero_with_zero_and_one():
    assert fibonacci(0) == 0
    assert fibonacci(1) == 1
    assert [fibonacci(n) for n in range(11)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]


def test_every_value_is_the_sum_of_the_two_before_it():
    for n in range(2, 200):
        assert fibonacci(n) == fibonacci(n - 1) + fibonacci(n - 2)


def test_a_large_value_is_an_exact_int():
    assert fibonacci(100) == 354224848179261915075
    assert fibonacci(200) == 280571172992510140037611932413038677189525
    assert type(fibonacci(200)) is int


def test_a_negative_index_raises_value_error():
    for n in (-1, -2, -100):
        with pytest.raises(ValueError):
            fibonacci(n)


@pytest.mark.parametrize("n", [1.0, 2.5, "3", None, [1]])
def test_an_index_that_is_not_an_int_raises_type_error(n):
    with pytest.raises(TypeError):
        fibonacci(n)


def test_a_bool_index_raises_type_error():
    for n in (True, False):
        with pytest.raises(TypeError):
            fibonacci(n)


def test_a_large_index_needs_no_deep_recursion():
    assert fibonacci(5000) % 1_000_000 == 863125
