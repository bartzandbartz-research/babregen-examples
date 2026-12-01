"""Durable evaluations of the unit spanregen.algebra (regen/units/algebra.toml).

The oracle is the set algebra of Python: every pair of subsets of a small universe is
computed with `|`, `&` and `-` on sets of integers and compared with the result of the
unit. The evaluations say nothing about how the unit walks over the spans.
"""

from itertools import combinations

import pytest

from spanregen.algebra import difference, intersection, union
from spanregen.span import Span

pytestmark = pytest.mark.regen

UNIVERSE = range(-2, 4)
ALL_SPANS = [Span(lo, hi) for lo in UNIVERSE for hi in UNIVERSE if lo <= hi]
SUBSETS = [
    frozenset(c) for r in range(len(UNIVERSE) + 1) for c in combinations(UNIVERSE, r)
]


def members(spans):
    """The integers that the spans cover, as a Python set."""
    return {k for span in spans for k in range(span.lo, span.hi + 1)}


def normal_form(integers):
    """The normal form of a set of integers, built one integer at a time."""
    runs = []
    for k in sorted(integers):
        if runs and runs[-1][1] == k - 1:
            runs[-1][1] = k
        else:
            runs.append([k, k])
    return tuple(Span(lo, hi) for lo, hi in runs)


def scattered(integers):
    """The set as one span for each integer, largest first, with one repetition."""
    spans = [Span(k, k) for k in sorted(integers, reverse=True)]
    return spans + spans[:1]


OPERATIONS = [
    (union, lambda a, b: a | b),
    (intersection, lambda a, b: a & b),
    (difference, lambda a, b: a - b),
]


def test_known_values():
    a = [Span(1, 6), Span(10, 12)]
    b = [Span(0, 2), Span(5, 9), Span(20, 20)]
    assert union(a, b) == (Span(0, 12), Span(20, 20))
    assert intersection(a, b) == (Span(1, 2), Span(5, 6))
    assert difference(a, b) == (Span(3, 4), Span(10, 12))
    assert difference(b, a) == (Span(0, 0), Span(7, 9), Span(20, 20))


def test_every_pair_of_sets_agrees_with_the_set_algebra_of_python():
    for operation, expected in OPERATIONS:
        for a in SUBSETS:
            for b in SUBSETS:
                result = operation(normal_form(a), normal_form(b))
                assert result == normal_form(expected(a, b))


def test_the_arguments_need_not_be_in_normal_form():
    for operation, expected in OPERATIONS:
        for a in SUBSETS:
            for b in SUBSETS:
                result = operation(scattered(a), scattered(b))
                assert result == normal_form(expected(a, b))


def test_the_empty_set_behaves_as_in_set_algebra():
    a = (Span(-2, 0), Span(2, 3))
    assert union(a, []) == a and union([], a) == a
    assert intersection(a, []) == () and intersection([], a) == ()
    assert difference(a, []) == a and difference([], a) == ()
    assert union([], []) == () and difference(a, a) == ()


def test_iterators_are_accepted_and_the_result_is_a_tuple():
    a = [Span(4, 5), Span(1, 3)]
    b = [Span(2, 4)]
    assert union(iter(a), iter(b)) == (Span(1, 5),)
    assert intersection(iter(a), iter(b)) == (Span(2, 4),)
    assert difference(iter(a), iter(b)) == (Span(1, 1), Span(5, 5))
    for operation, _ in OPERATIONS:
        assert type(operation(a, b)) is tuple
        assert type(operation([], [])) is tuple


def test_the_arguments_are_not_changed():
    a = [Span(4, 5), Span(1, 3)]
    b = [Span(9, 9), Span(2, 4)]
    for operation, _ in OPERATIONS:
        operation(a, b)
        assert a == [Span(4, 5), Span(1, 3)]
        assert b == [Span(9, 9), Span(2, 4)]


def test_long_spans_are_no_effort():
    far = 10**15
    a = [Span(-far, far)]
    b = [Span(-5, 5), Span(far, 2 * far)]
    assert union(a, b) == (Span(-far, 2 * far),)
    assert intersection(a, b) == (Span(-5, 5), Span(far, far))
    assert difference(a, b) == (Span(-far, -6), Span(6, far - 1))
    assert difference(b, a) == (Span(far + 1, 2 * far),)


@pytest.mark.parametrize("wrong", [[(1, 3)], [1, 2], "1..3", [Span(1, 2), None]])
def test_an_item_that_is_not_a_span_raises_type_error(wrong):
    for operation, _ in OPERATIONS:
        with pytest.raises(TypeError):
            operation(wrong, [Span(1, 2)])
        with pytest.raises(TypeError):
            operation([Span(1, 2)], wrong)
        with pytest.raises(TypeError):
            operation(wrong, [])
        with pytest.raises(TypeError):
            operation([], wrong)


@pytest.mark.parametrize("wrong", [None, 5])
def test_an_argument_that_is_not_iterable_raises_type_error(wrong):
    for operation, _ in OPERATIONS:
        with pytest.raises(TypeError):
            operation(wrong, [Span(1, 2)])
        with pytest.raises(TypeError):
            operation([Span(1, 2)], wrong)
