"""Unit tests of spanregen.algebra: quick checks that travel with the implementation."""

from spanregen.algebra import difference, intersection, union
from spanregen.span import Span


def test_one_span_is_cut_by_two():
    cuts = [Span(2, 3), Span(6, 7)]
    assert difference([Span(1, 9)], cuts) == (Span(1, 1), Span(4, 5), Span(8, 9))
    assert intersection([Span(1, 9)], cuts) == (Span(2, 3), Span(6, 7))


def test_union_merges_across_the_arguments():
    assert union([Span(1, 3)], [Span(4, 5)]) == (Span(1, 5),)
