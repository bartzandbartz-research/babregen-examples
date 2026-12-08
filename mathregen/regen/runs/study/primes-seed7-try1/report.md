# Ambiguities, silences, and contradictions in the bundle — choices made by `primes.py`

---

1. **Bundle §Architecture — upper bound on *n* is unspecified.**
   The bundle never states a maximum value for `n`. An unbounded trial-division loop over every odd candidate is correct but impractical for large indices (e.g., `nth_prime(10⁷)` would take minutes to hours). The module makes no concession: it accepts any `int ≥ 1` and runs the simple algorithm regardless of magnitude. A production implementation might cap `n`, switch to a segmented sieve, or raise on absurdly large inputs; this module does none of that.

2. **Bundle §Architecture — "open choice: the algorithm" is left entirely open.**
   The bundle lists trial division and sieving as options but gives no guidance on which is preferred for what regime. The module chooses plain trial division by odd numbers up to √candidate, with a private helper `_is_prime`. This is simple and correct but has O(n log n / ln n) time complexity; a sieve of Eratosthenes would be faster for large batches of primes.

3. **Bundle §Architecture — "open choice: private helpers and their names."**
   The bundle does not say whether private helpers are allowed or what they should be called. The module introduces `_is_prime` as a private helper, making the naming choice freely.

4. **Bundle §Intent PRI-3 vs §Public contract — `bool` rejection is redundant in the type annotation.**
   PRI-3 says `bool` must raise `TypeError`, but the signature uses `n: int` and Python's type system treats `bool` as a subtype of `int`. There is no way to express "reject bool" in the annotation. The module resolves this with two explicit checks — first for `isinstance(n, bool)`, then for `not isinstance(n, int)` — producing an identical error message from both branches.

5. **Bundle §Intent PRI-3 vs §Durable evaluations — no test exercises a subclass of `int`.**
   The bundle's tests only check exact types (`bool`, `float`, `str`, `None`, `list`). A caller passing an `IntEnum` member or another `int` subclass would pass the module's `isinstance(n, int)` guard silently. The bundle is silent on whether subclasses should be accepted or rejected; the module accepts them (standard Python behaviour).

6. **Bundle §Architecture — no upper bound stated for *n*, so error messages for extreme values are unconstrained.**
   If a caller passes an astronomically large `n`, the function will loop forever without producing output or raising. The bundle neither requires nor forbids this; the module lets it happen naturally.

7. **Bundle §Public contract — error message wording is explicitly open, but tests do not verify it either.**
   The bundle says "open choice: the wording of error messages." The durable evaluations use `pytest.raises(TypeError)` and `pytest.raises(ValueError)` without checking the `.args` or string representation. The module chooses f-string messages like `"n must be an int, got {type}"` and `"n must be at least 1, got {n}"`, but these are invisible to the test suite.

8. **Bundle §Architecture — "convention: one module per function" vs the existence of a private helper.**
   The convention says one module per *function*, implying each public function lives alone. The bundle simultaneously allows private helpers ("open choice"), creating mild tension about whether `_is_prime` is architecturally legitimate or should have been inlined. The module extracts it as a separate private function, trusting the "open choice" clause to cover this.

9. **Bundle §Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)" implies a completeness guarantee for all indices, but no test checks beyond index 80.**
   The invariant is stated universally ("every result"), yet the durable evaluation only tests up to `nth_prime(79)` in its loop. A buggy implementation that happens to work for small values and breaks at larger ones would pass. The module makes no special provision; it relies on the algorithm being correct in general, which trial division is.

10. **Bundle §Public contract — docstring says "an `int` of at least 1" but does not specify whether negative zero or other exotic values should be handled.**
    Python has no negative zero for `int`, so this is a non-issue in practice, but the bundle's phrasing ("at least 1") could theoretically be read as requiring a pre-check that rejects all integers below 1 before any computation begins. The module does check `n < 1` early and raises immediately, which satisfies both readings.

11. **Bundle §Architecture — "this unit may import: nothing inside the package" vs the Examples block importing from `mathregen.primes`.**
    The architecture constraint says no intra-package imports for this module, but the example code in the docstring does `from mathregen.primes import nth_prime`, which requires the package to be installed. This is not a contradiction (the constraint governs what the *module* imports at runtime), but it creates a mild inconsistency if someone tries to run the examples without installing the package first. The module faithfully reproduces the example as given.

12. **Bundle §Intent PRI-3 — "a `float` with an integral value such as `3.0`" is called out, but `complex`, `Decimal`, and `Fraction` are not mentioned.**
    The bundle singles out `bool` and `float` as types that must be rejected even though they can masquerade as `int`. Other numeric types like `decimal.Decimal(6)` or `fractions.Fraction(3, 1)` could also satisfy arithmetic operations silently. The module's `isinstance(n, int)` check rejects all of them uniformly, but the bundle only names two specific offenders.

13. **Bundle §Provenance — "assumes: callers read the README or the docstring before they index" is an assumption about behaviour outside this module.**
    The indexing convention (count from 1) depends on the caller understanding it. No runtime guard can detect whether a caller *intended* 0-based indexing and passed `n=0` expecting the first prime. The bundle acknowledges this with an "assumes" note but provides no defensive measure; the module simply raises `ValueError` for `n < 1`, which is the only actionable thing it can do.

14. **Bundle §Architecture — Python ≥ 3.13 is specified, enabling modern syntax (type parameterisation, etc.), but the contract uses no such features.**
    The bundle says "Python >= 3.13" as a convention, yet the public signature uses only `int` annotations available since Python 3.0. There is no guidance on whether to use 3.12+ syntax (e.g., `type` alias, PEP 695 generics). The module sticks with plain `int` annotations, which are correct but do not exploit the stated minimum version.

15. **Bundle §Durable evaluations — `has_divisor` in the test file starts its range at 2, implicitly assuming all values ≥ 2.**
    If `nth_prime` were to return a value < 2 (a bug), the test's `has_divisor(prime)` would call `any(... for d in range(2, prime))`, which returns `False` for an empty range when `prime ≤ 2`. For `prime = 1`, this would mean "1 has no divisor between 2 and 0," making the assertion pass incorrectly. The bundle's test does not guard against primality of values below 2 explicitly (it relies on the sequence starting at 2). The module is correct, but the test has a latent gap for `prime ∈ {0, 1}`.

16. **Bundle §Intent PRI-1 — "nth_prime(1000) == 7919" is given as a known value, but no derivation or proof is offered.**
    The bundle asserts this without showing how it was computed. If the value were wrong in the bundle, both the implementation and the test would agree on the wrong answer. The module trusts the bundle's stated value; it has no independent way to verify it.

17. **Bundle §Architecture — "convention: Google-style docstring with a live `{python}` Examples block" but no convention for private helpers.**
    The bundle mandates Google-style docstrings for public functions but is silent on whether private helpers need docstrings at all. The module gives `_is_prime` a full Google-style docstring (Args, Returns), exceeding the minimum requirement and adding maintenance surface that may diverge from the implementation if not kept in sync.

18. **Bundle §Intent PRI-3 — "An index below 1 raises ValueError" but does not specify whether `n = 0` should raise `ValueError` or something else.**
    The bundle says "below 1," which includes 0 and all negatives. It is unambiguous in the abstract, but a reader might wonder whether `nth_prime(0)` should return the first prime (reinterpreting as 0-based) rather than raising. The module raises `ValueError` for all `n < 1`, following PRI-3 literally.

19. **Bundle §Consumers — "`scripts/table.py` prints the first values" but no specification of how many or which ones.**
    The consumer list says a script prints "the first values," giving no count, format, or range. This is irrelevant to `primes.py` itself but means the module's performance characteristics matter for whatever range that script uses. If the script requests `nth_prime(10⁶)`, the module would be very slow. The bundle gives no guidance on expected magnitudes.

20. **Bundle §Architecture — "the package `__init__` re-exports the public names" but does not specify whether `nth_prime` is the only public name or whether `_is_prime` might leak.**
    The module defines `_is_prime` with a leading underscore, signalling privacy by convention. But nothing in the bundle enforces that private helpers remain hidden; if someone accidentally imports from the package namespace, they could reach it. The module relies on Python naming conventions alone.
