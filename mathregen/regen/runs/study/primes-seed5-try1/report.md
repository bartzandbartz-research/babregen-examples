# Ambiguity, silence, and contradiction audit for `primes.py`

Below is every place where the bundle left a decision to the implementer, contradicted itself, or was simply silent. Each item names the relevant bundle section, states the problem, and records what the module actually does.

---

1. **Architecture — "no floating-point arithmetic" vs. the upper-bound algorithm**

   The architecture convention says *"arguments and results are Python ints; no floating-point arithmetic."* Yet a standard upper bound for the n-th prime involves `ln(n)` and `ln(ln(n))`, which are inherently real-valued. The bundle does not say whether intermediate computation must also be integer-only or only the public interface is constrained. **Module's choice:** the module imports `math.log` inside the private helper `_ln` to obtain a float for the upper-bound calculation, then truncates with `int()`. The public signature and return type remain `int`, but floating-point arithmetic does occur internally. This contradicts the spirit of the convention (and arguably its letter), though not the observable interface.

2. **Architecture — "open choice: the algorithm" vs. performance expectations**

   The bundle declares the algorithm as an open choice (iteration, trial division, sieve) but simultaneously states a pace target of *"fast"* and tests `nth_prime(1000) == 7919`. No upper bound on the largest index that must be supported in reasonable time is given. **Module's choice:** uses naive trial division for every candidate with no sieve or segmented-sieve optimization. This works for the tested range (up to at least 1000) but would degrade badly for very large indices.

3. **Architecture — "convention: one module per function"**

   The bundle states a convention of *"one module per function"* yet the public contract shows only `nth_prime`. The module nevertheless contains three private helpers (`_is_prime`, `_upper_bound_for_nth_prime`, `_ln`). It is unclear whether the convention applies to private helpers or only to public API surface. **Module's choice:** places all three private helpers in the same file as the single public function, treating the convention as applying only at the package level (one module per *public* name).

4. **PRI-3 / Architecture — upper bound on `n`**

   No intent item or provenance entry states a maximum value of `n`. The bundle does not say whether `nth_prime(10**6)` must succeed, nor whether memory/time limits apply. **Module's choice:** accepts any positive `int` with no guard; the algorithm will eventually produce a result but has no explicit ceiling and may become impractically slow for very large indices.

5. **Architecture — "open choice: private helpers and their names"**

   The bundle explicitly leaves helper names open, so there is no ambiguity per se—but it also does not say whether helpers are part of the module's testable surface or must remain underscore-prefixed. **Module's choice:** all helpers are prefixed with `_`, signalling they are private by convention but still importable.

6. **Architecture — "open choice: the wording of error messages"**

   The bundle says error message wording is an open choice. **Module's choice:** uses specific strings (`"n must be an int, not a bool"`, `"n must be an int, got {type}"`, `"n must be at least 1, got {n}"`). No tests check the messages, so any wording would pass.

7. **PRI-2 — "no prime lies between `nth_prime(n)` and `nth_prime(n + 1)`" vs. algorithm correctness**

   The invariant is stated but the bundle does not prescribe how to guarantee it (e.g., whether a sieve or incremental search is required). An implementation that uses trial division up to a bound must ensure the bound is large enough; if it is not, primes could be missed. **Module's choice:** uses `_upper_bound_for_nth_prime` with a fallback unbounded loop. The fallback ensures correctness even if the formula underestimates, at the cost of potential inefficiency.

8. **Architecture — "standard library only" vs. `import math` inside a function body**

   The bundle says *"standard library only"* and *"[project].dependencies stays empty."* It does not clarify whether imports must be at module level or may appear inside functions. **Module's choice:** `math.log` is imported lazily inside `_ln`. This is technically standard-library-only, but the deferred import is unusual and could surprise a reviewer expecting all imports at the top of the file.

9. **Provenance — "integers-only" provenance entry vs. internal use of float**

   The provenance entry states: *"They compute with integers only and return an int, so every result is exact and no result depends on the floating-point format."* This directly contradicts the module's need for `math.log` to compute the upper bound. **Module's choice:** uses float internally for the upper-bound heuristic but argues (in a code comment) that it does not affect correctness because the fallback loop guarantees finding enough primes regardless of whether the bound is slightly off. The provenance entry's claim about no floating-point dependence is therefore only true at the interface level, not in the implementation.

10. **Public contract — `Raises` section says "If `n` is not an `int`, or is a `bool`"**

    The phrasing groups `bool` with non-int types, but does not specify whether other integer-like types (e.g., `numpy.int64`) should also be rejected. **Module's choice:** uses strict `isinstance(n, int)` after checking for `bool`, which would accept any subclass of `int` (including numpy integers on some platforms) and reject everything else including floats.

11. **Architecture — Examples block in docstring**

    The convention says *"Google-style docstring with a live ```{python} Examples block for every public function."* The bundle provides an example that imports from `mathregen.primes`. It is unclear whether the module should also handle being imported as a standalone script or whether it must assume the package structure exists. **Module's choice:** follows the contract verbatim; no special handling for standalone execution.

12. **Silence — thread safety / statelessness**

    The Purpose section says *"The module is one public function without state."* This could be read as a guarantee that the function is safe to call concurrently, or merely as an observation about side effects. **Module's choice:** no locks, no caching, no global mutable state—the function is trivially thread-safe due to local variables only.

13. **Silence — `_is_prime` for `n = 0`, `n = 1`, negative values**

    The bundle never specifies what `_is_prime` should do with inputs below 2 or negative, since the public API validates `n >= 1`. A private helper could receive such values indirectly if the search starts at a wrong candidate. **Module's choice:** `_is_prime` returns `False` for any value `< 2`, which is mathematically correct and defensive.

14. **Silence — maximum memory usage**

    The bundle does not state whether the module should avoid storing all primes found so far in a list (which grows linearly with `n`). For very large indices this could be problematic. **Module's choice:** maintains a full `list[int]` of every prime up to and including the n-th, using O(n log log n) memory for storage alone. No optimization is attempted.

15. **Contradiction — "convention: arguments and results are Python ints; no floating-point arithmetic" vs. `_upper_bound_for_nth_prime` returning `int(n * (ln_n + ln_ln_n)) + 2`**

    The expression `n * (ln_n + ln_ln_n)` involves float multiplication. Even though the result is cast to `int`, the intermediate computation uses floats. This directly contradicts the stated convention if read literally as "no floating-point arithmetic anywhere." **Module's choice:** accepts the contradiction, justifying it by noting the float is used only for a heuristic bound that does not affect correctness (the fallback loop guarantees finding enough primes).
