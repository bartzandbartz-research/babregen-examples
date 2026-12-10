"""Union, intersection and difference of sets of integers that are given as spans."""

from collections.abc import Iterable
from itertools import chain

from spanregen.span import Span
from spanregen.spanset import normalize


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
    return normalize(chain(a, b))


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
    # Validate inputs
    def _validate_spans(spans, name):
        if not isinstance(spans, Iterable):
            raise TypeError(f"{name} must be iterable")
        for i, span in enumerate(spans):
            if not isinstance(span, Span):
                raise TypeError(f"All items in {name} must be Span instances")
    
    _validate_spans(a, "a")
    _validate_spans(b, "b")

    # Convert to sets of integers for efficient intersection
    def _to_integers(spans):
        integers = set()
        for span in spans:
            integers.update(range(span.lo, span.hi + 1))
        return integers

    set_a = _to_integers(a)
    set_b = _to_integers(b)

    # Create spans from the intersection of integers
    result_spans = []
    current_lo = None
    current_hi = None

    for k in sorted(set_a & set_b):
        if current_lo is None:
            current_lo = k
            current_hi = k
        elif current_hi == k - 1:
            current_hi = k
        else:
            result_spans.append(Span(current_lo, current_hi))
            current_lo = k
            current_hi = k

    if current_lo is not None:
        result_spans.append(Span(current_lo, current_hi))

    return normalize(result_spans)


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
    # Validate inputs
    def _validate_spans(spans, name):
        if not isinstance(spans, Iterable):
            raise TypeError(f"{name} must be iterable")
        for i, span in enumerate(spans):
            if not isinstance(span, Span):
                raise TypeError(f"All items in {name} must be Span instances")
    
    _validate_spans(a, "a")
    _validate_spans(b, "b")

    # Convert to sets of integers for efficient difference
    def _to_integers(spans):
        integers = set()
        for span in spans:
            integers.update(range(span.lo, span.hi + 1))
        return integers

    set_a = _to_integers(a)
    set_b = _to_integers(b)

    # Create spans from the difference of integers
    result_spans = []
    current_lo = None
    current_hi = None

    for k in sorted(set_a - set_b):
        if current_lo is None:
            current_lo = k
            current_hi = k
        elif current_hi == k - 1:
            current_hi = k
        else:
            result_spans.append(Span(current_lo, current_hi))
            current_lo = k
            current_hi = k

    if current_lo is not None:
        result_spans.append(Span(current_lo, current_hi))

    return normalize(result_spans)
