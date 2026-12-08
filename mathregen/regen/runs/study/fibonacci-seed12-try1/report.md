# Ambiguities, silences, and contradictions in the bundle, and choices made by `fibonacci.py`

---

1. **Bundle: Architecture — "Open choice: the algorithm"**  
   The bundle lists fast doubling as an alternative to iteration but gives no guidance on when each is appropriate or whether either has a performance requirement beyond "fast." The module chooses **simple iterative O(n) addition**, which is correct for all tested indices (up to 200 in the tests) but would be noticeably slower than fast doubling for very large `n` (e.g., n = 1 000 000).

2. **Bundle: Intent FIB-3 / Architecture — "Open choice: the wording of error messages"**  
   No constraint is given on message text, format, or language. The module raises `TypeError(f"n must be an int, not {type(n).__name__}")` and `ValueError(f"n must be non-negative, got {n}")`. Any other wording would satisfy the bundle equally well; tests only check exception types.

3. **Bundle: Intent FIB-3 — Silent on whether a subclass of `int` is accepted**  
   The intent says "an index that is not an `int` raises `TypeError`; this includes `bool`, and a `float` with an integral value such as `3.0`." It does not say what should happen for other `int` subclasses (e.g., `enum.IntEnum`). The module uses `isinstance(n, int)`, which **accepts every subclass of `int` except that it separately rejects `bool`**. An alternative reading — "only the exact type `int`" — would use `type(n) is not int`.

4. **Bundle: Intent FIB-3 — Silent on whether negative Fibonacci numbers (F(−n)) should be supported**  
   The intent only says a negative index raises `ValueError`, so the module does that. But mathematically, `fibonacci(-1)` could return 1 under the identity F(−n) = (−1)^(n+1)·F(n). The bundle never discusses this; the module simply rejects all negatives.

5. **Bundle: Purpose — "The module is one public function without state"**  
   This says nothing about whether a private cache or memoization table may exist at module scope. The module chooses no caching, keeping the module fully stateless. A future implementation could add `functools.lru_cache` or a dict-based memo without violating any stated rule.

6. **Bundle: Architecture — "this unit may import: nothing inside the package"**  
   This constrains imports from *inside* the package but is silent on whether the module may import from the standard library (e.g., `functools`, `sys`). The module imports nothing at all, which is consistent with both readings.

7. **Bundle: Durable evaluations — No test for a very large index**  
   FIB-2 says "exact for every index, however large," but the largest tested value is `fibonacci(200)`. There is no stress test (e.g., n = 10 000). The iterative approach chosen by the module will work correctly but may be slow for indices far beyond what is tested.

8. **Bundle: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**  
   This is stated as a convention, not an enforced constraint on intermediate computation. It does not say whether the *input type annotation* should also reject `int` subclasses or only enforce at runtime. The module enforces at runtime via `isinstance` checks but relies on the static type hint `n: int` for no additional guarantee beyond documentation.

9. **Bundle: Intent FIB-1 — "Two conventions are in use"**  
   The intent acknowledges two indexing conventions exist but does not say whether the function should detect which one the caller intends or provide an alternative entry point. It commits to counting from 0 only. The module follows this, offering no way to get the other convention (where F(1) = 1 is the first non-trivial term).

10. **Bundle: Architecture — "open choice: private helpers and their names"**  
    The bundle explicitly leaves room for private helper functions but does not say whether they are allowed or discouraged. The module chooses to have none; all logic lives in `fibonacci` itself.

11. **Bundle: Intent FIB-3 — Silent on the order of validation checks**  
    If a caller passes a value that is both negative and non-int (impossible for built-in types, but conceivable for a custom class), no priority between `TypeError` and `ValueError` is specified. The module checks `bool` first, then general type, then negativity — so the type check always takes precedence over the range check.

12. **Bundle: Architecture — "convention: Google-style docstring with a live ```{python} Examples block"**  
    The bundle's public contract already contains the full docstring including an example block that calls `from mathregen.fibonacci import fibonacci`. This is simultaneously a specification and an implementation artifact; it is unclear whether the implementer was expected to reproduce the docstring verbatim or write their own. The module reproduces it exactly, which may be correct but leaves no room for improvement (e.g., adding doctest assertions inside the example block).

13. **Bundle: Durable evaluations — `test_a_large_value_is_an_exact_int` checks `type(fibonacci(200)) is int`**  
    This uses identity comparison on the type, which would fail if a subclass of `int` were returned. The module returns plain `int` from its arithmetic (Python's built-in `+` on two `int`s always yields `int`), so this passes. But the bundle does not explicitly state that the return type must be exactly `int`, only "is an `int`."

14. **Bundle: Architecture — "convention: one module per function; the package `__init__` re-exports the public names"**  
    This is a project-level convention, not something this module can enforce. The module itself has no visibility into whether `__init__.py` correctly re-exports it. If the re-export is missing or broken, that failure would surface in integration but not in this module's own tests.

15. **Bundle: Intent FIB-2 — "fibonacci(100) == 354224848179261915075"**  
    The intent states a specific large value as a test oracle but does not say whether the implementation must be verified against an external source or can self-verify. The module relies on correct arithmetic alone; there is no cross-check (e.g., against Binet's formula for small n). This is fine for correctness but means a bug in the iterative loop would only be caught by the test suite, not at definition time.
