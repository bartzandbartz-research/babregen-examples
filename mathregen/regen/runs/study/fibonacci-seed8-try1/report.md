# Ambiguity / silence / contradiction audit

1. **Bundle section: Architecture → "open choice: the algorithm"**  
   **Problem:** The bundle explicitly leaves the algorithm unspecified — iteration, fast doubling, or closed-form are all permitted. The module must pick one without guidance on which is preferred for correctness vs. performance trade-offs.  
   **Module's choice:** Simple iterative loop (`for _ in range(n): a, b = b, a + b`). This satisfies FIB-2 (exact integers at every index) and avoids the floating-point pitfall called out in the provenance record, but is O(n) rather than O(log n).

2. **Bundle section: Architecture → "open choice: private helpers and their names"**  
   **Problem:** The bundle says private helpers are an open choice but gives no indication of whether any should exist or what they might be called.  
   **Module's choice:** No private helpers; the entire algorithm lives in a single function body. This is consistent with "one module per function" and keeps the public surface minimal.

3. **Bundle section: Architecture → "open choice: the wording of error messages"**  
   **Problem:** The bundle does not specify what the `TypeError` or `ValueError` messages should say, only that those exception types must be raised (FIB-3).  
   **Module's choice:** Descriptive f-strings that name the expected type and include the offending value (`"n must be an int, got {type(n).__name__!s}"`, `"n must be non-negative, got {n}"`). No machine-readable error codes or custom exception subclasses.

4. **Bundle section: Architecture → "convention: one module per function; the package `__init__` re-exports the public names"**  
   **Problem:** The bundle says `__init__.py` re-exports, but does not show its contents. The regenerated file is only `fibonacci.py`, so it cannot verify or produce the `__init__.py`. There is also no indication of whether the module should define an `__all__` list to control what `from mathregen.fibonacci import *` exposes.  
   **Module's choice:** No `__all__` defined; relies on the package-level `__init__.py` (not regenerated here) to do the re-export. The single public name is obvious by convention.

5. **Bundle section: FIB-3 / Durable evaluations → bool rejection**  
   **Problem:** FIB-3 says a `bool` must raise `TypeError`. In Python, `isinstance(True, int)` is `True`, so the naive check `if not isinstance(n, int):` would accept booleans. The bundle does not prescribe *how* to reject them — the choice between `type(n) is not int`, `isinstance` + an explicit bool guard, or other mechanisms is left open.  
   **Module's choice:** Uses `type(n) is not int`. This rejects every non-exact-`int` type (including subclasses of `int`) in one check and implicitly excludes `bool` because `type(True)` is `bool`, not `int`.

6. **Bundle section: FIB-3 / Durable evaluations → strictness on `int` subclasses**  
   **Problem:** The bundle says "An index that is not an `int` raises `TypeError`" and lists examples (`float`, `str`, `None`, `list`). It does not address whether a subclass of `int` (e.g., a named-integer enum or `IntSubclass`) should be accepted or rejected. The durable tests never exercise this case, so the behaviour is unconstrained by evaluations.  
   **Module's choice:** Rejects all non-exact types via `type(n) is not int`. An `int` subclass would therefore raise `TypeError`, which is stricter than necessary but consistent with FIB-3's philosophy ("a silent result … hides a mistake of the caller").

7. **Bundle section: Public contract → docstring `Raises:` wording**  
   **Problem:** The contract says `TypeError` is raised "If `n` is not an ``int``, or is a ``bool``." This phrasing implies that `bool` is *not* an `int`, which contradicts Python's type hierarchy. A reader might wonder whether the implementation should use duck-typing, `isinstance`, or exact-type checks to honour this.  
   **Module's choice:** Copies the contract docstring verbatim and implements strict type checking (`type(n) is not int`) so that both the stated behaviour (bool raises) and the Python reality are reconciled without changing the public documentation.

8. **Bundle section: Architecture → "convention: arguments and results are Python ints; no floating-point arithmetic"**  
   **Problem:** The convention says "no floating-point arithmetic" but does not say whether intermediate computations may use any other numeric type (e.g., `fractions.Fraction`, `decimal.Decimal`). It is also silent on whether the function should accept an `int`-like object that passes `__index__` (such as a NumPy scalar or an enum) and convert it, or reject everything non-exact.  
   **Module's choice:** Accepts only exact built-in `int`; no coercion of any other type. No floating-point arithmetic anywhere in the function body.

9. **Bundle section: Architecture → "open choice" (implicit) — upper bound on `n`**  
   **Problem:** The bundle nowhere states whether there is an upper limit on `n`. FIB-2 says "exact for every index, however large," implying no cap, but the O(n) iterative algorithm would be impractical for astronomically large indices. No guidance is given on whether a guard or fast-doubling path should exist for very large inputs.  
   **Module's choice:** No upper bound check; accepts any non-negative `int`. The iterative approach means performance degrades linearly, which is correct but slow for huge indices — the module does not attempt to mitigate this because the bundle marks algorithm as an open choice and pace as "fast" (i.e., ship now).

10. **Bundle section: Consumers → `scripts/table.py`**  
    **Problem:** The bundle lists a consumer script that "prints the first values," but gives no information about how many values it prints, whether it calls `fibonacci` in a loop or via list comprehension, or what its output format is. This constrains nothing about `fibonacci.py` itself but creates ambiguity about whether the function must handle being called with very large indices in that script's context.  
    **Module's choice:** No action needed inside `fibonacci.py`; the function simply accepts any non-negative int and returns the result, leaving formatting to the consumer.
