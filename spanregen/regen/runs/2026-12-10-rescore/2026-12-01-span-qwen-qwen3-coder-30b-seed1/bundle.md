# Regeneration bundle: spanregen.span

Write `src/spanregen/span.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

A span, `Span(lo, hi)`: the integers from `lo` to `hi` with both ends included. The module is one immutable value type; every other unit of the package builds on it.

Pace: slow (the durable evaluations, a clean babregen check and a decision record).

## Architecture (compilation target)

- `allowed`, what `span` may import: nothing inside the package
- `depends_on`, what this unit may import: nothing inside the package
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

### SPAN-1

- scope: Span
- invariant: A span holds both of its ends: `Span(1, 3)` has the members 1, 2 and 3 and the length 3, and `Span(7, 7)` has the length 1. The ends are read as `span.lo` and `span.hi`, `len(span)` is `hi - lo + 1`, and `k in span` is true exactly for the ints from `lo` to `hi`. A value that is not an int, also a bool, is not a member.
- reason: Python excludes the upper end in `range` and in slices, so an implementation written by habit is short by one integer at the upper end, and every unit that builds on the span inherits the fault.
- evaluations: test_a_span_holds_both_of_its_ends, test_membership_and_length_agree_with_the_range_of_integers, test_a_value_that_is_not_an_int_is_not_a_member
- decisions: closed-integer-spans

### SPAN-2

- scope: Span
- invariant: A span is never empty and never holds anything but ints: `lo > hi` raises `ValueError`, and an end that is not an `int` raises `TypeError`; this includes `bool` and a `float` with an integral value such as `3.0`.
- reason: The units above the span compare and subtract its ends without a check of their own. A span with reversed ends or a float end would pass through them and give a wrong set far from the place of the mistake.
- evaluations: test_reversed_ends_raise_value_error, test_an_end_that_is_not_an_int_raises_type_error, test_a_bool_end_raises_type_error
- decisions: closed-integer-spans

### SPAN-3

- scope: Span
- invariant: A span is a value. It cannot be changed after its creation; two spans with the same ends are equal and have the same hash, and a span is not equal to a tuple of its ends; spans are ordered by `lo` first and by `hi` second, with all four comparisons.
- reason: The normal form is a sorted tuple of spans that is compared with `==` and may be the key of a dict. A span that could be changed, or that compared by identity, would make two equal sets unequal; an order by `hi` would sort the spans wrongly for merging.
- evaluations: test_spans_with_equal_ends_are_equal_and_hash_alike, test_a_span_cannot_be_changed, test_spans_are_ordered_by_lo_first_and_by_hi_second
- decisions: normal-form

## Provenance

### closed-integer-spans: A span is a closed interval of Python ints

- status: active, date 2026-12-01, approved by bartzbeielstein
- driver: An interval has two conventions for its upper end, included or excluded, and Python uses the excluded one in range() and in slices. The package has to state one of them before the first caller relies on it. Python also treats a bool as an int.
- decision: A span includes both of its ends: Span(1, 3) holds 1, 2 and 3, and Span(7, 7) holds the single integer 7. A span is never empty, so lo <= hi always holds, and the empty set is a collection without spans. The ends are ints; a bool and a float, also one with an integral value, are refused with TypeError. The text notation 1..3 shows both ends as the reader sees them in the set.
- rejected: half-open spans, as range(lo, hi) (the notation 1..3 would not show the largest member, and a span of one integer would be written 7..8)
- rejected: allow lo > hi as an empty span (the empty set would have many forms, and every function would have to filter them)
- evidence: file:src/spanregen/span.py
- evidence: file:README.md
- assumes: no caller needs intervals of real numbers, where an end can be open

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

## Public contract (signatures and docstrings, no bodies)

```python
"""A span: a closed interval of integers."""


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

## Durable evaluations

`tests/test_regen_eval_span.py`

```python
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
```

## Consumers (must keep working)

- `src/spanregen/__init__.py` (code): re-exports Span
- `src/spanregen/spanset.py` (code): sorts spans and reads lo and hi
- `src/spanregen/algebra.py` (code): builds spans and reads lo and hi
- `src/spanregen/notation.py` (code): builds spans and reads lo and hi
- `README.md` (doc): states that a span includes both ends
- `tests/test_regen_eval_spanset.py` (code): the evaluations of spanset build spans and read lo and hi
- `tests/test_regen_eval_algebra.py` (code): the evaluations of algebra build spans and read lo and hi
- `tests/test_regen_eval_notation.py` (code): the evaluations of notation build spans and read lo and hi
- `tests/test_spanset.py` (code): the unit tests of spanset build spans
- `tests/test_algebra.py` (code): the unit tests of algebra build spans
- `tests/test_notation.py` (code): the unit tests of notation build spans
