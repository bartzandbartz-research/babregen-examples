# Ambiguity, silence, and contradiction audit for `primes.py`

---

1. **Bundle § Architecture — "convention: one module per function"**
   The bundle says *"one module per function"*, which taken literally means a single public function should live in its own module with no private helpers. Yet the architecture section also lists *"open choice: private helpers and their names"*, implying multiple private functions are acceptable inside the same file. These two statements pull in opposite directions.
   **Module's choice:** The module contains one public function (`nth_prime`) and four private helpers (`_is_prime`, `_trial_division_nth_prime`, `_sieve_upper_bound`, `_ln_int`, `_sieve_nth_prime`), all in a single `primes.py`. This honours the "open choice" for private helpers while keeping the module self-contained.

2. **Bundle § Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
   The bundle forbids floating-point arithmetic, but computing an upper bound on the n-th prime requires a logarithm. The bundle never says how to approximate `ln(n)` without floats.
   **Module's choice:** Introduces `_ln_int`, which approximates `⌊log₂(n)⌋` via `int.bit_length()` and scales it with integer arithmetic (`(bits * 7 + 9) // 10 + 1`) to produce an over-estimate of `ln(n)` using only integers.

3. **Bundle § Architecture — "open choice: the algorithm"**
   The bundle lists trial division, sieve, iteration, and fast doubling as open choices but gives no guidance on which algorithms to use for which index ranges, or whether a single algorithm should serve all indices.
   **Module's choice:** Uses trial division (`_trial_division_nth_prime`) for `n ≤ 50 000` and the Sieve of Eratosthenes (`_sieve_nth_prime`) for larger `n`, with the threshold chosen as a hard-coded constant. The bundle is silent on where to draw this line.

4. **Bundle § Architecture — "open choice: private helpers and their names"**
   No guidance whatsoever on what helpers are needed or how many.
   **Module's choice:** Five private helpers were created (see item 2 above for the full list). Their decomposition reflects two distinct primality-testing strategies and a log-approximation utility.

5. **Bundle § Architecture — "open choice: the wording of error messages"**
   The bundle specifies *that* `TypeError` and `ValueError` must be raised but not what their message strings should say.
   **Module's choice:** Error messages are `"Index must be an int, not {type(n).__name__}"` for `TypeError` and `"Index must be at least 1, got {n}"` for `ValueError`.

6. **Bundle § Intent PRI-3 — bool rejection ordering**
   The bundle says `bool` is a subclass of `int` in Python, so `isinstance(True, int)` returns `True`. It requires rejecting `bool` with `TypeError`, but the natural check (`if not isinstance(n, int)`) would accept `True` and `False`. The bundle does not specify whether the bool check must come before or after the general type check.
   **Module's choice:** Checks `isinstance(n, bool)` first (raising `TypeError`), then checks `not isinstance(n, int)`. This ordering is correct but could have been written as a single combined condition; the module chose two separate guards for clarity.

7. **Bundle § Intent PRI-3 — float rejection mechanism**
   The bundle says a `float` with an integral value such as `3.0` must raise `TypeError`, but does not say whether this should be caught by a general `isinstance(n, int)` check (which already rejects all floats) or by a special-case guard.
   **Module's choice:** Floats are rejected implicitly by the `not isinstance(n, int)` guard; no float-specific code exists. This is correct but relies on the reader knowing that Python floats are not instances of `int`.

8. **Bundle § Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
   The invariant says results increase strictly and no prime is skipped, but does not say what should happen if the sieve's upper bound is too low (i.e., fewer than `n` primes are found in `[0, limit]`). The bundle is silent on whether this is a bug to prevent or an error to raise.
   **Module's choice:** `_sieve_nth_prime` falls back to `_trial_division_nth_prime(n)` if the sieve exhausts without finding the n-th prime (the comment says *"Should never reach here"*). This is a defensive fallback, not specified by the bundle.

9. **Bundle § Intent PRI-2 — "every result is prime"**
   The invariant requires that every returned value is itself prime, but does not specify whether `nth_prime` should independently verify primality of its answer or trust its algorithm.
   **Module's choice:** No independent verification; the function trusts `_is_prime` (for trial division) and the sieve to produce correct results.

10. **Bundle § Architecture — "Pace: fast"**
    The word "fast" is ambiguous: it could mean the algorithm should be asymptotically fast, or that development pace is fast, or both. It does not specify a performance target (e.g., time limit for large indices).
    **Module's choice:** Interpreted as "the implementation should be reasonably efficient." Trial division with 6k±1 wheeling is used for small `n`; a sieve for large `n`. No benchmarking or profiling was done.

11. **Bundle § Public contract — type annotation of `n`**
    The public signature annotates `n: int`, but PRI-3 says the function must also reject `bool` and `float`. Python's type system does not distinguish `bool` from `int` at runtime via annotations alone, so the module must do explicit checks. The bundle does not say whether a `@typechecked` decorator or manual guards should be used.
    **Module's choice:** Manual `isinstance` guards in the function body; no decorator or external type-checking library is used (consistent with "no imports outside `depends_on`").

12. **Bundle § Architecture — "allowed, what primes may import: nothing inside the package" / "depends_on … nothing inside the package"**
    Both sections redundantly say no in-package imports are allowed. The bundle does not explicitly say whether *standard library* imports are permitted (the convention line says "Python >= 3.13, standard library only"), but the `allowed` and `depends_on` lines could be read as forbidding all imports including stdlib.
    **Module's choice:** No imports at all were used—not even from the standard library. The module is entirely self-contained with no `import` statements.

13. **Bundle § Durable evaluations — test coverage gap for large indices**
    The tests only check up to `nth_prime(1000)`. They do not exercise the sieve path (threshold at 50 000). The bundle does not say whether the threshold should be lower, or whether a single algorithm should serve all sizes.
    **Module's choice:** The 50 000 threshold was chosen arbitrarily; no test exercises the sieve code path.

14. **Bundle § Intent PRI-1 — "nth_prime(1000) == 7919"**
    This is a specific known value used as a correctness check, but the bundle does not say whether other large-index values should also be tested or documented.
    **Module's choice:** Only the values explicitly listed in PRI-1 and the durable evaluations are guaranteed correct; no additional lookup tables or assertions were added.

15. **Bundle § Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function"**
    The bundle says *every public function* must have an examples block, but `nth_prime` is the only public function. It does not say whether private helpers should also have docstrings or example blocks.
    **Module's choice:** All five private helpers have Google-style docstrings with Args/Returns sections but no Examples blocks. Only the public `nth_prime` has an Examples block, matching the contract.

16. **Bundle § Provenance — "integers-only" decision**
    The provenance section says *"They compute with integers only and return an int"*, but the sieve upper-bound computation involves logarithms, which are inherently real-valued. The bundle does not address how to reconcile this constraint with algorithms that need log estimates.
    **Module's choice:** `_ln_int` approximates `ln(n)` using integer arithmetic (bit-length scaling), keeping all intermediate values as Python `int`.

17. **Bundle § Public contract — module docstring**
    The bundle shows the module docstring as `"""Prime numbers."""` but does not say whether additional documentation (e.g., complexity notes, references) should appear at the module level.
    **Module's choice:** The module docstring is exactly `"""Prime numbers."""`, matching the contract verbatim with no additions.

18. **Bundle § Consumers — "scripts/table.py prints the first values"**
    The bundle lists this as a consumer but does not specify what "first values" means or how many to print. This could affect whether the module needs to expose an iterator or just the scalar function.
    **Module's choice:** Only `nth_prime(n) -> int` is exposed; no iterator, generator, or batch API was added.

19. **Bundle § Intent PRI-3 — "a float with an integral value such as 3.0"**
    The bundle gives `3.0` as an example of a non-int that must raise `TypeError`, but does not say whether other numeric types (e.g., `decimal.Decimal`, `fractions.Fraction`, `numpy.int64`) should also be rejected or accepted.
    **Module's choice:** Only `bool` and non-`int` types are explicitly handled. Any type that is not a subclass of `int` (including `Decimal`, `Fraction`, etc.) will raise `TypeError` via the general guard, but this is incidental rather than tested.

20. **Bundle § Architecture — "convention: Python >= 3.13"**
    The bundle targets Python 3.13+, but does not say whether any 3.13-specific features (e.g., `type` statement for type aliases, improved error messages) should be used. It also does not clarify whether the module must *work* on earlier versions or may assume 3.13+.
    **Module's choice:** No Python-3.13-specific syntax is used; the code would work on any Python ≥ 3.8 (the `bit_length()` method has been available since Python 2.7, and type annotations are basic).
