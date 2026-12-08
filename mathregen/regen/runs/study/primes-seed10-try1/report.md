# Ambiguities, silences, and contradictions in the bundle vs. choices in `primes.py`

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**

   **Problem:** The bundle explicitly leaves it open whether to use a private helper at all, and if so what to name it. The module introduces `_is_prime(candidate)` as such a helper. This is a design decision the bundle does not prescribe.

   **Choice made:** A single private function `_is_prime` encapsulating trial division up to √candidate. No other helpers exist.

2. **Bundle section: Architecture — "open choice: the algorithm"**

   **Problem:** The bundle lists several possible algorithms (trial division, sieve, fast doubling) and calls it an open choice. The module must pick one; no intent item constrains which is correct as long as PRI-1 through PRI-3 hold. For very large `n` the chosen algorithm has different performance characteristics than alternatives (e.g., a segmented sieve or a priority-queue-based generator).

   **Choice made:** Naive trial division with an odd-divisor optimisation (`_is_prime`). This is O(n · √p) overall for `nth_prime(n)` — adequate for the tested values but not efficient for very large indices.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**

   **Problem:** The bundle does not prescribe exact error message strings, only that `TypeError` and `ValueError` are raised. Tests check exception types only, never message content.

   **Choice made:** `"n must be an int, not {type(n).__name__}"` for TypeError; `"n must be at least 1, got {n}"` for ValueError. These messages are invented by the module author.

4. **Bundle section: Architecture — "convention: one module per function"**

   **Problem:** This convention says "one module per function," yet the module contains two functions (`nth_prime` and `_is_prime`). The private helper is arguably not a public function, so this may or may not be a violation depending on how strictly "function" is read.

   **Choice made:** Both functions live in `primes.py`. The private helper is treated as an implementation detail rather than a public function requiring its own module.

5. **Bundle section: Architecture — convention about `__init__.py` re-exports**

   **Problem:** The bundle states that the package `__init__.py` re-exports the public names, but does not specify whether `_is_prime` should also be exported or hidden. The name starts with an underscore, which is the Python convention for private.

   **Choice made:** Only `nth_prime` is intended to be re-exported; `_is_prime` is prefixed with an underscore and left private.

6. **Bundle section: Intent PRI-3 — bool rejection**

   **Problem:** The intent says that a `bool` raises `TypeError`, but the mechanism for detecting this in Python is not prescribed. In Python, `bool` is a subclass of `int`, so a simple `isinstance(n, int)` check would accept booleans. The bundle does not say *how* to reject them — only *that* they must be rejected.

   **Choice made:** An explicit `isinstance(n, bool)` check precedes the general `isinstance(n, int)` check, raising TypeError for both `True` and `False`. This is correct but relies on checking `bool` first because of the subclass relationship.

7. **Bundle section: Intent PRI-3 — "a float with an integral value such as 3.0"**

   **Problem:** The intent says floats must raise `TypeError`, including those with integral values. The module handles this correctly via the general `isinstance(n, int)` check (floats are not ints), but the bundle does not address whether subclasses of `int` other than `bool` should also be rejected or accepted.

   **Choice made:** Only `bool` is singled out for rejection among potential `int` subclasses. Other `int` subclasses (e.g., from libraries) would pass the type check and be accepted silently. The bundle is silent on this edge case.

8. **Bundle section: Intent PRI-3 — negative index**

   **Problem:** The intent says "an index below 1 raises ValueError." Python supports negative indexing for many sequences, but there is no mathematical meaning to a negative prime index. The bundle does not discuss whether the error message should distinguish between 0 and negative values or treat them uniformly.

   **Choice made:** All values below 1 (including negatives) raise `ValueError` with a single message format. No special handling for any particular negative value.

9. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**

   **Problem:** This invariant is stated as a property of the function's results, but it is not directly enforceable by the implementation in isolation — it is an emergent property of returning consecutive primes. The bundle does not say whether the module should guarantee this via its algorithm or whether it is merely a test expectation.

   **Choice made:** The trial-division approach naturally produces every prime in order (by incrementing `candidate` and testing each), so the invariant holds by construction. No additional mechanism is needed.

10. **Bundle section: Public contract — docstring says "no floating-point arithmetic"**

    **Problem:** This convention is stated at the package level but not restated in the function's Raises or error handling. If a caller passes a float, it raises TypeError before any computation occurs. The bundle does not discuss whether very large `int` values could cause issues (e.g., memory exhaustion during the trial-division loop).

    **Choice made:** No guard against unreasonably large `n`. The function will attempt to compute `nth_prime(n)` for any `n ≥ 1`, and will run until it finds the answer — potentially forever for very large values.

11. **Bundle section: Architecture — "Pace: fast"**

    **Problem:** "Fast" is ambiguous — does it mean fast wall-clock time, fast development turnaround, or fast algorithmic complexity? The bundle uses this word without a clear definition in context of the implementation choices.

    **Choice made:** Interpreted as simple and correct rather than optimised. Trial division is not algorithmically fast for large inputs but is straightforward to implement correctly.

12. **Bundle section: Durable evaluations — test_every_result_is_prime_and_no_prime_is_skipped**

    **Problem:** The test uses `has_divisor(k)` which checks divisibility from 2 to k−1, making it O(k) per call. This is extremely slow for large primes but the test only goes up to n=80 (the 80th prime is 409). The bundle does not discuss performance of the tests themselves or whether they should be considered "durable" in a performance sense.

    **Choice made:** Not applicable to the module directly — the module's algorithm must simply produce correct results; test performance is outside its scope.
