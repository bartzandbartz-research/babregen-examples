# Ambiguities, silences, and contradictions in the bundle — and what the module chose

---

1. **Bundle: Architecture → "open choice: the algorithm"**  
   **Problem:** The bundle lists iteration vs. fast doubling as an open choice but gives no guidance on which to prefer or any performance threshold that would force one over the other. For very large `n` (millions), the two algorithms differ asymptotically.  
   **Module's choice:** Simple iterative loop (`for _ in range(n): a, b = b, a + b`). O(n) additions. The module does not consider or implement fast doubling, which would be O(log n).

2. **Bundle: Architecture → "open choice: the wording of error messages"**  
   **Problem:** The bundle explicitly leaves error message text open but provides no template, prefix convention, or style guide (e.g., should messages start with a capital letter? end with a period?).  
   **Module's choice:** Messages are sentence-style with no trailing period (`"n must be an int, not 'bool'"`, `"n must be non-negative, got -1"`). The `TypeError` message includes the actual type name; the `ValueError` message includes the offending value.

3. **Bundle: Architecture → "open choice: private helpers and their names"**  
   **Problem:** The bundle says private helpers are an open choice but does not say whether any should exist, what they might compute, or how they would be named.  
   **Module's choice:** No private helpers at all — the entire computation lives in `fibonacci`.

4. **Bundle: FIB-3 vs. Architecture convention ("arguments and results are Python ints")**  
   **Problem:** The architecture convention says "arguments and results are Python ints," which could be read as a blanket statement that the function *accepts* any argument that is or can be treated as an int (including `bool` and integral `float`). FIB-3 contradicts this by requiring rejection of `bool` and `float`. The bundle never reconciles the two statements.  
   **Module's choice:** Follows FIB-3: rejects both `bool` and non-`int` types with `TypeError`, treating the convention as a loose description rather than an acceptance policy.

5. **Bundle: silent on subclasses of `int`**  
   **Problem:** The bundle never addresses whether instances of `int` subclasses (e.g., `enum.IntEnum`) should be accepted or rejected. Python's `isinstance` returns `True` for such objects, but a caller might consider them "not an int."  
   **Module's choice:** Accepts any `int` subclass silently via the `not isinstance(n, int)` guard — no special handling.

6. **Bundle: silent on whether `bool` should raise a distinct error**  
   **Problem:** FIB-3 says `bool` raises `TypeError`, grouping it with other non-int types, but does not specify whether the message or exception type should differ from that for e.g. a `float`. The bundle's rationale ("Python accepts both wherever an int is expected unless the function refuses them") treats all rejections uniformly.  
   **Module's choice:** Raises `TypeError` for `bool` with the same message template as for other non-int types (`"n must be an int, not 'bool'"`). The check order (bool first, then general isinstance) makes no observable difference to the caller.

7. **Bundle: silent on negative-index semantics beyond "raises ValueError"**  
   **Problem:** Some mathematical definitions extend Fibonacci to negative indices via `F(-1) = 1`, `F(-2) = -1`, etc. The bundle says only that a negative index raises `ValueError` but never discusses whether the domain could be extended or whether the error is a design choice rather than a necessity.  
   **Module's choice:** Raises `ValueError` for every negative value, with no extension to negative indices.

8. **Bundle: silent on upper bound / overflow**  
   **Problem:** The bundle says results are exact "for every index" but never states whether there is an upper limit (e.g., memory constraints for astronomically large indices). Python's arbitrary-precision integers impose no hard cap, so the only limit is available memory.  
   **Module's choice:** No upper bound check; relies on Python's unbounded `int` arithmetic.

9. **Bundle: Architecture → "convention: Google-style docstring"**  
   **Problem:** The bundle mandates Google-style docstrings but does not specify whether to include an `Examples:` section header, a `Raises:` section, or both. The public contract template includes them, but the convention statement is vague about which sections are required vs. optional for different functions.  
   **Module's choice:** Includes `Args`, `Returns`, `Raises`, and `Examples` sections, matching the public-contract template exactly (which in this case *is* the module's docstring).

10. **Bundle: Architecture → "convention: one module per function"**  
    **Problem:** The bundle states this convention but does not say whether the module should also define `__all__` to make re-exports explicit, or rely solely on the package `__init__.py`.  
    **Module's choice:** No `__all__` is defined in the module; the single public name `fibonacci` is implicitly exported.

11. **Bundle: Architecture → "Pace: fast"**  
    **Problem:** The bundle uses the word "fast" without defining whether this refers to development speed, runtime performance, or import time. It could influence algorithm choice (item 1) but never states a threshold.  
    **Module's choice:** Optimises for simplicity and correctness; no special effort is made toward asymptotic performance.

12. **Bundle: silent on thread safety / reentrancy**  
    **Problem:** The bundle says "without state" but does not explicitly guarantee that the function is safe to call from multiple threads or whether it may cache intermediate results across calls.  
    **Module's choice:** Stateless by construction (pure computation with local variables only); no caching, no module-level mutable data.

13. **Bundle: silent on `__init__.py` re-export mechanism**  
    **Problem:** The convention says "the package `__init__` re-exports the public names" but does not specify whether to use `from .fibonacci import fibonacci`, `import *`, or some other pattern. This affects what the module itself must provide (e.g., `__all__`).  
    **Module's choice:** The module exposes a single top-level name `fibonacci` with no `__all__`, making any re-export style work; the bundle does not constrain this further.

14. **Bundle: FIB-3 → "a float with an integral value such as 3.0"**  
    **Problem:** The rationale mentions that Python silently converts between int and float, but the bundle never discusses whether `Decimal`, `Fraction`, or other numeric types should be accepted or rejected. It is unclear whether the intent is "reject everything that is not exactly `int`" or "reject only the types explicitly listed."  
    **Module's choice:** Rejects everything for which `isinstance(n, int)` is `False`, which covers all non-`int` types uniformly (float, Decimal, Fraction, str, etc.).

15. **Bundle: silent on whether the function should accept keyword arguments**  
    **Problem:** The signature is `fibonacci(n: int) -> int`, but the bundle never states whether `n` is positional-only (`/`) or can also be passed by keyword. Python allows both unless `/` is used.  
    **Module's choice:** No positional-only marker; `n` can be passed as either a positional or keyword argument (`fibonacci(n=5)`).

16. **Bundle: FIB-3 → error message for `bool` vs. other non-int types**  
    **Problem:** The bundle treats bool rejection as part of the same invariant (FIB-3) but does not say whether a different exception type or message is warranted (e.g., since `bool` *is* an `int` subclass, rejecting it requires an explicit check that could confuse users who expect `True` to behave like `1`).  
    **Module's choice:** Uses the same `TypeError` and the same message template for both bool and other non-int types; no distinction is made in the error output.
