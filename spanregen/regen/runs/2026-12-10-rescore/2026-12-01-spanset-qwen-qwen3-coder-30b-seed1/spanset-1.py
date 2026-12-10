"""The normal form of a set of integers that is given as spans."""


from collections.abc import Iterable
from itertools import chain

from spanregen.span import Span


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
    # Validate that the input is iterable and each item is a Span
    try:
        spans_list = list(spans)
    except TypeError:
        raise TypeError("spans must be iterable")

    # Check that all items are Span instances
    for item in spans_list:
        if not isinstance(item, Span):
            raise TypeError("All items must be of type Span")

    # Handle empty case
    if not spans_list:
        return ()

    # Sort the spans by their lower bound, then upper bound
    sorted_spans = sorted(spans_list, key=lambda s: (s.lo, s.hi))

    # Merge overlapping or touching spans
    merged = []
    current_start = sorted_spans[0].lo
    current_end = sorted_spans[0].hi

    for span in sorted_spans[1:]:
        # If this span is adjacent or overlapping, extend the current range
        if span.lo <= current_end + 1:
            current_end = max(current_end, span.hi)
        else:
            # Otherwise, save the previous range and start a new one
            merged.append(Span(current_start, current_end))
            current_start = span.lo
            current_end = span.hi

    # Add the last range
    merged.append(Span(current_start, current_end))

    return tuple(merged)
