# Ambiguities, silences, and contradictions in the bundle — and what the module chose

---

1. **Algorithm choice (Architecture → "open choice: the algorithm")**
   The bundle explicitly leaves the algorithm open but names two candidates: *iteration* and *fast doubling*. These have very different time complexities for large `n`. The module chooses a simple iterative loop (`for _ in range(n): a, b = b, a + b`), which is O(n) additions. Fast doubling would be O(log n).

2. **Private helpers (Architecture → "open choice: private helpers and their names")**
   The bundle leaves open whether the implementation uses private helper functions. The module chooses to have none — all logic lives in `fibonacci` itself.

3. **Error message wording (Architecture → "open choice: the wording of error messages")**
   The bundle specifies *which* exception type is raised but not what the message string should be. The module writes its own messages (`"n must be an int, not …"` and `"n must be non-negative, got …"`). Any other wording would also satisfy the contract.

4. **Negative Fibonacci indices (FIB-3 / Provenance `integers-only`)**
   FIB-3 says "A negative index raises `ValueError`." It is silent on whether a *negative* index could be given a meaningful value via the identity `F(−n) = (−1)^(n+1)·F(n)` (negafibonacci). The tests only check that `fibonacci(-1)`, `fibonacci(-2)`, `fibonacci(-100)` raise `ValueError`. The module treats every negative index as an error and never computes a negafibonacci value.

5. **`bool` subclass rejection (FIB-3 / Provenance `integers-only`)**
   FIB-3 says the function must reject `bool`, which is a subclass of `int`. The bundle does not say whether this should be enforced by an explicit `isinstance(n, bool)` check *before* the general `isinstance(n, int)` guard, or by some other mechanism. The module checks `isinstance(n, bool)` first and raises `TypeError` with the same message as for any non-int type, making the two error paths indistinguishable to the caller.

6. **`__all__` (Architecture convention / Public contract)**
   The bundle says "the package `__init__` re-exports the public names" but never states whether the module itself should declare an `__all__`. The module does not define one; it relies entirely on whatever the package `__init__.py` chooses to import.

7. **Ordering of validation checks**
   FIB-3 lists negative-index (`ValueError`) and non-int-type (`TypeError`) as separate invariants but never specifies which check runs first when both conditions could theoretically apply (they cannot for well-typed input, since `n < 0` requires `isinstance(n, int)` to already hold). The module checks type first (bool guard, then int guard), then value (`n < 0`). This ordering is invisible to callers but affects which exception fires if a caller passes an object whose `__lt__` has side effects.

8. **The docstring example import path**
   The bundle's Public contract shows `from mathregen.fibonacci import fibonacci`. The module reproduces this verbatim, but the bundle never states whether the package is installed under its canonical name (`mathregen`) or lives only as a source tree that must be on `sys.path`. The module assumes the former.

9. **Type-annotation fidelity vs. runtime behaviour**
   The signature is `def fibonacci(n: int) -> int`, which tells type checkers that `n` *is* an `int`. At runtime, however, the function rejects `bool` (a subclass of `int`) and every other non-int type with `TypeError`. The bundle does not discuss this tension between static annotations and runtime enforcement. The module keeps the annotation as given and enforces types at runtime.

10. **Upper bound on `n`**
    Neither FIB-2 nor any other section states a maximum index. FIB-2 says "exact for every index, however large," implying no upper bound, but does not discuss memory or performance limits for very large `n`. The module imposes no upper-bound check; it will attempt to compute any non-negative `int` the caller provides.

11. **Thread safety / re-entrancy (Purpose)**
    The Purpose section says "The module is one public function without state." This implies thread safety but never states it explicitly or discusses it. The module's implementation uses only local variables, so it is inherently safe, but this property is accidental rather than documented.

12. **`bool` error message indistinguishability**
    FIB-3 says `TypeError` must be raised for `bool`, but the bundle never specifies whether the error *message* should differ from that of other non-int types (e.g., `"n must not be a bool"` vs. `"n must be an int, not 'bool'"`). The module uses the same message template for both cases; only the embedded type name differs (`'bool'` vs. `'float'`, etc.).
