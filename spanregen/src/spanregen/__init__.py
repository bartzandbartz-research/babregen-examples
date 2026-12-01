"""Sets of integers as spans, kept regenerable with babregen."""

from spanregen.algebra import difference, intersection, union
from spanregen.notation import parse, render
from spanregen.span import Span
from spanregen.spanset import normalize

__all__ = [
    "Span",
    "difference",
    "intersection",
    "normalize",
    "parse",
    "render",
    "union",
]
