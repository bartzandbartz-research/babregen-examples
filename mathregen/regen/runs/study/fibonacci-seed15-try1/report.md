# Ambiguities, silences, and contradictions in the bundle, and what the module chose

1. **Architecture — "open choice: the algorithm"**
   The bundle lists iteration vs. fast doubling as an open choice without any performance requirement beyond "Pace: fast" for regeneration (not runtime). The module chooses a simple iterative loop (`for _ in range(n): a, b = b, a + b`).

2. **Architecture — "open choice: private helpers and their names"**
   No private helpers are required or forbidden. The module defines none; the single public function contains all logic inline.

3. **Architecture — "open choice: the wording of error messages"**
   The bundle never specifies what `TypeError` / `ValueError` messages should say. The module chooses its own f-strings that include the offending type name and value (e.g. `"n must be an int, got {type(n).__name__}"`, `"n must be non-negative, got {n}"`).

4. **FIB-3 vs. Architecture — bool handling**
   The bundle says `bool` is not accepted ("this includes `bool`") but Python's `isinstance(True, int)` returns `True`. The module adds an explicit `if isinstance(n, bool): raise TypeError(...)` guard *before* the general `isinstance(n, int)` check to reject booleans.

5. **Silence — no upper bound on `n`**
   Neither FIB-2 nor any other intent item states a maximum index. The module imposes none; arbitrarily large indices are accepted as long as Python's arbitrary-precision integers can represent the result (they always can, modulo memory/time).

6. **Silence — return value for `n = 0`**
   FIB-1 states `fibonacci(0) == 0`. The module returns `a`, which is initialised to `0` and returned unchanged when `n == 0` (the loop body never executes). Consistent, but the bundle does not discuss whether a separate base-case check is warranted for clarity.

7. **Silence — negative index: `ValueError` vs. extended Fibonacci**
   The bundle mandates `ValueError` for negative indices. It does not consider whether negative indices should map to signed/extended Fibonacci numbers (e.g. F(−1) = 1). The module raises `ValueError`, following the bundle literally, but the choice is noted because mathematically the extension exists.

8. **Silence — subclass of `int`**
   The bundle says "an index that is not an `int` raises `TypeError`". It does not clarify whether a user-defined subclass of `int` should be accepted or rejected. The module uses `isinstance(n, int)`, which *accepts* any subclass (including `enum.IntEnum`).

9. **Silence — thread safety / mutability**
   The bundle says "one public function without state." It does not discuss whether the function must be safe under concurrent calls or whether caching/memoisation is permitted. The module holds no mutable state and uses only local variables, so it is inherently thread-safe; but this was an implicit rather than stated requirement.

10. **Silence — `__init__.py` re-export mechanism**
    The bundle says "the package `__init__` re-exports the public names" but does not specify whether that means a star-import, an explicit import, or something else. This is outside the module's scope, but the module makes no attempt to control it; it simply exports one name (`fibonacci`) for whatever mechanism the package uses.

11. **Silence — docstring examples as executable tests**
    The bundle mandates a live `{python}` example block in the docstring (presumably executed by a documentation tool such as Sphinx/Quarto). It does not state whether the example must cover error cases or only the happy path. The module includes only the happy-path example (`range(10)`), matching the public contract's skeleton exactly.

12. **Contradiction risk — FIB-3 mentions `float` with integral value, but Architecture convention says "arguments and results are Python ints"**
    The convention already implies floats should be rejected; FIB-3 makes it explicit. No contradiction in behaviour, but the bundle states the same rule twice at different levels of abstraction (convention vs. intent), which could lead to confusion about whether one overrides the other. The module rejects all non-int types uniformly via `isinstance`.

13. **Silence — performance for very large `n`**
    FIB-2 requires exactness "however large," and the test checks up to index 200. The bundle lists fast doubling as an open algorithmic choice but never states a time-complexity requirement or benchmark threshold. The module chooses O(n) iteration, which is correct for any `n` that fits in memory but may be slow for very large indices (e.g. n = 10⁷). A fast-doubling implementation would be O(log n) multiplications instead of O(n) additions.

14. **Silence — the module docstring**
    The bundle's public contract shows `"""Fibonacci numbers."""` as the module-level docstring. The module reproduces it verbatim, but the bundle never states whether this is normative or merely illustrative.
