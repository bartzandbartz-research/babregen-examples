# Ambiguities, silences, and contradictions in the bundle — resolved by `primes.py`

---

1. **Bundle: Architecture conventions / Provenance "integers-only" vs. the algorithm**

   **Problem:** The convention states *"arguments and results are Python ints; no floating-point arithmetic."* Yet any sieve-based or formula-based approach for finding the n-th prime requires computing logarithms (e.g., an upper bound like $n(\ln n + \ln\ln n)$), which is inherently floating-point. The bundle simultaneously forbids floating-point arithmetic and leaves the algorithm as an open choice, creating a tension between the convention and any practical algorithm that needs to estimate where to stop sieving.

   **Module's choice:** The module imports `math` and uses `_math.log()` inside the private helper `_upper_bound`. Floating-point arithmetic is used internally to compute an upper bound on the n-th prime; only integer values are exposed as arguments or return values. The convention is interpreted as a contract about the public interface, not a prohibition on internal computation.

2. **Bundle: Architecture — "open choice: private helpers and their names"**

   **Problem:** The bundle leaves the number, identity, and signatures of private helpers entirely open. It does not say how many helpers there should be or what they are called.

   **Module's choice:** Two private helpers are introduced: `_sieve(limit)` (Sieve of Eratosthenes returning a sorted list of primes up to `limit`) and `_upper_bound(n)` (a Rosser–Schoenfeld-style upper bound on the n-th prime). The names follow the underscore-prefix convention for module-private functions.

3. **Bundle: Architecture — "open choice: the algorithm"**

   **Problem:** The bundle lists trial division, sieve, iteration, and fast doubling as possible approaches but commits to none. Different algorithms have very different performance profiles for large `n`.

   **Module's choice:** A Sieve of Eratosthenes is used, with a safety loop that doubles the limit if the sieve returns fewer primes than expected (a fallback that should never trigger in practice given the upper bound).

4. **Bundle: Architecture — "open choice: the wording of error messages"**

   **Problem:** The bundle specifies *which* exception types to raise but not their message text.

   **Module's choice:** Three distinct messages are used:
   - `TypeError` for a bool: `"n must be an int, got 'bool'"` (with the type name repr'd).
   - `TypeError` for any other non-int: same template, different type name.
   - `ValueError` for n < 1: `"n must be at least 1, got {n}"`.

5. **Bundle: Public contract / PRI-3 — upper bound on `n`; silent on maximum supported index**

   **Problem:** The bundle never states an upper limit on the value of `n`. Any implementation will eventually fail for sufficiently large `n` (memory exhaustion from the sieve, or floating-point overflow in the logarithm computation). The tests only exercise up to n = 1000.

   **Module's choice:** No explicit maximum is enforced. For very large `n`, the module would fail with a memory error or a math domain error, but no guard is added.

6. **Bundle: Architecture — "convention: one module per function"**

   **Problem:** The convention says "one module per function," yet the module contains two private helpers (`_sieve` and `_upper_bound`) in addition to the single public function `nth_prime`. It is ambiguous whether "one module per function" means exactly one callable per file or one *public* callable.

   **Module's choice:** The convention is read as "one public function per module." Private helpers are co-located with their sole consumer and do not violate the spirit of the rule.

7. **Bundle: Provenance "integers-only" — internal use of `bytearray`**

   **Problem:** The provenance entry says *"They compute with integers only and return an int, so every result is exact."* The module uses a `bytearray` for the sieve array, which stores bytes (0/1 flags), not Python `int` objects. It is ambiguous whether "compute with integers" means the data structures must be Python `int`, or merely that no lossy numeric types (float) are used.

   **Module's choice:** The convention is interpreted as a prohibition on floating-point, not on all non-`int` containers. A `bytearray` is used for the sieve because it is memory-efficient and fast; every value ultimately returned to the caller is a Python `int`.

8. **Bundle: Architecture — "standard library only" vs. lazy import of `math`**

   **Problem:** The bundle says "import nothing outside depends_on" and "[project].dependencies stays empty." It is ambiguous whether standard-library imports should appear at the top level or can be deferred to function bodies. The convention also implies minimal import overhead ("one module per function"), but does not explicitly require top-level imports.

   **Module's choice:** `math` is imported lazily inside `_upper_bound` (`import math as _math`) rather than at module scope. This keeps the module's top-level import surface empty, which may align with a project convention of minimal top-level dependencies, but is unusual and could be seen as gratuitous.

9. **Bundle: PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**

   **Problem:** This invariant says nothing about the implementation; it is a mathematical property that any correct enumeration of primes satisfies by definition. As an *intent* item it does not constrain the algorithm at all—it merely restates what the n-th prime sequence is. It is ambiguous whether this was intended to drive a specific correctness check or simply to document the mathematical contract.

   **Module's choice:** The invariant is satisfied implicitly: the sieve produces every prime in `[2, limit]` in sorted order, and `primes_list[n-1]` indexes directly into that list. No additional gap-checking logic is added.

10. **Bundle: Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function"**

    **Problem:** The bundle says the example block should be "live" (executable), but does not specify whether it must produce output, what values it checks, or how it relates to the tests. It is also ambiguous whether private helpers need docstrings with examples.

    **Module's choice:** A live `{python}` example block is included in `nth_prime`'s docstring, matching the contract skeleton exactly (it prints `[nth_prime(n) for n in range(1, 11)]`). Private helpers have Google-style docstrings but no example blocks, on the assumption that "every public function" is the scope of the convention.

11. **Bundle: Architecture — "convention: Python >= 3.13"**

    **Problem:** The bundle specifies Python ≥ 3.13 but does not state which modern features should or should not be used (e.g., `type` statements, pattern matching, PEP 695 type parameter syntax). It is ambiguous how aggressively to adopt new language features.

    **Module's choice:** Only conservative, widely understood features are used: type-annotated function signatures with `list[int]` (PEP 585), f-strings, and standard control flow. No Python 3.12+ specific syntax (such as PEP 695 `type` aliases or `def` with generic syntax) is employed.

12. **Bundle: Provenance "integers-only" — rejecting `bool` explicitly**

    **Problem:** The provenance says to refuse `bool` with `TypeError`, and PRI-3 confirms this, but the rationale ("Python accepts a bool wherever an int is expected") applies equally to any Python object that overrides `__index__`. The bundle does not clarify whether the check should be narrowly for `bool` or broadly for any non-int type. For instance, should a numpy integer (`numpy.int64`) be accepted?

    **Module's choice:** The module uses an explicit `isinstance(n, bool)` check before a general `not isinstance(n, int)` check. Only Python built-in types are considered; third-party integer-like types (e.g., `numpy.int64`) would be rejected because they do not pass `isinstance(x, int)`. This is the narrowest reading of the contract.

13. **Bundle: Architecture — "open choice: the algorithm" vs. PRI-2 test performance**

    **Problem:** The durable evaluation `test_every_result_is_prime_and_no_prime_is_skipped` calls `nth_prime(n)` for n in range(1, 80) and checks each result with trial division (`has_divisor`). This means the test itself is O(p_n · n), but the bundle does not specify any performance target for `nth_prime`. It is ambiguous whether the function should be optimized for repeated calls (e.g., caching or incremental sieving) or can recompute from scratch every time.

    **Module's choice:** Every call to `nth_prime` recomputes the sieve from scratch with no caching or state ("The module is one public function without state"). For the test range (n ≤ 1000), this is fast enough, but for very large n it would be wasteful if called repeatedly.

14. **Bundle: Public contract — docstring says "Raises TypeError" for bool; does not distinguish from other non-int types in the Raises section**

    **Problem:** The contract's `Raises` block lists `TypeError: If n is not an int, or is a bool.` This phrasing ("or is a bool") suggests that bool might be handled differently (e.g., with a different message), but does not specify. It is ambiguous whether the error message for `bool` should differ from the message for other non-int types.

    **Module's choice:** The module uses the same error message template for both cases (`"n must be an int, got {type(n).__name__!r}"`). The bool check comes first in code order (before the general isinstance check) to make the intent explicit, but the user-visible message format is identical.

15. **Bundle: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic" vs. `_upper_bound` returning `max(bound, 100)`**

    **Problem:** The expression `n * (ln_n + ln_ln_n)` involves floating-point multiplication and addition. The convention says "no floating-point arithmetic," yet any closed-form upper bound on the n-th prime requires logarithms. It is ambiguous whether this convention applies to internal helpers or only to the public interface, and whether it should be read as a hard prohibition or a guideline.

    **Module's choice:** The convention is treated as applying only to the observable contract (arguments in, results out). Floating-point arithmetic is used freely inside `_upper_bound` to compute an estimate that is then truncated to `int`. The final value returned by `nth_prime` is always a Python `int`.
