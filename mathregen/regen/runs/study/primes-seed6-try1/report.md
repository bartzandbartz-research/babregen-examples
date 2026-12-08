# Ambiguities, silences, and contradictions in the bundle

1. **Bundle: Architecture — "open choice: private helpers and their names"**  
   **Problem:** The bundle explicitly leaves open whether to use private helper functions and what they should be named. The module introduces `_is_prime(n)` as a private helper. No specification dictates this; it is purely an implementation decision the generator made.  
   **Module's choice:** Extracts primality testing into a private function `_is_prime` with trial division up to √n, stepping by 2 after handling even numbers. This is efficient and clean but was not mandated.

2. **Bundle: Architecture — "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)"**  
   **Problem:** The bundle names four possible algorithm families without choosing one. A sieve, an incremental approach, or a memoised cache are all valid readings.  
   **Module's choice:** Trial division with odd-step increment (`k += 2`). No caching, no sieve buffer, no precomputation across calls to `nth_prime`. Each call restarts from 2.

3. **Bundle: Architecture — "open choice: the wording of error messages"**  
   **Problem:** The bundle says the wording is open but the module still has to produce *some* message strings. Different generators could write completely different text; downstream tests or callers that match on message content would break.  
   **Module's choice:** `"n must be an int, not {type(n).__name__}"` for TypeError and `"n must be at least 1"` for ValueError.

4. **Bundle: Intent PRI-3 — bool rejection vs. Python's `isinstance(True, int) == True`**  
   **Problem:** The bundle says a `bool` raises TypeError but does not specify the mechanism or whether the check should come before or after other type checks. If one wrote only `if not isinstance(n, int)` then `True` and `False` would silently pass because they *are* ints in Python.  
   **Module's choice:** Checks `isinstance(n, bool)` first (before the general `isinstance(n, int)` check), raising TypeError with a message that names the type. This ordering ensures bools are caught even though `isinstance(True, int)` is True.

5. **Bundle: Intent PRI-3 — "a float with an integral value such as 3.0" raises TypeError**  
   **Problem:** The bundle says floats raise TypeError but does not discuss whether a future type that subclasses `int` (e.g., a hypothetical integer-like wrapper) should also be rejected or accepted. The boundary of the type check is left implicit.  
   **Module's choice:** Uses a strict `isinstance(n, int)` after excluding bools; any subclass of `int` would be accepted silently.

6. **Bundle: Public contract — no upper bound on `n`**  
   **Problem:** The bundle never states whether there is an implementation-defined maximum for the index. An unbounded trial-division algorithm will eventually become impractically slow, but no guard or documented limit exists in the contract.  
   **Module's choice:** No upper-bound check; the function will attempt to compute any positive `n` given enough time and memory.

7. **Bundle: Public contract — Examples block**  
   **Problem:** The bundle shows an example that imports from `mathregen.primes`, but does not specify what output the example should produce or whether it must be executable/testable in isolation.  
   **Module's choice:** Reproduces the import path and list comprehension verbatim; the example is correct but untested in isolation by the module itself.

8. **Bundle: Architecture — "convention: one module per function"**  
   **Problem:** This convention says one module per *function*, yet the bundle also allows private helpers. If a helper grows complex enough to be tested independently, does it need its own module? The boundary is unclear.  
   **Module's choice:** Places `_is_prime` in the same file as `nth_prime`, treating it as an implementation detail rather than a separate public unit.

9. **Bundle: Purpose — "The module is one public function without state"**  
   **Problem:** "Without state" could mean no module-level mutable variables, or it could additionally forbid any memoisation strategy that caches results between calls. The module must decide whether caching across invocations of `nth_prime` is allowed.  
   **Module's choice:** No caching whatsoever; every call to `nth_prime` starts the search from 2 and recomputes all preceding primes via `_is_prime`.

10. **Bundle: Durable evaluations — `has_divisor` helper in test file**  
    **Problem:** The test suite defines its own primality check (`has_divisor`) that uses trial division up to k-1 (O(n) per number). This is a correctness oracle, but the bundle does not specify whether the module's algorithm must be asymptotically comparable or may be slower/faster.  
    **Module's choice:** The module's `_is_prime` runs in O(√n), which is faster than the test oracle's O(n) per number. No compatibility concern arises because tests only check correctness, not performance.

11. **Bundle: Provenance — "integers-only" provenance entry references `src/mathregen/fibonacci.py`**  
    **Problem:** The bundle mentions a sibling module (`fibonacci.py`) in the evidence trail but says nothing about whether shared utilities (e.g., an integer-validation decorator) should exist. The architecture section says "may import from: nothing inside the package," yet the provenance implies a parallel structure that might share code.  
    **Module's choice:** No imports from within the package; validation logic is inline in `nth_prime`.

12. **Bundle: Public contract — docstring says "Raises: TypeError … or is a bool"**  
    **Problem:** The Raises section lists TypeError for both non-int and bool, but does not distinguish whether they should produce different exception messages or subclasses (e.g., a custom exception). The module must choose one message format.  
    **Module's choice:** A single `TypeError` with an f-string that includes the type name; no distinction between "bool" and other wrong types in the exception class, only in the message text.

13. **Bundle: Architecture — Python >= 3.13**  
    **Problem:** The bundle targets Python 3.13 but does not state whether any newer language features (e.g., `type` statement, pattern matching enhancements) should be used. The generator must decide whether to use modern syntax or stay conservative.  
    **Module's choice:** Uses only basic type annotations and f-strings available since Python 3.6+; no 3.13-specific features are employed.
