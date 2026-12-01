"""Unit tests of spanregen.spanset: quick checks that travel with the implementation."""

from spanregen.span import Span
from spanregen.spanset import normalize


def test_a_span_inside_another_one_disappears():
    assert normalize([Span(1, 9), Span(3, 4)]) == (Span(1, 9),)


def test_touching_spans_are_merged():
    assert normalize([Span(1, 3), Span(4, 5)]) == (Span(1, 5),)
