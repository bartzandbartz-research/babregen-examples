"""A span: a closed interval of integers."""


from dataclasses import dataclass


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
        if not isinstance(self.lo, int) or self.lo is True or self.lo is False:
            raise TypeError(f"lo must be an int, not {type(self.lo).__name__}")
        if not isinstance(self.hi, int) or self.hi is True or self.hi is False:
            raise TypeError(f"hi must be an int, not {type(self.hi).__name__}")
        if self.lo > self.hi:
            raise ValueError(f"lo ({self.lo}) must not be larger than hi ({self.hi})")

    def __len__(self) -> int:
        """The number of integers in the span, at least 1."""
        return self.hi - self.lo + 1

    def __contains__(self, value: object) -> bool:
        """Whether `value` is an ``int`` (not a ``bool``) between `lo` and `hi`."""
        return isinstance(value, int) and not (value is True or value is False) and self.lo <= value <= self.hi
