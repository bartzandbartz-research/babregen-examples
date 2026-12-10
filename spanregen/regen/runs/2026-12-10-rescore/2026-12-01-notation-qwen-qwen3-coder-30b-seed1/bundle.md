# Regeneration bundle: spanregen.notation

Write `src/spanregen/notation.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The text notation of a set of integers, such as `-3..2,7,10..12`: `parse(text)` reads it and `render(spans)` writes it. The module is two public functions without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `notation` may import: span, spanset
- `depends_on`, what this unit may import: spanregen.span; spanregen.spanset
- convention: Python >= 3.13, standard library only: [project].dependencies stays empty
- convention: one module per unit; the package __init__ re-exports the public names
- convention: the ends of a span are Python ints; no floating-point arithmetic
- convention: a set of integers leaves a function as a tuple of spans in normal form
- convention: Google-style docstring with a live ```{python} Examples block for every public name
- open choice: how Span is built (a dataclass, a NamedTuple subclass, a class with __slots__)
- open choice: the algorithm (sorting and merging, a sweep over the ends)
- open choice: how the text is read (a regular expression, a hand-written scanner)
- open choice: private helpers and their names
- open choice: the wording of error messages

## Intent

### NOT-1

- scope: render
- invariant: `render` writes the normal form of its argument: the spans in increasing order with a comma and no space between them, a span of one integer as that integer, every other span as `lo..hi`, and the empty set as the empty string. Equal sets have equal texts.
- reason: The text is compared and stored. An implementation that writes the spans as they came, or `7..7` for a single integer, gives two texts for one set.
- evaluations: test_render_writes_the_canonical_text, test_render_writes_the_normal_form_of_any_collection
- decisions: notation-grammar, normal-form

### NOT-2

- scope: parse, render
- invariant: `parse(render(spans))` is the normal form of `spans`, and `render(parse(text))` is the canonical text of the set that `text` describes. `parse` returns a `tuple` in normal form whatever the order of the items, ignores white space around an integer, and reads a text that is empty or of white space only as the empty set.
- reason: The separator is two dots because the ends may be negative: `-3..-1` is a span. An implementation that follows the notation of page ranges splits at the hyphen and breaks at the first negative integer.
- evaluations: test_parse_reads_known_texts, test_parse_returns_the_normal_form_whatever_the_order_of_the_items, test_reading_the_written_text_gives_the_same_set, test_writing_a_read_text_gives_the_canonical_text, test_white_space_around_an_integer_is_ignored, test_a_text_without_items_is_the_empty_set
- decisions: notation-grammar

### NOT-3

- scope: parse
- invariant: A text that is not of the grammar raises `ValueError`: an empty item as in `1,,2` or after a trailing comma, a sign `+`, an underscore, a digit outside `0` to `9`, a third dot, a single dot, white space inside an integer, and reversed ends such as `3..1`.
- reason: `int()` accepts `+3`, `1_0` and the digits of other scripts, and `split` drops nothing and complains about nothing. An implementation built from the two reads more than the grammar allows, and a typing error becomes a set.
- evaluations: test_a_malformed_text_raises_value_error, test_reversed_ends_raise_value_error
- decisions: notation-grammar

### NOT-4

- scope: parse, render
- invariant: `parse` raises `TypeError` for a text that is not a `str`, also for `bytes`. `render` raises `TypeError` for an argument that is not an iterable of spans, also for a string in the text notation.
- reason: The two functions are inverse to each other and easy to confuse. `render("1..3")` must not return a text, and `parse(b"1..3")` must not read bytes as if they were text.
- evaluations: test_a_text_that_is_not_a_str_raises_type_error, test_render_refuses_what_is_not_an_iterable_of_spans
- decisions: notation-grammar

## Provenance

### normal-form: Every set of integers has exactly one normal form

- status: active, date 2026-12-01, approved by bartzbeielstein
- driver: The same set of integers can be written with many collections of spans. If functions returned any of them, two results could be the same set and compare unequal, and every caller would have to merge spans before a comparison.
- decision: The normal form of a set is the tuple of its spans in increasing order in which no two spans overlap and no two spans touch. Because the members are integers, Span(1, 3) and Span(4, 5) touch and are one span, Span(1, 5). Every function of the package that returns a set returns its normal form, and accepts its arguments in any form. Two sets are equal exactly if their normal forms are equal. The normal form is a tuple, so it is immutable and can be a key of a dict.
- rejected: merge overlapping spans only, and keep touching spans apart (1..3,4..5 and 1..5 would be the same integers in two forms)
- rejected: require arguments in normal form and reject every other collection (every caller would call normalize first, and a forgotten call would be an error far from its cause)
- rejected: a class SpanSet with operators (it adds state and a second public type; functions on tuples keep each unit small enough for one model session)
- evidence: file:src/spanregen/spanset.py
- evidence: file:tests/test_regen_eval_spanset.py
- assumes: the sets have few spans, so that sorting them at every call costs nothing that matters

### notation-grammar: The text notation separates the ends of a span with two dots

- status: active, date 2026-12-01, approved by bartzbeielstein
- driver: A set of integers has to be read from and written to text, for a command line or a configuration file. The familiar notation of page ranges, 1-3,7, uses the hyphen for two things once negative integers are allowed.
- decision: (1) Grammar: a text is a list of items separated by commas; an item is an integer or two integers with `..` between them, the smaller one first; an integer is an optional `-` and one or more of the digits 0 to 9. White space around an integer is ignored. An empty text, or one of white space only, is the empty set. (2) Reading is tolerant in order: items may come in any order and may overlap, and the result is the normal form. Reading is strict in form: an empty item, as in `1,,2` or after a trailing comma, a sign `+`, an underscore, a digit outside 0 to 9, a third dot and reversed ends raise ValueError. (3) Writing is canonical: the normal form, a comma without a space between spans, a span of one integer as that integer. Reading the written text gives the same set.
- rejected: the hyphen between the ends, as in page ranges (-3--1 and 1--1 are hard to read, and the sign and the separator need a rule of their own)
- rejected: accept every text that int() accepts as an integer (int() accepts `+3`, `1_000` and digits of other scripts, and the written form would no longer be the only form of a number)
- rejected: reversed ends as the same span (9..1 is more likely a typing error than a span)
- evidence: file:src/spanregen/notation.py
- assumes: the text is written by people or by render, and is short

## Public contract (signatures and docstrings, no bodies)

```python
"""The text notation of a set of integers, such as ``-3..2,7,10..12``."""


def render(spans: Iterable[Span]) -> str:
    """Return the canonical text of the set of integers that `spans` cover.

    The text lists the spans of the normal form in increasing order, separated by a
    comma without a space. A span of one integer is written as that integer, every
    other span as ``lo..hi``. The empty set is the empty string.

    Args:
        spans: Any iterable of spans; it need not be in normal form.

    Returns:
        str: The canonical text, for which ``parse(render(spans))`` is the normal
        form of `spans`.

    Raises:
        TypeError: If `spans` is not iterable, or an item of it is not a `Span`.

    Examples:
        ```{python}
        from spanregen.notation import render
        from spanregen.span import Span

        print(render([Span(10, 12), Span(7, 7), Span(-3, 0), Span(1, 2)]))
        ```
    """
    ...


def parse(text: str) -> tuple[Span, ...]:
    """Read a set of integers from its text notation and return its normal form.

    The text is a list of items that are separated by commas. An item is an integer,
    or two integers with ``..`` between them, the smaller one first. An integer is an
    optional ``-`` that is followed by one or more of the digits ``0`` to ``9``.
    White space around an integer is ignored. The items may come in any order and
    may overlap. A text that is empty or holds white space only is the empty set.

    Args:
        text: The text notation, a ``str``.

    Returns:
        tuple[Span, ...]: The normal form of the set.

    Raises:
        TypeError: If `text` is not a ``str``.
        ValueError: If an item is empty or malformed, or its first integer is larger
            than its second.

    Examples:
        ```{python}
        from spanregen.notation import parse

        print(parse("10..12, 7, -3..0, 1..2"))
        ```
    """
    ...
```

## Contracts of dependencies

### spanregen.span

```python
@dataclass(frozen=True, order=True)
class Span:
    """The integers from `lo` to `hi`, both ends included.

    A span is a value: it cannot be changed, two spans with the same ends are equal
    and have the same hash, and spans are ordered by `lo` first and by `hi` second.
    `len(span)` is the number of integers in the span, and `k in span` says whether
    the integer `k` lies in it.

    Args:
        lo: The smallest integer of the span, an ``int``.
        hi: The largest integer of the span, an ``int`` of at least `lo`.

    Raises:
        TypeError: If `lo` or `hi` is not an ``int``, or is a ``bool``.
        ValueError: If `lo` is larger than `hi`.

    Examples:
        ```{python}
        from spanregen.span import Span

        span = Span(-3, 2)
        print(len(span), 0 in span, 3 in span, Span(7, 7) < Span(7, 9))
        ```
    """
    lo: int
    hi: int

    def __post_init__(self) -> None:
        ...

    def __len__(self) -> int:
        """The number of integers in the span, at least 1."""
        ...

    def __contains__(self, value: object) -> bool:
        """Whether `value` is an ``int`` (not a ``bool``) between `lo` and `hi`."""
        ...
```

### spanregen.spanset

```python
def normalize(spans: Iterable[Span]) -> tuple[Span, ...]:
    """Return the normal form of the set of integers that `spans` cover.

    The normal form is a tuple of spans in increasing order in which no two spans
    overlap and no two spans touch: between two neighbours lies at least one integer
    that the set does not contain. ``Span(1, 3)`` and ``Span(4, 5)`` touch and become
    ``Span(1, 5)``. Two collections of spans cover the same integers exactly if their
    normal forms are equal. The empty set is the empty tuple.

    Args:
        spans: Any iterable of spans, in any order, with overlaps and repetitions.

    Returns:
        tuple[Span, ...]: The normal form.

    Raises:
        TypeError: If `spans` is not iterable, or an item of it is not a `Span`.

    Examples:
        ```{python}
        from spanregen.span import Span
        from spanregen.spanset import normalize

        print(normalize([Span(7, 9), Span(1, 3), Span(4, 5), Span(8, 8)]))
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_notation.py`

```python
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
```

## Consumers (must keep working)

- `src/spanregen/__init__.py` (code): re-exports parse and render
- `scripts/demo.py` (code): reads two sets and prints the results
- `README.md` (doc): shows the notation and a round trip
