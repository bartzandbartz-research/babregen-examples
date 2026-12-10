# Ambiguity / silence / contradiction audit for `primes.py`

Each item names the bundle section, the gap it exposes, and the choice the generated module makes.

---

1. **Architecture — "open choice: private helpers and their names"**
   The bundle declares this open but does not enumerate what kinds of helpers are allowed (a primality test? a sieve generator? an integer-sqrt utility?). The module introduces exactly one private helper, `_is_prime(n)`, using trial division up to √n. No name is dictated by the bundle; the leading-underscore convention is assumed from Python norms.

2. **Architecture — "open choice: the algorithm"**
   The bundle lists four possibilities (iteration / fast doubling × trial division / sieve) without constraining which one fits large indices. The module chooses plain trial division for `_is_prime` and a simple incrementing candidate loop in `nth_prime`. This is correct but O(n log n)-ish; no performance target beyond "fast" pace is stated.

3. **Architecture — "open choice: the wording of error messages"**
   No message text is prescribed. The module writes f-string messages such as `"n must be an int, not {type(n).__name__}"` and `"n must be at least 1, got {n}"`. These are reasonable but arbitrary; a caller matching on message text would break under any other regeneration.

4. **PRI-3 vs. Architecture — `bool` rejection**
   PRI-3 says "this includes `bool`" while the Architecture conventions say nothing about rejecting subclasses of `int`. The module rejects `bool` explicitly before checking `isinstance(n, int)`, which is the correct order (since `bool` *is* a subclass of `int`). However, the bundle does not specify whether other `int`-like types (e.g. NumPy integers, `enum.IntEnum`) should also be rejected or accepted; the module rejects everything that is not an exact `int`, which may be stricter than callers expect.

5. **PRI-3 — type-checking order for negative ints**
   The bundle does not state whether a call like `nth_prime(True)` should raise `TypeError` (bool check) before or after a value check, nor what happens with `nth_prime(-1)` vs. `nth_prime(False)`. The module checks `isinstance(n, bool)` first, then `isinstance(n, int)`, then `n < 1`. This means `False` raises `TypeError`, not `ValueError`; the tests confirm this is correct, but a different regeneration could reasonably have chosen the opposite order.

6. **Public contract — return type for out-of-range or very large indices**
   The bundle says "an `int` of at least 1" in the Args section but sets no upper bound and does not discuss performance or memory for very large n (e.g. nth_prime(10⁷)). The module uses an unbounded while-loop with no early termination guard, so it will simply run until it finds the prime. No limit is documented.

7. **Purpose — "one public function without state"**
   The bundle says the module has one public function but does not forbid private helpers from carrying state (e.g. a cached sieve). The module keeps `_is_prime` stateless and recomputes for every candidate, which is correct but potentially slow for large indices.

8. **Durable evaluations — `has_divisor` helper in tests**
   The test file defines `has_divisor(k)` using trial division up to k−1. This is O(k) per call. For the range tested (up to ~79th prime = 397), this is fine, but it implicitly constrains how large the evaluation indices can be without timing out. The bundle does not discuss performance budgets for the tests themselves; the module's algorithm must complete within whatever time limit CI enforces.

9. **Architecture — "convention: one module per function"**
   This convention implies that if a second public function were ever added (e.g. `is_prime`), it would go in its own file. The bundle does not say whether `_is_prime` is considered a "function" for this purpose or merely an implementation detail. The module keeps it as a private helper in the same file, which seems to be what was intended.

10. **Architecture — `allowed` vs. `depends_on`**
    Both are listed as "nothing inside the package." This means the module cannot import from any sibling module (e.g., no shared `_math_utils`). The bundle does not discuss whether standard-library imports are allowed (they clearly are, per "standard library only"), but it also doesn't list specific stdlib modules that might be useful (e.g. `math.isqrt`). The module uses none.

11. **PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant is stated as a property of the function but cannot be enforced by any single call; it requires sequential calls to be consistent. The bundle does not discuss whether the function should maintain internal state (a sieve cache) to speed up consecutive calls, or whether each call is fully independent. The module treats every call independently with no caching.

12. **Provenance — "assumes: callers read the README or the docstring before they index"**
    This is an assumption about caller behaviour, not a code constraint. The bundle does not specify what happens if a caller passes `n=0` expecting 0-indexed semantics. The module raises `ValueError`, which is correct per PRI-3 but provides no migration hint or deprecation path for someone accustomed to 0-indexing.

13. **Public contract — Examples block**
    The docstring shows an example using `from mathregen.primes import nth_prime`. This hard-codes the package path. If the module is ever regenerated outside that package structure, the import in the docstring would be wrong. The bundle does not discuss whether the import path in examples should be considered part of the contract or merely illustrative.

14. **Consumers — `scripts/table.py` and `README.md`**
    These are listed as consumers but their content is not provided. The module must keep the signature compatible, which it does, but there is no way to verify from the bundle alone whether these consumers rely on any behaviour beyond what PRI-1..3 state (e.g., printing format, error message text).

15. **Durable evaluations — `test_an_index_that_is_not_an_int_raises_type_error`**
    The parametrized list includes `[1]` (a list) and `"3"` (a string), but not a dict or tuple. The module's type check (`not isinstance(n, int)`) catches all non-int types generically, so this is fine, but the bundle does not specify whether a custom class that subclasses `int` should be accepted or rejected.

16. **Architecture — "Pace: fast"**
    This is vague. It could mean "the code runs quickly" (performance) or "write it quickly" (development pace). The module interprets it as a performance hint and uses the simplest correct algorithm, but does not optimize (e.g., no wheel factorization, no segmented sieve for large n).

17. **PRI-1 — `nth_prime(1000) == 7919`**
    This is stated in both PRI-1 and the tests. The module has no special handling; it simply counts primes one by one. For n=1000, this requires testing roughly 8000 candidates with trial division, which is fast enough but not documented as a performance characteristic anywhere in the bundle.

18. **Silence — thread safety / reentrancy**
    The bundle says "without state," implying each call is independent and the function is trivially thread-safe. The module honours this (no globals, no caches), but the bundle never explicitly states a thread-safety requirement. A different regeneration could have added a cache and broken that property.

19. **Silence — negative or zero indices beyond ValueError**
    PRI-3 says "an index below 1 raises `ValueError`." The tests check n ∈ {0, −1, −100}. The module checks `n < 1`, which covers all of these. However, the bundle does not discuss whether extremely large negative values (e.g., Python's arbitrary-precision integers) should behave identically; they do with this implementation, but no test confirms it.

20. **Silence — the `_is_prime` helper is not exported or tested directly**
    The bundle says "one public function" and the tests only import `nth_prime`. The module defines `_is_prime` as a private helper. If the name `_is_prime` were changed (e.g., to `_trial_division`), no test would break, but any external code that imported it (violating the contract) would break. The bundle does not discuss whether private helpers are part of any internal contract.
