# Ambiguity / silence / contradiction register for `fibonacci.py`

1. **Bundle § Architecture — "open choice: the algorithm"**  
   *Problem:* The bundle leaves it open whether to use iteration, fast doubling, or another strategy. There is no performance target stated (e.g., maximum expected `n`, time complexity requirement).  
   *Module's choice:* Simple O(n) iterative loop with two accumulators (`a, b = 0, 1`). This is the most readable and has no recursion depth limit; it is not optimized for very large `n`.

2. **Bundle § Architecture — "open choice: private helpers and their names"**  
   *Problem:* The bundle says private helpers are an open choice but does not say whether any are needed or what they should be called.  
   *Module's choice:* No private helpers; the entire computation is inlined into `fibonacci` itself.

3. **Bundle § Architecture — "open choice: the wording of error messages"**  
   *Problem:* The bundle explicitly marks error message wording as an open choice, yet FIB-3 specifies which exception types to raise. No guidance on message format (f-string style, whether to include the offending value, capitalization).  
   *Module's choice:* f-strings that name the parameter and show the actual type or value (`"n must be an int, got {type(n).__name__}"`, `"n must be non-negative, got {n}"`). Lowercase start.

4. **Bundle § FIB-3 vs. Python semantics — `bool` rejection**  
   *Problem:* FIB-3 says a `bool` raises `TypeError`. In Python, `isinstance(True, int)` is `True`, so a naive `isinstance(n, int)` check would accept booleans. The bundle states the requirement but does not prescribe the implementation technique (separate isinstance check before the general one, explicit type check, etc.).  
   *Module's choice:* Two separate checks: first `if isinstance(n, bool): raise TypeError`, then `if not isinstance(n, int): raise TypeError`. This ensures booleans are caught even though they satisfy `isinstance(…, int)`.

5. **Bundle § Public contract — type annotation vs. runtime reality**  
   *Problem:* The signature says `n: int`, but FIB-3 requires rejecting values that Python would otherwise coerce (bool, float with integral value). The bundle does not discuss whether the annotation is purely documentary or should be enforced at runtime via a decorator or protocol.  
   *Module's choice:* Runtime checks only inside the function body; no decorator, no `__annotations__` enforcement.

6. **Bundle § FIB-3 — float with integral value**  
   *Problem:* The intent says "a `float` with an integral value such as `3.0`" raises `TypeError`, but the durable tests only parametrize `[1.0, 2.5, "3", None, [1]]`. There is no test for a float that happens to be integral (e.g., `4.0`). The bundle doesn't clarify whether *all* floats are rejected or only non-integral ones.  
   *Module's choice:* All non-`int`, non-`bool` types are rejected via the single `not isinstance(n, int)` check. This covers every float (integral or not) without special-casing.

7. **Bundle § Purpose — "one public function without state"**  
   *Problem:* The bundle says the module is one public function without state but does not specify whether a `__all__` list should be defined, nor whether any other names (constants, type aliases) may appear.  
   *Module's choice:* No `__all__`; only the single function `fibonacci` is defined at module level.

8. **Bundle § Architecture — "convention: one module per function; the package `__init__` re-exports"**  
   *Problem:* The bundle mentions this convention but does not provide or specify the contents of `__init__.py`. It is unclear whether the module itself should import anything to satisfy a circular-reference concern.  
   *Module's choice:* The module imports nothing from inside the package (consistent with "may import from: nothing inside the package").

9. **Bundle § FIB-1 — indexing convention**  
   *Problem:* While FIB-1 and the provenance section are clear that `fibonacci(0) == 0`, the bundle also mentions a competing convention (`1, 1, 2, …` from index 1). There is no explicit statement about what happens if someone calls `fibonacci(-1)` to get the "previous" element—whether it should be defined via negative indexing or simply rejected.  
   *Module's choice:* Negative indices raise `ValueError`. No negative-index Fibonacci extension (e.g., `F(-n) = (-1)^{n+1} F(n)`) is provided.

10. **Bundle § Architecture — "Python >= 3.13"**  
    *Problem:* The bundle targets Python ≥ 3.13 but does not specify whether any 3.12+/3.13-only features (e.g., `type` statement, new pattern-matching syntax) should be used. It is also unclear whether the type annotation `n: int -> int` should use PEP 604 union syntax or remain simple.  
    *Module's choice:* No version-specific syntax beyond what works in any Python ≥ 3.10 (type hints, f-strings). The code is forward-compatible but does not leverage new language features.

11. **Bundle § Durable evaluations — `assert type(fibonacci(200)) is int`**  
    *Problem:* The test asserts the return type with `is`, which would fail if a subclass of `int` were returned. The bundle doesn't discuss whether the function should guard against returning an `int`-like object (e.g., from a library) or whether plain Python `int` arithmetic suffices.  
    *Module's choice:* Plain integer addition guarantees the result is exactly `int`; no coercion or wrapping is applied.

12. **Bundle § Public contract — docstring example block**  
    *Problem:* The bundle provides a complete public-contract docstring including an example block, but does not say whether the implementation must reproduce that docstring verbatim or may expand it.  
    *Module's choice:* The module reproduces the docstring exactly as given in the "Public contract" section of the bundle (same wording, same example).

13. **Bundle § Consumers — `scripts/table.py` and `README.md`**  
    *Problem:* These are listed as consumers that must keep working, but no interface contract beyond the function signature is provided for them (e.g., does `table.py` import `fibonacci` directly or via the package?). The module has no way to verify this.  
    *Module's choice:* Nothing is done inside `fibonacci.py` to accommodate consumers; it only defines the public function. Re-export and table generation are assumed to be handled elsewhere.

14. **Bundle § FIB-2 — "exact for every index, however large"**  
    *Problem:* The bundle says results are exact for every index but does not state an upper bound on `n` or a performance expectation. An O(n) loop is correct but may be impractically slow for very large indices (e.g., n = 10⁷). The bundle doesn't say whether the implementation should optimize beyond linear time.  
    *Module's choice:* Simple iterative loop; no fast-doubling or matrix-exponentiation optimization. Correctness over speed, consistent with "Pace: fast" referring to development pace rather than runtime performance.

15. **Bundle § FIB-3 — error for `bool` vs. general non-int**  
    *Problem:* The bundle lists `TypeError` for both "not an int" and "is a bool", but doesn't specify whether the error message should differ between these two cases or be identical.  
    *Module's choice:* Both raise `TypeError` with the same message format (`f"n must be an int, got {type(n).__name__}"`). For `True`/`False`, this produces `"n must be an int, got bool"`; for other types it shows their type name. The messages are structurally identical but naturally differ in the type-name portion.
