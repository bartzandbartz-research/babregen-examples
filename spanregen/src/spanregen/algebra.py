"""Union, intersection and difference of sets of integers that are given as spans."""

from collections.abc import Iterable

from spanregen.span import Span
from spanregen.spanset import normalize

__all__ = ["difference", "intersection", "union"]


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
    return normalize([*a, *b])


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
    left, right = normalize(a), normalize(b)
    common: list[Span] = []
    i = j = 0
    while i < len(left) and j < len(right):
        lo = max(left[i].lo, right[j].lo)
        hi = min(left[i].hi, right[j].hi)
        if lo <= hi:
            common.append(Span(lo, hi))
        if left[i].hi < right[j].hi:
            i += 1
        else:
            j += 1
    return tuple(common)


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
    left, right = normalize(a), normalize(b)
    rest: list[Span] = []
    for span in left:
        lo = span.lo
        for cut in right:
            if cut.hi < lo:
                continue
            if cut.lo > span.hi:
                break
            if cut.lo > lo:
                rest.append(Span(lo, cut.lo - 1))
            lo = cut.hi + 1
        if lo <= span.hi:
            rest.append(Span(lo, span.hi))
    return tuple(rest)
