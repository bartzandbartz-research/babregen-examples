# Ambiguities, silences, and contradictions in the bundle, with module choices

---

1. **Bundle section: Architecture — "open choice: the algorithm"**  
   **Problem:** The bundle explicitly marks iteration vs. fast doubling as an open choice but gives no guidance on which to pick or under what conditions (e'small n vs. very large n). A generator could reasonably choose either.  
   **Module's choice:** Simple iterative loop (`for _ in range(n): a, b = b, a + b`). This is O(n) time and O(1) space. The module does not use fast doubling (O(log n)), which would matter for very large `n` but was never required by any evaluation or intent item.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**  
   **Problem:** The bundle says there may be private helpers but does not specify whether they should exist, what they do, or how to name them.  
   **Module's choice:** No private helpers at all; the entire algorithm lives in `fibonacci` itself.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**  
   **Problem:** The bundle says the wording is open but gives no template, prefix, or style guide for exception messages.  
   **Module's choice:** `"n must be an int, got {type(n).__name__!r}"` for `TypeError` and `"n must be non-negative, got {n}"` for `ValueError`. These are descriptive and include the offending value but do not follow any particular project-wide convention (the bundle does not supply one).

4. **Bundle section: Architecture — "allowed" vs. "depends_on"**  
   **Problem:** The bundle lists both `allowed` ("what fibonacci may import") and `depends_on` ("what this unit may import"), both set to "nothing inside the package." These two categories are defined differently but given identical values, making it unclear whether they serve different purposes or whether one is redundant.  
   **Module's choice:** The module imports nothing at all — no stdlib, no package-internal modules — which satisfies both constraints simultaneously.

5. **Bundle section: Architecture — "convention: Python >= 3.13"**  
   **Problem:** The bundle pins a minimum Python version of 3.13 but the implementation uses only features available since Python 3.0 (basic `for` loop, tuple unpacking, f-strings). There is no indication that any 3.13-specific feature should be exercised. It is unclear whether this constraint exists to enable future features or merely as a project-wide floor.  
   **Module's choice:** No version-specific syntax or library features are used; the code would run on Python ≥ 3.6 unchanged.

6. **Bundle section: Architecture — "convention: one module per function"**  
   **Problem:** The convention says "one module per function" but `fibonacci.py` is described as a module that may contain private helpers (open choice). If helpers exist, are they in the same file or separate modules? The convention is ambiguous about whether "module" means "file" or "logical unit."  
   **Module's choice:** Everything lives in one file (`fibonacci.py`). No helper functions are extracted.

7. **Bundle section: Architecture — "convention: the package __init__ re-exports the public names"**  
   **Problem:** The bundle says `__init__.py` re-exports the public name but does not show or describe its content, nor whether it should use `from .fibonacci import fibonacci`, an `__all__` list, or some other mechanism.  
   **Module's choice:** This module file is silent on that concern; it simply defines and exposes `fibonacci` at module level so any re-export strategy works.

8. **Bundle section: Intent FIB-3 / Provenance "integers-only"**  
   **Problem:** The intent says to reject non-int types including `bool`, but does not specify whether the check should be strict identity (`type(n) is not int`) or allow subclasses of `int` (e.g., custom integer-like classes). Python's `isinstance` would accept subclasses; `type() is` would not.  
   **Module's choice:** Strict type identity via `type(n) is not int`. This rejects all non-exact-int types including any subclass, which is the most restrictive reading of "refuse everything else with TypeError."

9. **Bundle section: Intent FIB-3**  
   **Problem:** The intent mentions that a `float` with an integral value (e.g., `3.0`) should raise `TypeError`, but does not discuss whether very large integers beyond CPython's default integer precision limit, or other exotic numeric types (`decimal.Decimal`, `fractions.Fraction`, numpy scalars), should be handled differently.  
   **Module's choice:** Only exact `int` passes; every other type raises `TypeError`. No special handling for any alternative numeric representation.

10. **Bundle section: Intent FIB-3 / Durable evaluations**  
    **Problem:** The bundle never states whether the order of validation matters — i.e., should a negative non-int (impossible in Python, but hypothetically) raise `TypeError` first or `ValueError` first? More practically, it does not specify whether both checks are independent or whether one short-circuits the other.  
    **Module's choice:** `TypeError` is checked before `ValueError`. If the type check fails, the value check is never reached.

11. **Bundle section: Public contract — docstring Raises section**  
    **Problem:** The docstring says `TypeError` is raised "If `n` is not an ``int``, or is a ``bool``." This phrasing implies `bool` might be listed separately from the general non-int case, as if it were somehow special. It does not clarify whether other int-like types (e.g., numpy integers) would also raise `TypeError`.  
    **Module's choice:** The implementation treats `bool` identically to any other non-`int` type — a single `type(n) is not int` check catches both without distinguishing them.

12. **Bundle section: Durable evaluations**  
    **Problem:** The evaluation tests use `pytest.raises(TypeError)` and `pytest.raises(ValueError)` but do not assert anything about the exception message content. It is therefore ambiguous whether the error messages are part of the contract or purely informational.  
    **Module's choice:** Messages are provided (good practice) but their exact wording is not tested, so any reasonable wording would pass.

13. **Bundle section: Intent FIB-2**  
    **Problem:** The intent says "exact for every index, however large" but does not specify an upper bound on `n` or whether the function should guard against absurdly large indices that could cause unbounded computation time (e.g., `fibonacci(10**9)`). There is no timeout or resource-limit guidance.  
    **Module's choice:** No upper-bound check; the function will attempt to compute any non-negative integer index, accepting whatever computation time and memory are required.

14. **Bundle section: Consumers — README.md**  
    **Problem:** The bundle says `README.md` "states the index convention and shows fibonacci(10)" but does not provide its content or specify what format it should take. It is unclear whether this module's docstring must mirror the README exactly.  
    **Module's choice:** The docstring documents the convention independently; no cross-reference to a README file exists in the code.

15. **Bundle section: Purpose — "Pace: fast"**  
    **Problem:** "Fast" could mean (a) fast algorithm, (b) fast implementation (minimal overhead), or (c) fast development cycle (ship quickly without over-engineering). The bundle does not disambiguate.  
    **Module's choice:** Interpreted as a straightforward iterative solution with minimal code — neither optimised for asymptotic speed nor deliberately slow.
