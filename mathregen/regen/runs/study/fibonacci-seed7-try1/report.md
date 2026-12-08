# Ambiguities, silences, and contradictions in the bundle

1. **Architecture — algorithm choice left open.**
   *Bundle section:* Architecture ("open choice: the algorithm").
   *Problem:* The bundle explicitly lists "iteration or fast doubling" as an open choice but gives no guidance on which to prefer (e.g., asymptotic performance expectations, memory constraints).
   *Module's choice:* Simple iterative O(n) approach with two accumulator variables.

2. **Architecture — private helpers left open.**
   *Bundle section:* Architecture ("open choice: private helpers and their names").
   *Problem:* The bundle says there may or may not be private helpers, but gives no constraint on whether a helper is needed or what it would do.
   *Module's choice:* No private helpers; all logic lives in the single public function.

3. **Architecture — error message wording left open.**
   *Bundle section:* Architecture ("open choice: the wording of error messages").
   *Problem:* The bundle does not prescribe any particular error-message format or content beyond the exception types themselves (FIB-3).
   *Module's choice:* Uses f-strings that name the parameter and show the offending type or value, e.g. `"n must be an int, got {type(n).__name__}"`.

4. **FIB-1 — sequence convention stated but not exhaustively.**
   *Bundle section:* Intent FIB-1.
   *Problem:* The intent item acknowledges two competing conventions (0-indexed vs 1-indexed) and says "an implementation that picks the other one is off by one." It resolves this in Provenance, but the Intent itself only gives the invariant without explicitly stating which convention to use — a reader of only FIB-1 could not determine whether `fibonacci(0)` should be 0 or 1.
   *Module's choice:* Follows the provenance decision: counts from 0 with `fibonacci(0) == 0`.

5. **FIB-3 / Provenance — `bool` rejection relies on subclass semantics.**
   *Bundle section:* Intent FIB-3 and Provenance "integers-only."
   *Problem:* The bundle says a `bool` must raise `TypeError`, but does not explain that this requires an explicit guard because `isinstance(True, int)` is `True` in Python. A reader might assume the type check handles it naturally.
   *Module's choice:* Checks for `bool` before checking for `int`, so that `True`/`False` are rejected even though they pass a bare `isinstance(n, int)` test.

6. **FIB-3 / Provenance — rejection of integral floats is silent about mechanism.**
   *Bundle section:* Intent FIB-3 and Provenance "integers-only."
   *Problem:* The bundle requires that `3.0` raise `TypeError`, but does not discuss whether the check should use `type(n) is int` (rejecting all subclasses) versus `isinstance(n, int)` with an explicit bool guard. The two approaches differ for other hypothetical `int` subclasses.
   *Module's choice:* Uses `isinstance(n, int)` combined with a separate `bool` guard, which rejects `bool` and non-int types but would accept any future `int` subclass that is not a `bool`.

7. **Public contract — import path in the Examples block.**
   *Bundle section:* Public contract docstring example.
   *Problem:* The example imports from `mathregen.fibonacci`, implying the package name is `mathregen`. This is consistent with the Architecture section but was never stated as a hard requirement that could change; if the package were renamed, every docstring would break silently at documentation-build time rather than at import time.
   *Module's choice:* Uses exactly the import path given in the contract: `from mathregen.fibonacci import fibonacci`.

8. **Purpose — "one public function without state" vs. potential for caching.**
   *Bundle section:* Purpose ("The module is one public function without state").
   *Problem:* The bundle says "without state," which could be read as "no mutable module-level cache/memoisation." It does not discuss whether a `@lru_cache` or similar would violate the spirit of this statement. A caller might expect memoised O(1)-amortised repeated calls, but the bundle's wording forbids it without saying so explicitly.
   *Module's choice:* No caching; each call recomputes from scratch in O(n) time with no stored state between invocations.

9. **Consumers — `__init__.py` re-export mechanism unspecified.**
   *Bundle section:* Consumers ("`src/mathregen/__init__.py` (code): re-exports fibonacci").
   *Problem:* The bundle says the init "re-exports" but does not specify whether it uses `from .fibonacci import fibonacci`, an explicit `__all__`, or a dynamic mechanism. This is arguably outside the module's scope, yet the module must be importable as `mathregen.fibonacci` for that re-export to work, which constrains the file path and name in ways the bundle only implies through conventions.
   *Module's choice:* The module lives at `fibonacci.py` (or would be placed under a `mathregen/` package directory) so that standard relative imports from `__init__.py` succeed.

10. **Architecture — "convention: one module per function" is ambiguous for future growth.**
    *Bundle section:* Architecture ("convention: one module per function").
    *Problem:* The convention says one module per function, but the bundle does not clarify whether this means one module per *unit* (the fibonacci unit) or literally one module per *function* (so a future `lucas` function would need its own file). This affects how private helpers are organised.
    *Module's choice:* Follows the literal reading — all code for `fibonacci` lives in `fibonacci.py`, and any additional public function would get its own module.

11. **FIB-2 — exactness claim has no upper bound or performance expectation.**
    *Bundle section:* Intent FIB-2 ("exact for every index, however large").
    *Problem:* The bundle asserts correctness for arbitrarily large indices but sets no performance envelope. An O(n) iterative approach is correct but becomes slow for very large `n` (e.g., `fibonacci(1_000_000)`). The bundle does not say whether a fast-doubling algorithm is *preferred* or merely *allowed*.
    *Module's choice:* Iterative O(n) — correct and exact, but linear in the index value.

12. **Durable evaluations — `type(fibonacci(200)) is int` vs. subclass tolerance.**
    *Bundle section:* Durable evaluations (`test_a_large_value_is_an_exact_int`).
    *Problem:* The test uses `type(...) is int`, which would fail if the function ever returned a subclass of `int`. The bundle's Intent FIB-2 says "the result is an `int`" but does not specify whether a strict type identity check or an `isinstance` check is intended.
    *Module's choice:* Returns a plain `int` (Python integer arithmetic always produces `int`, never a subclass), satisfying the strict `type(...) is int` test.

13. **Provenance — "assumes: no caller needs an approximate value for a very large index."**
    *Bundle section:* Provenance "integers-only" assumes clause.
    *Problem:* This assumption could be read as a licence to use floating-point for indices beyond the exact range, or as a blanket statement that callers will never want an approximation. The bundle does not discuss what should happen if someone calls `fibonacci(10**9)` — the function would take a very long time but is correct. There is no timeout, overflow guard, or early bail-out specified.
    *Module's choice:* Computes the exact value for any non-negative index without limitation; no early termination or approximate fallback is provided.

14. **Architecture — Python version floor (>= 3.13) not leveraged.**
    *Bundle section:* Architecture ("convention: Python >= 3.13").
    *Problem:* The bundle states a minimum of Python 3.13 but does not indicate whether any 3.12/3.13 features (e.g., `type` statement, improved error messages via PEP 657 fine-grained locations) should or should not be used. The module could use newer syntax without violating the contract, but also without being required to.
    *Module's choice:* Uses no version-specific syntax beyond what has been available since Python 3.x; type annotations are the standard `int` form.

15. **FIB-3 — error for `bool` vs. error message differentiation.**
    *Bundle section:* Intent FIB-3 and Architecture ("open choice: the wording of error messages").
    *Problem:* The bundle requires that a `bool` raise `TypeError`, but does not say whether the error message should differ from the generic "not an int" message (since technically `True` *is* an instance of `int`). A caller catching `TypeError` and inspecting the message might expect different wording.
    *Module's choice:* The same message format is used for both the bool check and the general type check (`"n must be an int, got {type(n).__name__}"`), so a `bool` produces `"n must be an int, got bool"` — slightly misleading since `bool` *is* an `int`, but consistent in structure.
