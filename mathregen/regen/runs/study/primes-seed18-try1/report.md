# Ambiguity / silence / contradiction audit of `primes.py` against the bundle

Below, "module" refers to `primes.py` as shown. Each item identifies a place where the regeneration bundle is ambiguous, silent, or contradictory, and states what choice the module made there.

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**
   **Problem:** The bundle explicitly marks the existence, name, and number of private helpers as an open choice. It does not specify whether a helper should exist at all, nor what it should be called.
   **Module's choice:** A single private function `_is_prime(n: int) -> bool` is introduced with a leading-underscore naming convention (PEP 8 for module-private). The bundle gives no guidance on whether the name must follow any particular pattern; the module chose freely.

2. **Bundle section: Architecture — "open choice: the algorithm"**
   **Problem:** The bundle lists trial division vs. sieve, iteration vs. fast doubling as open choices but provides no criterion for selecting among them (e.g., performance target, code clarity).
   **Module's choice:** Trial division by 2 and odd numbers up to √n is used in `_is_prime`. For `nth_prime`, a simple linear scan over candidates starting from 1 is used. No sieve or wheel factorization beyond the trivial 6k±1 step is employed.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   **Problem:** The bundle leaves error message text unspecified. The `Raises` section in the public contract says only that a `TypeError` and a `ValueError` are raised, not what their `.args[0]` strings should be.
   **Module's choice:** Two distinct TypeError messages are used: one for `bool` (`"n must be an int, got bool"`) and one for other non-int types (`"n must be an int, got <type>"`). The ValueError message is `"n must be at least 1, got {n}"`. These strings are not tested by the durable evaluations (which use `pytest.raises(TypeError)` / `pytest.raises(ValueError)` without matching messages), so any wording would pass.

4. **Bundle section: Architecture — "convention: one module per function"**
   **Problem:** The convention says "one module per function," yet the module contains two functions (`_is_prime` and `nth_prime`). It is ambiguous whether private helpers are exempt from this rule or should live in a separate private module.
   **Module's choice:** `_is_prime` lives in the same file as `nth_prime`, treating it as an implementation detail rather than a "public function." The convention is interpreted as applying only to public API surface.

5. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
   **Problem:** The trial-division algorithm conceptually requires computing √n. The module avoids `math.sqrt` (which returns a float) by using the integer comparison `f * f <= n`. However, the bundle does not specify whether intermediate computations inside private helpers are also subject to this constraint or only the public interface.
   **Module's choice:** All arithmetic is kept in `int` space throughout both functions. The √n bound is enforced via `f * f <= n`, which is purely integer. This satisfies the strictest reading of the convention.

6. **Bundle section: Public contract — Examples block**
   **Problem:** The bundle's public contract shows an example that calls `nth_prime(n) for n in range(1, 11)` but does not show the expected output (the code block is left open with just `...` as the body). The module must decide what comment/output to place.
   **Module's choice:** The module adds a comment line `# [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]` after the print statement, making the expected output explicit in the docstring.

7. **Bundle section: Public contract — Examples block import path**
   **Problem:** The bundle's example imports from `mathregen.primes`, but the module's example also uses this path. It is ambiguous whether the example should use a relative or absolute import, and whether the module file itself will be at `src/mathregen/primes.py` (implying the package must already be installed for the doctest to work).
   **Module's choice:** The absolute import `from mathregen.primes import nth_prime` is used, matching the bundle exactly.

8. **Bundle section: Intent PRI-3 — "this includes bool, and a float with an integral value such as 3.0"**
   **Problem:** The intent says that a `float` raises `TypeError`, but does not specify whether this should be enforced by an explicit type check or falls out naturally from `isinstance(n, int)`. In Python, `isinstance(3.0, int)` is already `False`, so the float case is handled automatically without special-casing.
   **Module's choice:** The module checks `isinstance(n, bool)` first (raising TypeError), then `not isinstance(n, int)` (also raising TypeError). Floats are caught by the second check implicitly; no explicit float guard is written. This is correct but relies on the reader understanding that `bool` must be checked before `int` because `isinstance(True, int)` is `True`.

9. **Bundle section: Intent PRI-3 — "An index below 1 raises ValueError"**
   **Problem:** The intent says "below 1," which could mean `< 1` or `<= 0`. These are equivalent for integers, but the bundle does not clarify whether `n = 0` should raise `ValueError` (the test confirms it should). There is no ambiguity in practice, but the wording "below 1" vs. "smaller than 1" could be read differently if someone thought about edge cases with negative numbers or zero.
   **Module's choice:** The check is `if n < 1`, which catches 0 and all negatives. This matches the durable evaluation test that passes `(0, -1, -100)`.

10. **Bundle section: Architecture — "allowed, what primes may import: nothing inside the package" vs. "depends_on, what this unit may import: nothing inside the package"**
    **Problem:** These two lines appear to say different things ("nothing inside the package" is listed under both), which could be read as contradictory or redundant. The bundle does not clarify whether `allowed` and `depends_on` have distinct semantics for a leaf module, or whether one is a superset of the other in general.
    **Module's choice:** The module imports nothing from outside the standard library (in fact it imports nothing at all), satisfying both constraints trivially.

11. **Bundle section: Architecture — "Pace: fast"**
    **Problem:** "Fast" is not quantified. It could mean fast execution time, fast development iteration, or a specific asymptotic complexity target. The bundle gives no performance budget (e.g., `nth_prime(1000)` must complete in X ms).
    **Module's choice:** A straightforward trial-division approach is used with no optimization beyond the 6k±1 wheel. For `nth_prime(1000) == 7919`, this is adequate but not optimal (a segmented sieve would be faster for large indices). The module prioritizes correctness and simplicity over speed, consistent with "Pace: fast" being about development pace rather than runtime performance.

12. **Bundle section: Architecture — convention "Google-style docstring"**
    **Problem:** The bundle says Google-style docstrings are the convention but does not specify whether a private helper must also have one, nor how detailed it should be.
    **Module's choice:** `_is_prime` receives a full Google-style docstring with Args and Returns sections, even though it is private. This exceeds what is strictly required but follows the spirit of the convention uniformly.

13. **Bundle section: Durable evaluations — `test_every_result_is_prime_and_no_prime_is_skipped`**
    **Problem:** The test calls `has_divisor(k)` for all `k` in `range(last + 1, prime)`, which is O(prime²) overall. For the range up to `nth_prime(79)` = 401, this is fine, but the bundle does not specify whether the implementation itself must be efficient enough to handle large indices efficiently (the test only goes to index 79).
    **Module's choice:** The module does not optimize for very large indices. No caching, memoization, or sieve-based approach is used. The linear scan in `nth_prime` calls `_is_prime` on every candidate integer, which is O(n log n) roughly but with a large constant.

14. **Bundle section: Provenance — "integers-only" decision**
    **Problem:** The provenance entry says the functions should "refuse everything else with TypeError," listing bool and float-with-integral-value as examples. It is silent on whether `numpy.int64`, other numeric types, or subclassed ints (e.g., from a custom class inheriting `int`) should be accepted or rejected.
    **Module's choice:** The module uses strict `isinstance(n, int)` checks. This would accept subclasses of `int` (since `isinstance` returns True for subclasses) but reject everything else, including numpy integers on some platforms. No explicit exclusion of subclasses is performed.

15. **Bundle section: Public contract — function signature**
    **Problem:** The public contract shows the type annotation as `n: int`, but does not specify whether runtime enforcement should use annotations (e.g., via `__annotations__` or a decorator) or explicit isinstance checks. It also doesn't say whether a default value for `n` is expected.
    **Module's choice:** No default value is given; the annotation is present for documentation/tooling purposes but not enforced at runtime by any mechanism other than the manual isinstance checks in the function body.
