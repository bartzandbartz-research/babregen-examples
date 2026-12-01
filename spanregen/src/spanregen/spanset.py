"""The normal form of a set of integers that is given as spans."""

from collections.abc import Iterable

from spanregen.span import Span

__all__ = ["normalize"]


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
    items = list(spans)
    for item in items:
        if not isinstance(item, Span):
            raise TypeError(f"every item must be a Span, not {type(item).__name__}")
    merged: list[Span] = []
    for span in sorted(items):
        if merged and span.lo <= merged[-1].hi + 1:
            if span.hi > merged[-1].hi:
                merged[-1] = Span(merged[-1].lo, span.hi)
        else:
            merged.append(span)
    return tuple(merged)
