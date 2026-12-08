# Ambiguities, silences, and contradictions in the bundle — resolved by `fibonacci.py`

---

1. **Bundle section: Architecture → "open choice: the algorithm"**
   The bundle explicitly marks the algorithm as an open choice (iteration vs. fast doubling). The module chooses a simple iterative loop (`for _ in range(n)`), which is O(n) additions but uses no recursion and no auxiliary data structures.

2. **Bundle section: Architecture → "open choice: private helpers and their names"**
   The bundle leaves it open whether any private helpers exist. The module defines none; the entire computation lives inside `fibonacci` itself, using two local variables (`a`, `b`).

3. **Bundle section: Architecture → "open choice: the wording of error messages"**
   Error message strings are unspecified. The module chooses f-strings that name both the expected type/constraint and the offending value or type (e.g., `"n must be an int, got {type(n).__name__}"` for `TypeError`, `"n must not be negative, got {n}"` for `ValueError`).

4. **Bundle section: Intent FIB-3 vs. Architecture convention ("arguments and results are Python ints")**
   The bundle states that arguments "are Python ints" without explicitly saying whether the function should *enforce* that constraint at runtime or merely document it as a contract expectation. FIB-3 clearly requires enforcement, but the architecture convention could be read as a caller's responsibility. The module enforces both `isinstance` checks (for non-int and for bool) at runtime.

5. **Bundle section: Intent FIB-3 — ordering of validation checks**
   FIB-3 lists negative-index (`ValueError`) before wrong-type (`TypeError`) in its prose, but the durable evaluations test them independently so no order is mandated. The module checks type first (bool → non-int), then value (negative). This means `fibonacci(-1)` raises `ValueError` and `fibonacci(3.0)` raises `TypeError`, which matches all tests regardless of internal ordering; however, a hypothetical input that is *both* wrong-typed and negative cannot occur because type checks fire first.

6. **Bundle section: Intent FIB-3 — bool handling implementation**
   The bundle requires that `bool` raises `TypeError` but does not prescribe how. Since `isinstance(True, int)` is `True` in Python, a naive single `isinstance(n, int)` check would accept booleans. The module adds an explicit `isinstance(n, bool)` guard *before* the general `isinstance(n, int)` guard to reject booleans early with a dedicated error message (though the message text is identical).

7. **Bundle section: Intent FIB-3 — subclasses of `int`**
   The bundle does not address whether `IntEnum`, `IntSubclass`, or other `int` subclasses should be accepted or rejected. The module uses plain `isinstance(n, int)` for the non-bool check, so any `int` subclass that is not a `bool` would be silently accepted.

8. **Bundle section: Intent FIB-3 — negative index exception type**
   FIB-3 says "a negative index raises `ValueError`." The bundle does not specify whether this should be a bare `ValueError`, a subclass (e.g., `ArithmeticError`), or carry a specific message. The module raises the built-in `ValueError` directly with no custom exception class.

9. **Bundle section: Public contract — upper bound on `n`**
   Neither the bundle nor the tests impose any maximum for `n`. The module imposes none; it relies on Python's arbitrary-precision integers to handle arbitrarily large indices, at O(n) time cost.

10. **Bundle section: Architecture convention ("Python >= 3.13") vs. public contract signature**
    The bundle states a convention of "Python >= 3.13" but the public-contract signature uses no version-specific syntax (no `type` statement, no PEP 695 generics). The module reproduces the signature verbatim from the contract without adding any 3.13-only features.

11. **Bundle section: Architecture convention ("the package `__init__` re-exports the public names")**
    The bundle mandates that `__init__.py` re-exports the function, but provides no details about whether `fibonacci.py` itself should control its own `__all__`. The module defines no `__all__`; it relies entirely on the package's `__init__.py` to manage public surface.

12. **Bundle section: Intent FIB-1 — "counted from 0" vs. "counted from index 1"**
    The bundle acknowledges two conventions exist but does not explicitly state which one *the docstring* should adopt beyond the contract text and provenance entry. The module's docstring follows the contract verbatim, stating `fibonacci(0) == 0`.

13. **Bundle section: Durable evaluations — test coverage gaps**
    The tests exercise `fibonacci` for indices 0–200 but never test boundary behavior around very large indices (e.g., whether performance degrades or memory is exhausted). The module makes no attempt to guard against absurdly large inputs; the iterative loop would simply run a long time.

14. **Bundle section: Intent FIB-3 — `float` with integral value**
    The bundle explicitly mentions that `3.0` should raise `TypeError`, but does not address other numeric types (e.g., `decimal.Decimal(3)`, `fractions.Fraction(3, 1)`, or a custom `__index__`-bearing object). The module uses only `isinstance(n, int)` and therefore rejects all of these with `TypeError`, which is consistent but not explicitly mandated for each type.

15. **Bundle section: Public contract — docstring examples block**
    The contract shows an example that prints `[fibonacci(n) for n in range(10)]` but does not specify the expected output in a doctest-style assertion. The module reproduces the example as-is; it is illustrative rather than tested by doctests.
