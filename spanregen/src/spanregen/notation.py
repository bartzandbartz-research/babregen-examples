"""The text notation of a set of integers, such as ``-3..2,7,10..12``."""

import re
from collections.abc import Iterable

from spanregen.span import Span
from spanregen.spanset import normalize

__all__ = ["parse", "render"]

_INT = r"-?[0-9]+"
_ITEM = re.compile(rf"\s*({_INT})\s*(?:\.\.\s*({_INT})\s*)?")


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
    return ",".join(
        str(span.lo) if span.lo == span.hi else f"{span.lo}..{span.hi}"
        for span in normalize(spans)
    )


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
        raise TypeError(f"text must be a str, not {type(text).__name__}")
    if not text.strip():
        return ()
    spans: list[Span] = []
    for item in text.split(","):
        match = _ITEM.fullmatch(item)
        if match is None:
            raise ValueError(f"not an integer or lo..hi: {item!r}")
        lo = int(match[1])
        hi = lo if match[2] is None else int(match[2])
        spans.append(Span(lo, hi))  # Span refuses reversed ends with ValueError
    return normalize(spans)
