# Ambiguities, silences, and contradictions in the bundle for `fibonacci.py`

---

1. **Architecture — "open choice: the algorithm"**
   The bundle explicitly leaves iteration vs. fast-doubling open but names no performance target (no maximum index, no time bound). The module chooses a simple O(n) iterative loop with two accumulators (`a, b = 0, 1`). This is the most straightforward reading of "open choice" and satisfies every test, though for very large indices (e.g. `fibonacci(1_000_000)`) fast doubling would be asymptotically faster.

2. **Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
   This convention says arguments *are* ints, but the bundle never spells out what happens when a non-int arrives at runtime. It could mean "the caller must supply an int" (i.e., undefined behaviour otherwise) or "the function enforces this." The module chooses to enforce it with explicit `TypeError` raises for every non-`int`, consistent with FIB-3 and the durable tests, but the convention sentence alone is silent on enforcement.

3. **FIB-3 — bool handling: redundant check in the module**
   Because `bool` is a subclass of `int` in Python, `isinstance(True, int)` returns `True`. The bundle (FIB-3 and the durable tests) requires that `bool` raises `TypeError`, but never explains *why* or *how* this differs from plain `int` rejection. The module adds a separate `isinstance(n, bool)` check before the general `isinstance(n, int)` check. This is correct, but a reader of only FIB-3 might wonder whether the two checks could be collapsed into one expression (e.g., `type(n) is not int`).

4. **Architecture — "convention: arguments and results are Python ints" vs. silent on subclasses**
   The convention says "Python ints." It never states whether `int` *subclasses* other than `bool` should be accepted or rejected (e.g., a hypothetical `class MyInt(int): ...`). The module uses `isinstance(n, int)`, which would accept such a subclass. Whether this is the intended behaviour or whether only the exact type `type(n) is int` was meant is left ambiguous by the bundle.

5. **Architecture — "open choice: the wording of error messages"**
   The bundle declares this open but provides no guidance on language, tone, or format. The module chooses f-strings with a human-readable message that includes both the expected type/constraint and the actual value (`f"n must be an int, got {type(n).__name__}"`, `f"n must be non-negative, got {n}"`). No test checks the message text, so any wording would pass.

6. **Purpose — "The module is one public function without state"**
   The phrase "without state" could mean (a) no mutable module-level variables or caches, or (b) the function itself carries no hidden state between calls. Both readings are satisfied by the current implementation, but the bundle never defines what "state" encompasses (e.g., would a `functools.lru_cache`-decorated version violate this?). The module chooses reading (a): no module-level mutable data.

7. **Architecture — "open choice: private helpers and their names"**
   Declared open, yet the bundle does not say whether having *no* private helpers is acceptable or whether at least one is expected for readability/testability. The module chooses to have none; the entire computation lives in `fibonacci`.

8. **Public contract — docstring is given verbatim but the bundle also calls it an "open choice"**
   The public-contract section provides a complete Google-style docstring (including `Raises`, `Args`, `Examples`). It is unclear whether this docstring must be reproduced character-for-character or may be reworded. The module reproduces it exactly, but had it diverged in wording the tests would still pass (no test checks docstring text).

9. **FIB-1 — "reason" paragraph mentions two conventions but never states what `fibonacci(0)` should return under the *other* convention**
   The reason says "the sequence 1, 1, 2, ... counted from index 1." If a reader wonders whether that convention also defines `fibonacci(0)`, the bundle is silent. Under the 1-indexed convention, index 0 might be undefined or might return something unexpected. The module simply follows FIB-1's invariant (`fibonacci(0) == 0`) and does not address the alternative convention at runtime.

10. **FIB-2 — "exact for every index" with no upper bound**
    The bundle says results are exact "however large" but never specifies a maximum supported index or a performance expectation. Python's arbitrary-precision integers handle this transparently, so the module imposes no limit and uses an O(n) loop that will eventually become slow (e.g., `fibonacci(10_000_000)`). The bundle is silent on whether any algorithmic optimisation or guard-rail is expected.

11. **Architecture — "import nothing outside depends_on" / "[project].dependencies stays empty"**
    The bundle says no external dependencies, but the module's own error messages and type-checking logic could arguably benefit from `typing` annotations beyond the signature (e.g., `from typing import NoReturn`). The module imports nothing at all, which is consistent with the constraint. This item is noted for completeness: the silence on whether *standard-library* imports (beyond builtins) are allowed creates a minor ambiguity, resolved by importing nothing.

12. **Consumers — "README.md states both conventions" and "shows fibonacci(10)"**
    The consumers section says the README shows `fibonacci(10)` but never states what value is expected there (it would be 55). This is not an ambiguity in the function itself, but it highlights that the bundle relies on external documentation to disambiguate the indexing convention for callers who do not read the docstring. The module's docstring is self-documenting; no issue arises at runtime.

13. **Architecture — "Pace: fast" and "convention: one module per function"**
    The bundle says "one module per function" but provides only `fibonacci.py`. It mentions `nth_prime` in the provenance section ("`nth_prime` counts from 1") but no specification for it is included. Whether this omission is intentional (the bundle covers only fibonacci) or an error cannot be determined from the bundle alone. The module simply implements what was specified: one function, `fibonacci`.
