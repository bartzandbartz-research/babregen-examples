# Ambiguities, silences, and contradictions in the regeneration bundle

Below is every point where the bundle left a choice open, said nothing at all, or pulled in two directions. For each I state what the generated module does.

---

1. **Bundle section: Architecture — "open choice: the algorithm"**
 The bundle explicitly marks the algorithm as an open choice (iteration vs. fast doubling). No guidance is given on which to pick; the intent items only constrain correctness, not complexity.
 **Module's choice:** Simple iterative addition (`for _ in range(n): a, b = b, a + b`). This satisfies every invariant and evaluation but has O(n) additions, whereas fast doubling would be O(log n). For very large `n` (say 10⁷), the module is noticeably slower than necessary.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**
 The bundle says private helpers may exist but does not prescribe any.
 **Module's choice:** No private helper functions are defined; all logic lives in `fibonacci` itself. This is valid because the function is short enough that extracting a helper would add no clarity.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
 The bundle leaves error-message text entirely open.
 **Module's choice:** The `TypeError` message reads `"n must be an int, got {type(n).__name__!r}"`; the `ValueError` message reads `"n must be non-negative, got {n}"`. Neither wording is tested by any evaluation, so any string would pass.

4. **Bundle section: FIB-3 / Architecture — `bool` rejection mechanism**
 The bundle states that a `bool` index must raise `TypeError`, but does not prescribe *how* to detect it. In Python, `isinstance(True, int)` is `True`, so the naive check fails for bools. The module must use an additional guard.
 **Module's choice:** Uses `type(n) is not int` as a single gate that rejects both non-int types and `bool` (since `type(True)` is `bool`, not `int`). This is correct but stricter than necessary in one way: see item 5.

5. **Bundle section: FIB-3 — "An index that is not an int raises TypeError"**
 The bundle says to reject non-int types, and specifically calls out `bool` and integral floats like `3.0`. It does not say whether *subclasses of `int`* (e.g., from a hypothetical library) should be accepted or rejected.
 **Module's choice:** Rejects them, because `type(n) is not int` uses exact identity comparison. A subclass instance would raise `TypeError`. This is arguably more defensive than the intent requires; using `isinstance(n, int) and type(n) is bool` would accept subclasses while still rejecting `bool`.

6. **Bundle section: FIB-3 — order of validation (TypeError vs. ValueError)**
 The bundle lists both checks but does not specify which fires first when multiple problems could apply. In practice a value cannot be simultaneously negative and non-int, so this is moot for well-defined inputs, but the ordering choice exists.
 **Module's choice:** `TypeError` is checked before `ValueError`. This matches the order in the docstring's Raises section and the order of evaluation items (FIB-3 lists TypeError after ValueError, but the module reverses that; no test constrains the order).

7. **Bundle section: Architecture — "allowed" vs. "depends_on"**
 Both fields say "nothing inside the package." The bundle imports nothing from outside either, so this is not a real ambiguity for `fibonacci.py` itself. However, it raises the question of whether the module could have used a standard-library facility (e.g., `functools.lru_cache` on a recursive definition) and chose not to.
 **Module's choice:** Imports nothing at all — no standard library, no third-party code. The iterative loop needs none.

8. **Bundle section: Architecture — "convention: Python >= 3.13"**
 The bundle states the target is Python ≥ 3.13 but does not say whether modern syntax (e.g., `match`, pattern matching, or new typing features) should be used if available. The function signature uses a simple type annotation that works on any Python 3.
 **Module's choice:** Uses only syntax valid since Python 3.0 (`def fibonacci(n: int) -> int`). No version-specific feature is exercised.

9. **Bundle section: Public contract — docstring `Examples` block**
 The example block prints the first ten Fibonacci numbers but does not show what the expected output is, nor does it demonstrate error handling. A reader cannot tell from the docstring alone whether the list starts `[0, 1, ...]` or `[1, 1, ...]`.
 **Module's choice:** Keeps the example block verbatim from the contract (printing indices 0–9). The first line of the docstring prose disambiguates by stating `fibonacci(0) == 0`, but the example output is not shown inline.

10. **Bundle section: FIB-1 — "index counted from 0" vs. common convention**
 The intent item explicitly acknowledges that two conventions exist and warns against picking the wrong one, which implies the other convention was a real possibility. However, it does not discuss whether callers who expect the *other* convention (starting at index 1 with `fib(1) = 1`) should receive a warning or documentation note beyond the docstring.
 **Module's choice:** Follows the zero-indexed convention (`fibonacci(0) == 0`) as instructed. No compatibility shim, deprecation path, or alternate entry point is provided for callers expecting one-based indexing.

11. **Bundle section: Architecture — "convention: one module per function; the package `__init__` re-exports"**
 The bundle says the package `__init__.py` re-exports public names but does not provide its content. The generated module is a standalone file; whether it needs an `__all__` to control what gets exported is left unstated.
 **Module's choice:** No `__all__` is defined. The single public name `fibonacci` is importable by default. If the package later adds more names, explicit export control would be needed in `__init__.py`, not here.

12. **Bundle section: Durable evaluations — no test for very large indices or performance**
 The tests check `fibonacci(200)` but never stress-test with a very large index (e.g., 10⁵ or 10⁶). If the algorithm were changed to something asymptotically worse, no evaluation would catch it. Conversely, if the bundle intended fast doubling for performance reasons, this is never stated.
 **Module's choice:** Uses O(n) iteration, which handles `fibonacci(200)` instantly and `fibonacci(10⁶)` in well under a second on modern hardware. No performance guarantee beyond correctness is encoded.

13. **Bundle section: FIB-2 — "exact for every index"**
 The invariant says the result is exact "however large," but provides no upper bound or test for extremely large indices where Python's arbitrary-precision integers would require significant memory and time (e.g., `fibonacci(10⁹)` has ~2×10⁸ digits).
 **Module's choice:** Accepts any non-negative int without imposing an artificial limit. The iterative loop will succeed but may be slow for astronomically large indices; no guard or early rejection is applied.

14. **Bundle section: Public contract — type annotation vs. runtime check**
 The signature says `n: int`, which in Python's type system already excludes `bool` (under strict typing). Yet FIB-3 explicitly requires a runtime `TypeError` for `bool`. This creates a tension: the annotation suggests `int` is fine, but the intent overrides it at runtime. The bundle does not discuss whether the annotation should be tightened (e.g., to exclude bools via overloads or protocols).
 **Module's choice:** Keeps the annotation as `n: int` and enforces the stricter rule at runtime. The annotation remains a hint for static checkers, which will not catch the `bool` case unless they perform additional analysis.
