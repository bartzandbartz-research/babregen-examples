# Ambiguity / silence / contradiction register for `primes.py`

---

1. **Bundle §Architecture — "open choice: private helpers and their names"**
 The bundle declares that helper functions are allowed but leaves their number, signatures, names, visibility convention (leading underscore vs. double-underscore), and even *whether* they exist entirely open. The module introduces two private helpers: `_is_prime(candidate)` for a primality test and `_next_prime(after)` to find the successor prime. Both carry leading underscores by Python convention; neither is re-exported or documented in any public docstring beyond its own Args/Returns block.

2. **Bundle §Architecture — "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)"**
 The bundle explicitly leaves the algorithm unspecified, listing four possibilities and even suggesting a "fast doubling" technique that is not standard for primes (it is used in Fibonacci contexts). The module chooses plain trial division with 6*k ± 1 wheel factorisation: it tests divisibility by 2, then 3, then steps through pairs `(factor, factor+2)` starting at 5. No sieve, no probabilistic test, no advanced algorithm.

3. **Bundle §Architecture — "open choice: the wording of error messages"**
 The bundle says error message text is open but does not state any constraints (no interpolation of user input? no i18n?). The module uses f-strings that embed `type(n).__name__` and the offending value `n`. This means a caller who passes a string gets `"n must be an int, not str"`, while a caller who passes `bool` gets `"n must be an int, not bool"` — two different messages for two different error conditions.

4. **Bundle §PRI-3 / Public contract — TypeError for non-int vs. ValueError for out-of-range**
 The bundle says an index below 1 raises `ValueError` and a non-int raises `TypeError`. It does not say which check runs first, so the behaviour when *both* conditions could apply (e.g. `n = True`, which is both a bool/int and has value 1) is ambiguous. The module checks `isinstance(n, bool)` **before** `isinstance(n, int)` **before** `n < 1`, so `True` raises `TypeError` even though its integer value (1) would be valid for the range check.

5. **Bundle §PRI-3 — "a float with an integral value such as 3.0"**
 The intent item explicitly lists a float like `3.0` as something that must raise `TypeError`. However, the Public contract docstring says only `"If n is not an int, or is a bool"`, which does not name floats separately. A reader of the docstring alone might think a float with value 1 would be accepted (since `int(3.0) == 3`). The module follows the intent item: any non-`int` instance raises `TypeError`, including floats, strings, `None`, lists — everything that is not an `int`.

6. **Bundle §PRI-1 / Provenance — upper bound on n**
 No intent item or provenance entry specifies a maximum value for `n`. The bundle does not discuss performance expectations beyond "Pace: fast". For very large `n` the module's trial-division approach becomes extremely slow (each candidate is tested independently, no sieve reuse). The module silently accepts any `n ≥ 1`; there is no upper-bound guard.

7. **Bundle §Architecture — "convention: one module per function"**
 This convention states that each public function gets its own module. Yet the bundle also says private helpers are an open choice. If a future unit added more prime functions (e.g. `prime_counting_function`), would they share `_is_prime`? The current module bundles two helpers with one public function, which is consistent but sets no precedent for sharing across modules.

8. **Bundle §Public contract — Examples block**
 The docstring example calls `nth_prime(n) for n in range(1, 11)` and prints the result, but does not show what output to expect or assert correctness. It imports from `mathregen.primes` rather than `mathregen`, so it exercises the module path directly rather than the package re-export. The module reproduces this example verbatim from the contract without modification.

9. **Bundle §Architecture — "convention: Python >= 3.13"**
 No feature specific to Python 3.13 is used in the module. There are no `type` statements, no pattern matching on new syntax, no PEP 695 generics. The type annotation uses the traditional `n: int -> int` style rather than any newer form. The bundle's version requirement is not leveraged.

10. **Bundle §Architecture — "this unit may import: nothing inside the package"**
 This is stated twice (once as "`primes` may import from: nothing inside the package" and once as "this unit may import: nothing inside the package"), which is redundant but consistent. The module imports nothing at all — not even from `__future__` or `typing`.

11. **Bundle §PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
 This invariant implies strict monotonicity and completeness, but does not specify *how* to prove it. The module satisfies it by construction: `_next_prime` always advances by stepping through candidates from `after + 1` upward, testing each with `_is_prime`. There is no gap possible because every integer in the range is implicitly visited.

12. **Bundle §Durable evaluations — test helper `has_divisor`**
 The evaluation's own primality test (`has_divisor`) iterates from 2 to k-1, making it O(k) per candidate. This means `test_every_result_is_prime_and_no_prime_is_skipped` is already slow for large primes, but the bundle does not comment on this or suggest a faster oracle. The module's own `_is_prime` uses trial division up to √n, which is asymptotically better but still exponential in the number of digits.

13. **Bundle §Provenance "integers-only" — reference to `fibonacci.py`**
 The provenance entry cites `file:src/mathregen/fibonacci.py` as evidence for the integers-only convention, implying that a companion module exists and follows the same pattern. This creates an implicit expectation of symmetry (same error-checking order, same style) that is not stated explicitly. The module's checking order (`bool` → `int` → range) may or may not match `fibonacci.py`; we cannot verify this without seeing that file.

14. **Bundle §Consumers — `scripts/table.py`**
 The bundle lists a consumer script that "prints the first values" but does not specify how many values, in what format, or whether it depends on any particular return type beyond `int`. The module's public API is sufficient for this consumer as specified, but the exact output format of the script is unknown.

15. **Bundle §Architecture — no mention of `__all__`**
 The convention says "the package `__init__` re-exports the public names," implying that the module itself does not define `__all__`. The module indeed omits `__all__`, making all top-level names importable with `from mathregen.primes import *`. In practice only `nth_prime` is intended as public, but `_is_prime` and `_next_prime` are technically accessible via wildcard import (though the leading underscore suppresses them from `*`).

16. **Bundle — no specification for negative or zero n beyond "raises ValueError"**
 The bundle says indices below 1 raise `ValueError`. It does not discuss whether very large negative values should be handled differently, nor whether there is a memory/time guard. The module simply checks `n < 1` and raises `ValueError`, with no upper-bound or resource-exhaustion protection.
