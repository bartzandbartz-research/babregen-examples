# Ambiguities, silences, and contradictions in the bundle, with module choices

1. **Bundle: Architecture — "open choice: private helpers and their names"**  
   **Problem:** The bundle explicitly leaves it open whether to use a private helper for primality testing, and if so what to name it. It does not specify whether such a helper should be tested independently or exposed in any way.  
   **Module's choice:** Introduces `_is_prime(n)` as a private module-level function with an underscore prefix, following the convention that leading underscores denote internal use. No public API is added beyond `nth_prime`.

2. **Bundle: Architecture — "open choice: the algorithm"**  
   **Problem:** The bundle lists trial division vs. sieve and iteration vs. fast doubling as open choices but gives no performance requirement or constraint on memory/time complexity. The durable evaluations only test up to `nth_prime(1000) == 7919`, which is trivial for any correct algorithm, so the choice has no observable effect on correctness within the tested range.  
   **Module's choice:** Uses trial division with a 6k±1 wheel (checks divisors of the form 6k−1 and 6k+1 up to √n). This is simple, uses O(√n) time per primality test, requires no extra memory beyond a few integers, and is correct for all sizes of Python int.

3. **Bundle: Architecture — "open choice: the wording of error messages"**  
   **Problem:** The bundle does not specify what the `TypeError` or `ValueError` messages should say. Different implementations could raise with different text.  
   **Module's choice:** Uses descriptive f-strings that name the type (`type(n).__name__`) and the expected constraint ("must be an int", "must be at least 1"). The exact wording is not tested by any durable evaluation, so any reasonable message satisfies the contract.

4. **Bundle: PRI-3 — `bool` rejection**  
   **Problem:** The bundle says "An index that is not an `int` raises `TypeError`; this includes `bool`". In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` returns `True`. A naive implementation using only `isinstance(n, int)` would accept booleans. The bundle does not specify the order or mechanism for rejecting bools vs. non-int types.  
   **Module's choice:** Checks `isinstance(n, bool)` first and raises `TypeError` before checking `isinstance(n, int)`. This ensures that `True` and `False` are rejected even though they pass an `int` isinstance check.

5. **Bundle: Public contract — docstring Examples block**  
   **Problem:** The bundle provides a code example inside the docstring using `{python}` fenced syntax (Quarto/Jupyter style), but does not specify whether this is documentation-only or must be executable by some test harness. It also shows `from mathregen.primes import nth_prime` as the import path, implying the package structure exists, but the bundle says "Write `src/mathregen/primes.py` from scratch" without providing `__init__.py`.  
   **Module's choice:** Reproduces the example block verbatim in the docstring. The module itself contains no imports and is self-contained; it relies on the caller or package infrastructure to make it importable as `mathregen.primes.nth_prime`.

6. **Bundle: Architecture — "convention: one module per function"**  
   **Problem:** This convention suggests each public function gets its own file, yet the bundle provides a single file `primes.py` containing only `nth_prime`. It is unclear whether `_is_prime` should live in a separate private module or remain co-located.  
   **Module's choice:** Keeps `_is_prime` as a private helper inside the same `primes.py` file, since it has no independent public contract and is an implementation detail of `nth_prime`.

7. **Bundle: Durable evaluations — test_every_result_is_prime_and_no_prime_is_skipped**  
   **Problem:** The test checks that "no prime lies between `nth_prime(n)` and `nth_prime(n+1)`" by asserting `all(has_divisor(k) for k in range(last + 1, prime))`. This is equivalent to checking completeness of the sequence but does not constrain how large an index can be requested. The bundle never states a maximum supported `n` or any performance bound for large indices.  
   **Module's choice:** No artificial limit is imposed. The function will work for any positive integer `n`, limited only by computation time and Python's arbitrary-precision integers.

8. **Bundle: Provenance — "integers-only" section**  
   **Problem:** The provenance entry states that floats with integral values (e.g., `3.0`) must raise `TypeError`. However, the public contract docstring only says "If `n` is not an `int`, or is a `bool`." It does not explicitly mention float in the Raises section of the signature template.  
   **Module's choice:** Relies on the `isinstance(n, int)` check (after rejecting bool) to catch floats, since `float` is not `int`. This satisfies both the provenance intent and the docstring contract without special-casing floats.

9. **Bundle: Architecture — "import nothing outside depends_on" / "this unit may import: nothing inside the package"**  
   **Problem:** The bundle says the module imports nothing, but does not specify whether standard library imports (e.g., `math`, `functools`) are allowed for private helpers or optimizations. The constraint is ambiguous between "no imports at all" and "no intra-package imports."  
   **Module's choice:** Uses no imports whatsoever. All logic is implemented with built-in operators (`%`, comparison, arithmetic), keeping the module completely self-contained.

10. **Bundle: PRI-1 — `nth_prime(1000) == 7919`**  
    **Problem:** The bundle asserts this specific value as a test case but does not provide any mathematical justification or reference for why 7919 is the 1000th prime. A reader might wonder if there's an off-by-one or indexing error in the expected value itself.  
    **Module's choice:** Accepts the bundle's assertion at face value and implements the algorithm correctly so that the 1-indexed sequence produces exactly this value. The implementation counts from index 1 as specified, producing the standard OEIS A000040 sequence.
