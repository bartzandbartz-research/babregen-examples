"""The text notation of a set of integers, such as ``-3..2,7,10..12``."""

from collections.abc import Iterable
from re import match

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

    # Use regex to match the grammar:
    # - integer: optional minus followed by one or more digits
    # - span: integer .. integer (with optional whitespace)
    pattern = r"(-?\d+)\s*\.\.?\s*(-?\d+)|(-?\d+)"
    matches = match(r"^(\s*(?:-?\d+(?:\s*\.\.?\s*-?\d+|,|-?\d+)?\s*,?)*\s*)$", text)
    
    if not matches:
        raise ValueError("Malformed text")

    # Tokenize the string into items
    items = []
    i = 0
    while i < len(text):
        char = text[i]
        if char.isspace():
            i += 1
            continue
        elif char == ',':
            i += 1
            continue
        elif char == '.' and i + 1 < len(text) and text[i+1] == '.':
            # Handle ".."
            i += 2
            continue
        elif char == '-':
            # Could be a negative integer or a separator
            if i + 1 < len(text) and text[i+1].isdigit():
                # It's part of a number
                num_match = match(r"-?\d+", text[i:])
                if num_match:
                    items.append(num_match.group())
                    i += len(num_match.group())
                else:
                    raise ValueError("Malformed text")
            else:
                # Could be a separator
                i += 1
        elif char.isdigit():
            num_match = match(r"\d+", text[i:])
            if num_match:
                items.append(num_match.group())
                i += len(num_match.group())
            else:
                raise ValueError("Malformed text")
        elif char == '0':
            # Handle zero specially to avoid parsing as a digit
            items.append("0")
            i += 1
        else:
            raise ValueError("Malformed text")

    # Parse items into spans
    span_items = []
    i = 0
    while i < len(items):
        item = items[i]
        if ".." in item:
            # It's a span with two numbers separated by ..
            parts = item.split("..")
            if len(parts) != 2:
                raise ValueError("Malformed span")
            try:
                lo = int(parts[0])
                hi = int(parts[1])
            except ValueError:
                raise ValueError("Malformed span")
            if lo > hi:
                raise ValueError("Reversed ends in span")
            span_items.append(Span(lo, hi))
        else:
            try:
                num = int(item)
            except ValueError:
                raise ValueError("Malformed integer")
            span_items.append(Span(num, num))
        i += 1

    # Normalize and return
    return normalize(span_items)
