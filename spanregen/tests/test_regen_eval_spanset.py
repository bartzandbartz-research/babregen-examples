"""Durable evaluations of the unit spanregen.spanset (regen/units/spanset.toml).

The oracle is a Python set of integers: `normal_form` builds the expected result one
integer at a time and does not use the package beyond `Span`. The evaluations say
nothing about how `normalize` merges spans.
"""

from itertools import combinations, pairwise, permutations, product

import pytest

from spanregen.span import Span
from spanregen.spanset import normalize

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


def test_touching_spans_become_one_span():
    assert normalize([Span(4, 5), Span(1, 3)]) == (Span(1, 5),)
    assert normalize([Span(1, 3), Span(5, 6)]) == (Span(1, 3), Span(5, 6))
    assert normalize([Span(1, 9), Span(3, 4)]) == (Span(1, 9),)
    assert normalize([Span(7, 9), Span(1, 3), Span(4, 5), Span(8, 8)]) == (
        Span(1, 5),
        Span(7, 9),
    )


def test_the_empty_set_is_the_empty_tuple():
    assert normalize([]) == ()


def test_every_list_of_up_to_three_spans_gets_the_normal_form_of_its_members():
    for length in range(4):
        for spans in product(ALL_SPANS, repeat=length):
            assert normalize(spans) == normal_form(members(spans))


def test_the_normal_form_is_increasing_and_has_a_gap_between_neighbours():
    for integers in SUBSETS:
        result = normalize(Span(k, k) for k in integers)
        assert members(result) == integers
        for left, right in pairwise(result):
            assert left.hi + 1 < right.lo


def test_the_order_and_the_repetition_of_the_spans_do_not_matter():
    spans = [Span(-2, -1), Span(0, 0), Span(2, 3), Span(3, 3)]
    expected = (Span(-2, 0), Span(2, 3))
    for order in permutations(spans):
        assert normalize(order) == expected
    assert normalize(spans + spans) == expected


def test_normalizing_a_normal_form_changes_nothing():
    for integers in SUBSETS:
        form = normal_form(integers)
        assert normalize(form) == form


def test_any_iterable_is_accepted_and_the_result_is_a_tuple():
    spans = [Span(4, 5), Span(1, 3)]
    for argument in (spans, tuple(spans), set(spans), iter(spans)):
        result = normalize(argument)
        assert type(result) is tuple
        assert result == (Span(1, 5),)


def test_the_argument_is_not_changed():
    spans = [Span(4, 5), Span(1, 3), Span(1, 3)]
    normalize(spans)
    assert spans == [Span(4, 5), Span(1, 3), Span(1, 3)]


def test_spans_far_apart_and_long_spans_are_no_effort():
    far = 10**15
    assert normalize([Span(far, far + 1), Span(-far, far - 1)]) == (
        Span(-far, far + 1),
    )


@pytest.mark.parametrize(
    "spans", [[(1, 3)], [1, 2], "1..3", [Span(1, 2), None], [[Span(1, 2)]]]
)
def test_an_item_that_is_not_a_span_raises_type_error(spans):
    with pytest.raises(TypeError):
        normalize(spans)


@pytest.mark.parametrize("spans", [None, 5, Span(1, 3)])
def test_an_argument_that_is_not_an_iterable_of_spans_raises_type_error(spans):
    with pytest.raises(TypeError):
        normalize(spans)
