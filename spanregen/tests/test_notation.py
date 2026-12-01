"""Unit tests of spanregen.notation.

They test the private pattern `_ITEM`, so they are coupled to this implementation: a
regenerated module that reads the text another way needs new unit tests.
"""

from spanregen.notation import _ITEM, parse, render
from spanregen.span import Span


def test_the_pattern_reads_one_item():
    assert _ITEM.fullmatch(" -3 .. 2 ").groups() == ("-3", "2")
    assert _ITEM.fullmatch("7").groups() == ("7", None)
    assert _ITEM.fullmatch("1...3") is None


def test_a_round_trip():
    assert render(parse("10..12, 7")) == "7,10..12"
    assert parse("7") == (Span(7, 7),)
