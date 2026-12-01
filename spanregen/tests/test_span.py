"""Unit tests of spanregen.span.

They rely on `Span` being a dataclass, so they are coupled to this implementation: a
regenerated module that builds the class another way needs new unit tests.
"""

from dataclasses import fields, is_dataclass

from spanregen.span import Span


def test_span_is_a_dataclass_with_the_fields_lo_and_hi():
    assert is_dataclass(Span)
    assert [field.name for field in fields(Span)] == ["lo", "hi"]


def test_the_repr_names_both_ends():
    assert repr(Span(1, 3)) == "Span(lo=1, hi=3)"
