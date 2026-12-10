"""The text notation of a set of integers, such as ``-3..2,7,10..12``."""

from collections.abc import Iterable
from re import findall, match

from spanregen.span import Span
from spanregen.spanset import normalize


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
    if not isinstance(spans, Iterable):
        raise TypeError("spans must be iterable")
    # Ensure all items are Spans
    try:
        spans = list(spans)
    except TypeError:
        raise TypeError("spans must be iterable")
    
    # Check that all items are Spans
    for item in spans:
        if not isinstance(item, Span):
            raise TypeError("All items must be of type Span")
    
    # Normalize the spans to get normal form
    norm_spans = normalize(spans)
    
    # Render the normalized spans
    parts = []
    for span in norm_spans:
        if span.lo == span.hi:
            parts.append(str(span.lo))
        else:
            parts.append(f"{span.lo}..{span.hi}")
    
    return ",".join(parts)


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
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    # Handle empty or whitespace-only strings
    if not text.strip():
        return ()

    # Match all integers and spans in the format `int..int` or just `int`
    # First, let's break it down into tokens:
    # - A token is either an integer or a span like `int..int` 
    tokens = findall(r"(-?\d+)(?:\s*\.\.?\s*(-?\d+))?", text)
    if not tokens:
        raise ValueError("Malformed text")

    span_items = []
    for token in tokens:
        if len(token) == 2 and token[1] != "": # It's a span
            try:
                lo = int(token[0])
                hi = int(token[1])
            except ValueError:
                raise ValueError("Malformed span")
            if lo > hi:
                raise ValueError("Reversed ends in span")
            span_items.append(Span(lo, hi))
        else: # It's a single integer
            try:
                num = int(token[0])
            except ValueError:
                raise ValueError("Malformed integer")
            span_items.append(Span(num, num))

    # Normalize and return
    return normalize(span_items)
