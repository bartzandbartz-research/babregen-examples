# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle: "Architecture" — open choice on algorithm**
   The bundle explicitly marks the algorithm as an open choice ("iteration or fast doubling"). The module chooses simple iterative accumulation via tuple unpacking (`a, b = 0, 1`). This is correct and O(n) time but does not scale to very large indices; no performance constraint in the intent items forces a faster algorithm.

2. **Bundle: "Architecture" — open choice on private helpers**
   The bundle lists this as an open choice. The module introduces none: all logic lives inside `fibonacci`. This is consistent with "one module per function."

3. **Bundle: FIB-3 & Public contract — error message wording**
   The Architecture section marks the wording of error messages as an open choice; no intent item prescribes exact text. The module chooses `"expected an int, got {type(n).__name__!s}"` for `TypeError` and `"n must be non-negative"` for `ValueError`. These are reasonable but arbitrary among many possible phrasings.

4. **Bundle: FIB-3 — ordering of type checks (bool vs. negative)**
   Because Python's `bool` is a subclass of `int`, the check order matters. If someone passes `False` (which equals 0 and is negative-or-zero), both a "not an int" error and a "negative" error could theoretically apply depending on interpretation. The module checks `isinstance(n, bool)` first, which correctly raises `TypeError` before any value-based check runs.

5. **Bundle: Public contract — import path in the Examples block**
   The docstring example reads `from mathregen.fibonacci import fibonacci`. This is a fully-qualified absolute import that assumes the package is installed or on `sys.path`. It is copied verbatim from the bundle's public contract, so it was not ambiguous at generation time—but it *is* fragile in isolation (e.g., running the file directly). The module preserves it unchanged.

6. **Bundle: "Architecture" — allowed imports**
   Both "allowed" and "depends_on" say nothing inside the package may be imported; they also say no external dependency is needed. The bundle never explicitly states whether standard-library imports (e.g., `functools`, `math`) are permitted, though the convention line says "standard library only." The module imports nothing at all.

7. **Bundle: FIB-1 — docstring sequence listing vs. actual definition**
   The docstring in the public contract says the sequence is "0, 1, 1, 2, 3, 5, 8, …" and the intent confirms `fibonacci(0) == 0`. There is no ambiguity here—the bundle is consistent—but a reader unfamiliar with the convention might expect 1-based indexing. The module faithfully follows index-0 convention throughout.

8. **Bundle: "Architecture" — Python >= 3.13**
   The convention says Python ≥ 3.13, but nothing in the implementation actually uses any feature newer than Python 3.0 (basic function definition, `isinstance`, tuple unpacking). No ambiguity in behaviour; just an unused constraint that could have motivated type-annotation syntax choices (`int | None` etc.) which are irrelevant here since the signature is fixed at `n: int -> int`.

9. **Bundle: Durable evaluations — no test for extremely large indices**
   The tests check up to index 200 but never stress-test with, say, index 10 000 or more. The iterative algorithm works correctly at any scale (Python's arbitrary-precision integers guarantee exactness), but the bundle is silent on whether a performance bound exists. The module makes no performance promises beyond correctness.

10. **Bundle: "Consumers" — `__init__.py` re-export**
    The bundle says the package `__init__` re-exports public names, implying there may be an `__all__` or explicit import. The module file itself does not define `__all__`; it relies on whatever `__init__.py` does externally. This is outside the module's scope but worth noting: if a consumer expects `from mathregen.fibonacci import *` to work, no `__all__` exists to constrain it.

11. **Bundle: FIB-3 — "a float with an integral value such as 3.0"**
    The intent says floats are rejected even when they hold integer values. The module's check (`not isinstance(n, int)`) naturally rejects all non-int types including `float`, so this is handled correctly. However, the bundle does not discuss whether a caller subclassing `int` (e.g., a numpy integer or an `IntSubclass`) should be accepted or rejected. The module uses plain `isinstance`, which accepts any `int` subclass.

12. **Bundle: Public contract — Raises section lists TypeError for bool separately**
    The docstring's Raises block says "If `n` is not an `int`, or is a `bool`." This phrasing implies that `bool` is *not* an `int`, which contradicts Python's type hierarchy. The module's implementation treats them as separate checks (bool first, then int), but the docstring wording could confuse readers who know `isinstance(True, int)` is `True`.

13. **Bundle: "Architecture" — convention says one module per function**
    This implies there might be a companion `primes.py` or other modules in the package. The bundle references these in provenance and consumers sections but provides no content for them. The fibonacci module has no dependency on any sibling, so this is noted only for completeness of the regeneration picture.

14. **Bundle: Durable evaluations — exponential blow-up in test_every_value_is_the_sum_of_the_two_before_it**
    The test calls `fibonacci(n)` for n in range(2, 200), which means each call recomputes from scratch. For index 199 this involves ~199 iterations of addition on ever-growing integers. The test is correct but slow if the algorithm were O(φⁿ). The module's O(n) iterative approach passes comfortably; no memoization or caching is added (and none is requested by any intent item).

15. **Bundle: FIB-3 — silent on whether `n` could be a very large non-negative integer**
    No upper bound is stated or tested. The module imposes none, which is correct—Python's integers are arbitrary precision—but the O(n) loop means an astronomically large index (e.g., 10⁹) would take impractical time. The bundle neither forbids nor warns about this; it is simply unaddressed.
