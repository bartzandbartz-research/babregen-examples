# Ambiguity / silence / contradiction report for `fibonacci.py`

1. **Bundle: Architecture – "open choice: the algorithm"**
   *Problem:* The bundle explicitly leaves the algorithm unspecified (iteration vs. fast doubling). No guidance on which is preferred or whether asymptotic complexity matters.
   *Module's choice:* Simple iterative loop (`for _ in range(n)`). O(n) time, no recursion depth risk for large `n`, and trivially correct with arbitrary-precision Python ints.

2. **Bundle: Architecture – "open choice: private helpers and their names"**
   *Problem:* The bundle allows private helpers but does not say whether any are needed or what they should be called.
   *Module's choice:* No private helper functions; the entire computation lives in the body of `fibonacci` itself, which is short enough to not warrant extraction.

3. **Bundle: Architecture – "open choice: the wording of error messages"**
   *Problem:* The bundle does not prescribe any specific error-message text, yet tests and callers may depend on it indirectly.
   *Module's choice:* `TypeError` messages follow the pattern `"n must be an int, not {type(n).__name__}"`; the `ValueError` message is `"n must be non-negative, got {n}"`. These are descriptive but arbitrary.

4. **Bundle: FIB-3 – "An index that is not an `int` raises `TypeError`"**
   *Problem:* The bundle does not address whether subclasses of `int` (e.g., a custom class inheriting from `int`, or `enum.IntEnum`) should be accepted or rejected. Python's `isinstance(n, int)` returns `True` for such objects.
   *Module's choice:* Accepts any object for which `isinstance(n, int)` is `True`, including subclasses of `int`. Only `bool` (which is a subclass) is explicitly excluded before the general check.

5. **Bundle: FIB-3 – "a `float` with an integral value such as `3.0`"**
   *Problem:* The bundle says floats must raise `TypeError`, but does not clarify whether this is enforced by checking `isinstance(n, int)` (which naturally rejects all floats) or by a separate float-specific check that might also need to handle other numeric types (`decimal.Decimal`, `fractions.Fraction`, etc.).
   *Module's choice:* Uses a single `not isinstance(n, int)` guard. This implicitly rejects every non-`int` type without distinguishing among them, which is the simplest approach and satisfies all test cases.

6. **Bundle: FIB-3 – "this includes `bool`"**
   *Problem:* The bundle requires rejecting `bool`, but Python's `isinstance(True, int)` returns `True`. The bundle does not specify whether the bool check must precede or follow the general type check; nor does it say what error message to use.
   *Module's choice:* Checks `isinstance(n, bool)` **before** `not isinstance(n, int)`, raising a separate `TypeError` with the same message format. This ensures the bool is caught even though it passes the general `int` check.

7. **Bundle: Architecture – "convention: arguments and results are Python ints; no floating-point arithmetic"**
   *Problem:* The convention says no floating-point arithmetic but does not explicitly address whether negative-index Fibonacci numbers (defined for the full sequence extending to negative indices as F(−1)=1, F(−2)=−1, …) should be supported or rejected.
   *Module's choice:* Rejects any negative index with `ValueError`, consistent with FIB-3 which says "A negative index raises `ValueError`." The bundle is unambiguous here but does not discuss whether a mathematically valid extension exists.

8. **Bundle: Architecture – "convention: one module per function; the package `__init__` re-exports the public names"**
   *Problem:* The convention says `__init__.py` re-exports, but the bundle does not specify what `__all__` should contain or whether additional public names (besides `fibonacci`) are expected. It also doesn't say whether the module itself should define `__all__`.
   *Module's choice:* The module defines no `__all__`; it exposes exactly one public name (`fibonacci`). The re-export responsibility is left entirely to `__init__.py`, which is outside this file.

9. **Bundle: Public contract – Examples block**
   *Problem:* The examples block imports from `mathregen.fibonacci` and prints a list comprehension, but does not show expected output or assert correctness. It's unclear whether the example is meant to be doctested, visually inspected in documentation, or run by a test harness.
   *Module's choice:* Reproduced verbatim as given in the contract. No assertions are added; the example relies on external tooling (e.g., `pytest-examples` or Sphinx) to execute it.

10. **Bundle: Architecture – "Pace: fast"**
    *Problem:* The bundle says the pace is "fast" but does not define what that means in terms of development time, code complexity, or whether performance optimizations (e.g., matrix exponentiation for very large `n`) are expected.
    *Module's choice:* Implements the simplest correct O(n) algorithm without premature optimization. No memoization, no fast doubling, no caching across calls.

11. **Bundle: FIB-2 – "exact for every index, however large"**
    *Problem:* The bundle says results are exact for every index but does not specify an upper bound on `n` or whether the function should guard against resource exhaustion (e.g., computing fibonacci(10**9) would take a very long time and enormous memory).
    *Module's choice:* No upper-bound check is imposed. The function will attempt to compute any non-negative integer index, relying on Python's arbitrary-precision integers and the caller's patience.

12. **Bundle: Architecture – "convention: Google-style docstring"**
    *Problem:* The bundle specifies Google-style but does not clarify whether sections like `Raises:` must list every exception type or may use prose. It also doesn't say whether the `Examples:` section should be in a specific reST/Sphinx format vs. plain fenced code.
    *Module's choice:* Uses Google-style headings (`Args`, `Returns`, `Raises`) as shown in the contract. The example uses a fenced `{python}` code block, matching the contract verbatim.
