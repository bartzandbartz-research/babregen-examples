# Regeneration bundle: spanregen.spanset

Write `src/spanregen/spanset.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The normal form of a set of integers, `normalize(spans)`: the spans in increasing order, without overlaps and without touching neighbours. The module is one public function without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `spanset` may import: span
- `depends_on`, what this unit may import: spanregen.span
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

### SET-1

- scope: normalize
- invariant: The result covers exactly the integers of the argument, its spans increase, and between two neighbours lies at least one integer that is not covered. Touching spans are one span: `normalize([Span(4, 5), Span(1, 3)]) == (Span(1, 5),)`. The empty set is `()`, and the normal form of a normal form is itself.
- reason: Texts on intervals of real numbers merge spans that overlap. For integers `1..3` and `4..5` do not overlap and still are the same set as `1..5`; an implementation that follows the texts leaves them apart, and equal sets compare unequal.
- evaluations: test_touching_spans_become_one_span, test_the_empty_set_is_the_empty_tuple, test_every_list_of_up_to_three_spans_gets_the_normal_form_of_its_members, test_the_normal_form_is_increasing_and_has_a_gap_between_neighbours, test_normalizing_a_normal_form_changes_nothing
- decisions: normal-form

### SET-2

- scope: normalize
- invariant: The argument may be any iterable of spans, also an iterator that can be read once, in any order and with repetitions; it is not changed. The result is a `tuple`. The work depends on the number of spans and not on their length.
- reason: The other units pass whatever their caller gave them. An implementation that sorts the list of the caller in place, that reads the argument twice, or that lists the members of a span fails for a caller and not in a simple test.
- evaluations: test_the_order_and_the_repetition_of_the_spans_do_not_matter, test_any_iterable_is_accepted_and_the_result_is_a_tuple, test_the_argument_is_not_changed, test_spans_far_apart_and_long_spans_are_no_effort
- decisions: normal-form

### SET-3

- scope: normalize
- invariant: An item that is not a `Span` raises `TypeError`, also a tuple of two ints and a string in the text notation; so does an argument that is not iterable, and a single `Span` in place of a collection.
- reason: A tuple `(1, 3)` sorts and unpacks like a span, so an implementation without a check accepts it and returns tuples among the spans; the fault appears later, in a unit that reads `.lo`.
- evaluations: test_an_item_that_is_not_a_span_raises_type_error, test_an_argument_that_is_not_an_iterable_of_spans_raises_type_error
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
"""The normal form of a set of integers that is given as spans."""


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

## Durable evaluations

`tests/test_regen_eval_spanset.py`

```python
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
```

## Consumers (must keep working)

- `src/spanregen/__init__.py` (code): re-exports normalize
- `src/spanregen/algebra.py` (code): normalizes its arguments and its union
- `src/spanregen/notation.py` (code): normalizes what it reads and what it writes
- `README.md` (doc): states the normal form and shows that touching spans merge
