"""Durable evaluations of the unit spanregen.notation (regen/units/notation.toml).

They fix the text notation from both sides: what `render` writes, what `parse` accepts
and what it refuses. The oracle of the round trip is a Python set of integers. The
evaluations say nothing about how the text is read.
"""

from itertools import combinations

import pytest

from spanregen.notation import parse, render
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


def test_render_writes_the_canonical_text():
    assert render([Span(-3, 2), Span(7, 7), Span(10, 12)]) == "-3..2,7,10..12"
    assert render([Span(7, 7)]) == "7"
    assert render([Span(-3, -1)]) == "-3..-1"
    assert render([Span(-1, -1), Span(1, 2)]) == "-1,1..2"
    assert render([]) == ""


def test_render_writes_the_normal_form_of_any_collection():
    assert render([Span(10, 12), Span(7, 7), Span(-3, 0), Span(1, 2)]) == (
        "-3..2,7,10..12"
    )
    assert render(iter([Span(4, 5), Span(1, 3), Span(1, 3)])) == "1..5"


def test_parse_reads_known_texts():
    assert parse("-3..2,7,10..12") == (Span(-3, 2), Span(7, 7), Span(10, 12))
    assert parse("7") == (Span(7, 7),)
    assert parse("-3..-1") == (Span(-3, -1),)
    assert parse("5..5") == (Span(5, 5),)
    assert parse("007,-0") == (Span(0, 0), Span(7, 7))
    assert parse("123456789012345678901234567890") == (
        Span(123456789012345678901234567890, 123456789012345678901234567890),
    )


def test_parse_returns_the_normal_form_whatever_the_order_of_the_items():
    assert parse("4..5,1..3") == (Span(1, 5),)
    assert parse("10..12,7,-3..0,1..2,7") == (Span(-3, 2), Span(7, 7), Span(10, 12))
    assert type(parse("1..3")) is tuple


def test_reading_the_written_text_gives_the_same_set():
    for integers in SUBSETS:
        form = normal_form(integers)
        assert parse(render(form)) == form
        assert parse(render(scattered(integers))) == form


def test_writing_a_read_text_gives_the_canonical_text():
    for integers in SUBSETS:
        text = ",".join(str(k) for k in sorted(integers, reverse=True))
        assert render(parse(text)) == render(normal_form(integers))
    assert render(parse(" 4 .. 5 , 1..3 ")) == "1..5"


def test_white_space_around_an_integer_is_ignored():
    assert parse(" 7 ") == (Span(7, 7),)
    assert parse("1 .. 3") == (Span(1, 3),)
    assert parse("1.. 3 , 9") == (Span(1, 3), Span(9, 9))
    assert parse("\t-3..2\n") == (Span(-3, 2),)


def test_a_text_without_items_is_the_empty_set():
    assert parse("") == ()
    assert parse("   ") == ()
    assert parse("\n\t") == ()
    assert type(parse("")) is tuple


@pytest.mark.parametrize(
    "text",
    [
        "1,,2",
        "1,",
        ",1",
        ",",
        "1, ,2",
        "+3",
        "1_0",
        "1...3",
        "1..2..3",
        "1.3",
        "..3",
        "3..",
        "1-3",
        "- 3",
        "--3",
        "1 2",
        "1.5",
        "0x10",
        "a",
        "1..b",
        "\u0663",
        "1;2",
    ],
)
def test_a_malformed_text_raises_value_error(text):
    with pytest.raises(ValueError):
        parse(text)


@pytest.mark.parametrize("text", ["3..1", "0..-1", "1..3,9..8", "-1..-2"])
def test_reversed_ends_raise_value_error(text):
    with pytest.raises(ValueError):
        parse(text)


@pytest.mark.parametrize("text", [None, 13, b"1..3", ["1..3"], Span(1, 3)])
def test_a_text_that_is_not_a_str_raises_type_error(text):
    with pytest.raises(TypeError):
        parse(text)


@pytest.mark.parametrize("spans", [[(1, 3)], [1, 2], "1..3", None, 5])
def test_render_refuses_what_is_not_an_iterable_of_spans(spans):
    with pytest.raises(TypeError):
        render(spans)
