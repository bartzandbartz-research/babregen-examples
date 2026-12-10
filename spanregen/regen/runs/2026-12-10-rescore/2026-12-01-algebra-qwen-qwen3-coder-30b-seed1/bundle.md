# Regeneration bundle: spanregen.algebra

Write `src/spanregen/algebra.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The set algebra of sets of integers that are given as spans: `union(a, b)`, `intersection(a, b)` and `difference(a, b)`. The module is three public functions without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `algebra` may import: span, spanset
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

### ALG-1

- scope: union, intersection, difference
- invariant: For all sets A and B the results cover exactly the integers of `A | B`, `A & B` and `A - B` of Python sets. `difference(a, b)` holds what lies in `a` and not in `b`. The empty set behaves as in set algebra.
- reason: The faults of such code sit at the ends of the spans: a cut that removes one integer too many, an intersection that loses a span of one integer, a difference that stops after the first cut. A few examples do not find them; every pair of sets of a small universe does.
- evaluations: test_known_values, test_every_pair_of_sets_agrees_with_the_set_algebra_of_python, test_the_empty_set_behaves_as_in_set_algebra
- decisions: closed-integer-spans

### ALG-2

- scope: union, intersection, difference
- invariant: Every result is a `tuple` in normal form. The arguments may be any iterables of spans, also iterators that can be read once, need not be in normal form, and are not changed.
- reason: A walk over two sorted lists is only correct if both lists are in normal form. An implementation that assumes this of its arguments gives wrong sets for a caller who passes spans as they came, and no error.
- evaluations: test_the_arguments_need_not_be_in_normal_form, test_iterators_are_accepted_and_the_result_is_a_tuple, test_the_arguments_are_not_changed
- decisions: normal-form

### ALG-3

- scope: union, intersection, difference
- invariant: The work depends on the number of spans and not on their length: sets with spans of 10**15 integers are computed at once.
- reason: The shortest correct implementation turns both arguments into Python sets of integers and back. It passes every test on a small universe and never returns for a span that a caller uses for "everything from here on".
- evaluations: test_long_spans_are_no_effort
- decisions: normal-form

### ALG-4

- scope: union, intersection, difference
- invariant: An argument that is not iterable, or an item that is not a `Span`, raises `TypeError` in either position, also when the other argument is the empty set.
- reason: An implementation that returns early for an empty argument does not look at the other one, so `intersection([], "1..3")` returns the empty set and hides the mistake of the caller.
- evaluations: test_an_item_that_is_not_a_span_raises_type_error, test_an_argument_that_is_not_iterable_raises_type_error
- decisions: closed-integer-spans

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
"""Union, intersection and difference of sets of integers that are given as spans."""


def union(a: Iterable[Span], b: Iterable[Span]) -> tuple[Span, ...]:
    """Return the integers that lie in `a` or in `b`, in normal form.

    Args:
        a: Any iterable of spans; it need not be in normal form.
        b: Any iterable of spans; it need not be in normal form.

    Returns:
        tuple[Span, ...]: The normal form of the union.

    Raises:
        TypeError: If an argument is not iterable, or an item is not a `Span`.

    Examples:
        ```{python}
        from spanregen.algebra import union
        from spanregen.span import Span

        print(union([Span(1, 3)], [Span(4, 5), Span(9, 9)]))
        ```
    """
    ...


def intersection(a: Iterable[Span], b: Iterable[Span]) -> tuple[Span, ...]:
    """Return the integers that lie in `a` and in `b`, in normal form.

    Args:
        a: Any iterable of spans; it need not be in normal form.
        b: Any iterable of spans; it need not be in normal form.

    Returns:
        tuple[Span, ...]: The normal form of the intersection.

    Raises:
        TypeError: If an argument is not iterable, or an item is not a `Span`.

    Examples:
        ```{python}
        from spanregen.algebra import intersection
        from spanregen.span import Span

        print(intersection([Span(1, 6)], [Span(0, 2), Span(5, 9)]))
        ```
    """
    ...


def difference(a: Iterable[Span], b: Iterable[Span]) -> tuple[Span, ...]:
    """Return the integers that lie in `a` and not in `b`, in normal form.

    Args:
        a: Any iterable of spans; it need not be in normal form.
        b: Any iterable of spans; it need not be in normal form.

    Returns:
        tuple[Span, ...]: The normal form of the difference.

    Raises:
        TypeError: If an argument is not iterable, or an item is not a `Span`.

    Examples:
        ```{python}
        from spanregen.algebra import difference
        from spanregen.span import Span

        print(difference([Span(1, 9)], [Span(3, 4), Span(9, 12)]))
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

`tests/test_regen_eval_algebra.py`

```python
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
```

## Consumers (must keep working)

- `src/spanregen/__init__.py` (code): re-exports union, intersection and difference
- `scripts/demo.py` (code): prints the three results for two sets
- `README.md` (doc): shows a difference
