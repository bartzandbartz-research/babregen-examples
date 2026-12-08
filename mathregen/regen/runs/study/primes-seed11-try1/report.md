# Ambiguity / silence report for `primes.py`

Below is every point where the bundle was ambiguous, silent, or contradictory. Each item names the relevant bundle section, describes the gap, and states what the module chose.

---

1. **Bundle: Architecture – "convention: one module per function"**
   The convention says *one module per function*, yet the public contract shows only `nth_prime`. The private helper `_is_prime` lives in the same file. Strictly read, a primality test is itself a function that deserves its own module.
   **Choice:** The module defines `_is_prime` as a private helper inside `primes.py`, treating it as an implementation detail rather than a public function requiring its own module.

2. **Bundle: Architecture – "open choice: the algorithm"**
   The bundle explicitly leaves the algorithm open (trial division, sieve, fast doubling). No performance requirement beyond "fast" pace is stated for the evaluation tests.
   **Choice:** Simple trial division with a `k*k <= n` bound and even-number short-circuit (`_is_prime`). This is adequate for the test indices but would be impractical for very large primes.

3. **Bundle: Architecture – "open choice: private helpers and their names"**
   The bundle does not specify which private helpers may exist or what they are called.
   **Choice:** One private helper `_is_prime(n) -> bool` is defined at module level. Its name follows the leading-underscore convention for private names.

4. **Bundle: Architecture – "open choice: the wording of error messages"**
   No canonical wording is given for `TypeError` or `ValueError` messages. The tests do not assert on message text, but a consumer or downstream tool might.
   **Choice:** Messages are f-strings that name the argument and its actual type/value (e.g., `"n must be an int, not {type(n).__name__}"`, `"n must be at least 1, got {n}"`).

5. **Bundle: Intent PRI-3 / Architecture – "convention: arguments and results are Python ints; no floating-point arithmetic"**
   The convention says arguments *are* Python `int`s, which reads as a precondition rather than something to enforce at runtime. Yet PRI-3 requires the function to raise `TypeError` for non-int inputs (including `bool`). These two statements sit in tension: if callers always supply ints, no guard is needed; if guards are required, the convention overstates what can be assumed.
   **Choice:** The module enforces types at runtime as PRI-3 demands, checking `isinstance(n, bool)` first and then `not isinstance(n, int)`.

6. **Bundle: Intent PRI-3 – "a float with an integral value such as 3.0"**
   PRI-3 says a `float` with an integral value raises `TypeError`, but the durable test `test_an_index_that_is_not_an_int_raises_type_error` parametrizes only over `[1.0, 2.5, "3", None, [1]]`. It does not distinguish between floats that are integral and those that are not; both must raise `TypeError`. The bundle could be read as suggesting a special check for integral-valued floats (e.g., using `n.is_integer()`), but no such logic is actually needed.
   **Choice:** A single blanket `isinstance(n, int)` check rejects *all* non-int types uniformly—no separate handling for integral vs. non-integral floats.

7. **Bundle: Architecture – "convention: Python >= 3.13"**
   The bundle pins the target to Python ≥ 3.13 but does not exploit any version-specific features (e.g., `itertools.pairwise`, new syntax, or improved error messages). It is unclear whether newer idioms are expected.
   **Choice:** Only basic language constructs available since well before 3.13 are used (`isinstance`, integer arithmetic, a `while` loop). No version-specific feature is leveraged.

8. **Bundle: Public contract – Examples block**
   The example prints the first ten primes via a list comprehension over `range(1, 11)`. It does not show error handling, boundary indices (e.g., `nth_prime(0)`), or large values like `nth_prime(1000)`.
   **Choice:** The module reproduces the example block verbatim from the contract. No additional examples are added.

9. **Bundle: Intent PRI-2 – "no prime lies between nth_prime(n) and nth_prime(n + 1)"**
   This invariant is stated as a property of the function, but it is not enforced by any internal mechanism—it falls out naturally from correct trial division. The bundle does not specify whether an explicit check or assertion should exist in the implementation.
   **Choice:** No runtime enforcement beyond what falls out of the algorithm; correctness depends entirely on `_is_prime`.

10. **Bundle: Consumers – "scripts/table.py (code): prints the first values"**
    This consumer is listed but its interface expectations are not described (how many primes? one per line? a table?). The module provides no CLI or `__main__` guard.
    **Choice:** The module exports only the function; it assumes `table.py` imports and calls `nth_prime` directly.

11. **Bundle: Consumers – "README.md (doc): states the index convention and shows nth_prime(10)"**
    No specific value of `nth_prime(10)` is stated in the bundle. From OEIS A000040, it is 29. The module does not verify this value internally.
    **Choice:** The function simply computes correctly; no hardcoded table or assertion validates consumer-facing documentation.

12. **Bundle: Architecture – "this unit may import: nothing inside the package"**
    This line and the preceding bullet ("`primes` may import from: nothing inside the package") are redundant. It is unclear whether they refer to different things (e.g., intra-package vs. inter-package imports) or simply repeat the same constraint.
    **Choice:** Both are treated as saying the same thing: no imports at all beyond builtins, which the module honours by importing nothing.

13. **Bundle: Intent PRI-3 – bool check ordering**
    The bundle says `bool` raises `TypeError` but does not prescribe whether the `isinstance(n, bool)` guard must come before or after the general `isinstance(n, int)` guard. Since `bool` is a subclass of `int`, if the order were reversed, `True`/`False` would pass the first check and be silently accepted.
    **Choice:** The module checks `isinstance(n, bool)` *first*, raising immediately, before falling through to the general `not isinstance(n, int)` check.

14. **Bundle: Architecture – "convention: Google-style docstring with a live ```{python} Examples block for every public function"**
    The convention says *every* public function needs an example, but it is unclear whether private helpers (like `_is_prime`) also need one. The module adds a short docstring to `_is_prime` without an `Examples:` block.
    **Choice:** Only the public function `nth_prime` receives the full Google-style docstring with an examples block; `_is_prime` gets a brief Args/Returns docstring without examples.

15. **Bundle: Durable evaluations – performance ceiling**
    The tests call `nth_prime(1000)` (result 7919). The bundle gives no complexity requirement or time budget. It is unclear whether the algorithm must handle indices far beyond what the tests exercise, and if so how large.
    **Choice:** No special optimisation is applied; trial division in `_is_prime` means `nth_prime(n)` runs in roughly O(n · √(p_n)) time, which is fine for the test values but would be very slow for large indices (e.g., n > 10⁵).
