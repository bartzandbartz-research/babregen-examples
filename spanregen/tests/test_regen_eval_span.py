"""Durable evaluations of the unit spanregen.span (regen/units/span.toml).

They use the public class only and say nothing about how it is built, so they stay
valid when the module is deleted and written again.
"""

import pytest

from spanregen.span import Span

pytestmark = pytest.mark.regen

UNIVERSE = range(-2, 4)
ALL_SPANS = [Span(lo, hi) for lo in UNIVERSE for hi in UNIVERSE if lo <= hi]


def test_a_span_holds_both_of_its_ends():
    span = Span(1, 3)
    assert (span.lo, span.hi) == (1, 3)
    assert 1 in span and 2 in span and 3 in span
    assert 0 not in span and 4 not in span
    assert len(span) == 3
    assert len(Span(7, 7)) == 1 and 7 in Span(7, 7)
    assert Span(lo=-3, hi=2) == Span(-3, 2)


def test_membership_and_length_agree_with_the_range_of_integers():
    for span in ALL_SPANS:
        inside = range(span.lo, span.hi + 1)
        assert len(span) == len(inside)
        for k in range(-4, 6):
            assert (k in span) == (k in inside)


def test_reversed_ends_raise_value_error():
    for lo, hi in ((3, 1), (0, -1), (10**20, -(10**20))):
        with pytest.raises(ValueError):
            Span(lo, hi)


@pytest.mark.parametrize("end", [1.0, 2.5, "1", None, [1]])
def test_an_end_that_is_not_an_int_raises_type_error(end):
    with pytest.raises(TypeError):
        Span(end, 5)
    with pytest.raises(TypeError):
        Span(0, end)


def test_a_bool_end_raises_type_error():
    for lo, hi in ((False, 1), (0, True), (True, True)):
        with pytest.raises(TypeError):
            Span(lo, hi)


def test_a_value_that_is_not_an_int_is_not_a_member():
    span = Span(0, 3)
    for value in (True, False, 1.0, "1", None):
        assert value not in span


def test_spans_with_equal_ends_are_equal_and_hash_alike():
    assert Span(1, 3) == Span(1, 3)
    assert Span(1, 3) != Span(1, 4) and Span(1, 3) != Span(0, 3)
    assert Span(1, 3) != (1, 3)
    assert len({Span(1, 3), Span(1, 3), Span(1, 4)}) == 2
    assert {Span(1, 3): "a"}[Span(1, 3)] == "a"


def test_a_span_cannot_be_changed():
    span = Span(1, 3)
    with pytest.raises(AttributeError):
        span.lo = 0
    with pytest.raises(AttributeError):
        span.hi = 9
    assert span == Span(1, 3)


def test_spans_are_ordered_by_lo_first_and_by_hi_second():
    for a in ALL_SPANS:
        for b in ALL_SPANS:
            assert (a < b) == ((a.lo, a.hi) < (b.lo, b.hi))
            assert (a <= b) == ((a.lo, a.hi) <= (b.lo, b.hi))
            assert (a > b) == ((a.lo, a.hi) > (b.lo, b.hi))
            assert (a >= b) == ((a.lo, a.hi) >= (b.lo, b.hi))
    assert sorted([Span(2, 2), Span(0, 3), Span(0, 1)]) == [
        Span(0, 1),
        Span(0, 3),
        Span(2, 2),
    ]
