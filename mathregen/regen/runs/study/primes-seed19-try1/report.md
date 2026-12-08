# Ambiguities, silences, and contradictions in the bundle for `mathregen.primes`

---

1. **Bundle §Architecture — "convention: one module per function"**

   The architecture section declares a convention of one module per public function, yet the implementation contains two functions: `_is_prime` (a private helper) and `nth_prime`. The bundle explicitly lists "private helpers and their names" as an open choice, so this is not a contradiction in the strict sense, but it creates tension with the stated convention. **Module's choice:** the author placed `_is_prime` inside the same file rather than splitting it into a separate private module, interpreting "open choice: private helpers and their names" as also covering where they live.

2. **Bundle §Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**

   This convention says nothing about what the function should accept beyond `int`. The intent PRI-3 requires rejecting `bool` and integral floats, but the architecture-level convention only states that computation uses integers. A reader could infer from this convention alone that any argument "convertible to int" is acceptable, which contradicts PRI-3's stricter stance. **Module's choice:** follows PRI-3 strictly—rejects everything that is not `type(n) is int`, including `bool` and float subclasses.

3. **Bundle §Intent PRI-3 — rejection of `bool`**

   The intent says a `bool` must raise `TypeError`. Python's type hierarchy makes `bool` a subclass of `int`, so the conventional guard `isinstance(n, int)` would accept it. The bundle states the requirement but not the mechanism. **Module's choice:** uses `type(n) is not int` (identity check on the exact type), which rejects `bool`, any `int` subclass, and everything else that is not precisely `int`. This is stricter than necessary—it also rejects legitimate subclasses of `int`—but satisfies PRI-3.

4. **Bundle §Public contract — Raises section mentions only `TypeError` and `ValueError`**

   The contract lists no upper bound on `n` and no other exception type (e.g., `OverflowError`, `MemoryError`). For very large values of `n` the trial-division search would run indefinitely or until system resources are exhausted, but the bundle is silent on whether a maximum index should be enforced. **Module's choice:** imposes no upper bound; the function will attempt any positive `int`.

5. **Bundle §Intent PRI-1 — "nth_prime(1000) == 7919"**

   The intent item gives this as a checked value but does not state whether it is a hard requirement or merely an example. If the bundle intended to limit the maximum supported index, that constraint is absent. **Module's choice:** treats all positive indices up to whatever Python can handle as valid; no upper bound is enforced.

6. **Bundle §Architecture — "open choice: the algorithm"**

   The bundle lists trial division vs. sieve and iteration vs. fast doubling as open choices but gives no performance requirement beyond "Pace: fast." Without a benchmark or time limit, there is ambiguity about whether an efficient algorithm (e.g., a segmented sieve) would be expected for large `n`. **Module's choice:** uses simple trial division with 6k±1 optimisation (`_is_prime`). This is adequate for the test values (up to n=1000) but will be slow for very large indices.

7. **Bundle §Architecture — "open choice: the wording of error messages"**

   Error message text is explicitly left open, yet PRI-3 requires specific exception *types* (`TypeError`, `ValueError`). The bundle does not specify whether the error message must contain any particular substring that tests might match. Looking at the durable evaluations, they only check the exception type via `pytest.raises(TypeError)` and `pytest.raises(ValueError)`, not the message content. **Module's choice:** provides descriptive messages (e.g., `"n must be an int, got {type(n).__name__!r}"`) but nothing tests them.

8. **Bundle §Architecture — "primes may import from: nothing inside the package"**

   The architecture says the module imports nothing from within the package and also nothing outside `depends_on` (which is empty). This means no standard-library imports either—the bundle states "standard library only" as a convention but then says dependencies stay empty. **Module's choice:** uses no imports at all; everything is implemented with built-in operations (`%`, comparison, arithmetic).

9. **Bundle §Public contract — type annotation `n: int`**

   The signature annotates `n` as `int`, which in Python 3.10+ could be read as excluding `bool` by convention (since PEP 484 treats `bool` as a subtype of `int`). However, the runtime behaviour is what matters, and the annotation alone does not enforce anything. The bundle's intent PRI-3 makes this explicit at runtime, but the contract's type hint could mislead someone into thinking the annotation handles it. **Module's choice:** enforces the constraint at runtime via `type(n) is not int`, independent of the annotation.

10. **Bundle §Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**

    This invariant implies the function must find *every* prime in order without skipping any. The bundle does not specify whether the search should be stateful (caching previous results) or purely functional (recomputing from scratch each call). **Module's choice:** purely functional—each call to `nth_prime(n)` starts the trial-division loop from 2 and counts forward to the n-th prime, with no caching or memoisation.

11. **Bundle §Architecture — "convention: Google-style docstring with a live `{python}` Examples block for every public function"**

    The convention requires an examples block but does not specify whether it must be executable in tests or merely illustrative. The module includes one, matching the contract exactly. **Module's choice:** reproduces the example from the contract verbatim (`from mathregen.primes import nth_prime`).

12. **Bundle §Intent PRI-3 — float with integral value (e.g., `3.0`)**

    The intent explicitly calls out that a float with an integral value must raise `TypeError`. However, it does not address other numeric types such as `Decimal`, `Fraction`, or numpy integers. These are all "not `int`" but could be argued to represent exact integers. **Module's choice:** rejects everything where `type(n) is not int`, which covers all non-`int` types including `Decimal(3)` and `numpy.int64`.

13. **Bundle §Durable evaluations — test `test_every_result_is_prime_and_no_prime_is_skipped`**

    The test iterates only up to n=79, but PRI-2's invariant states a general property for all indices. The bundle does not specify whether the implementation should be expected to handle arbitrarily large indices efficiently or correctly. **Module's choice:** correctness is guaranteed for any positive `int`; performance degrades linearly (or worse) with `n`.

14. **Bundle §Provenance — "assumes: callers read the README or the docstring before they index"**

    This provenance note acknowledges that users might confuse 0-based and 1-based indexing, but places the burden on the caller rather than providing a defensive mechanism (e.g., rejecting 0 explicitly with a helpful message). The module does raise `ValueError` for n=0, which is consistent. **Module's choice:** relies on the documented convention and raises `ValueError` for any index below 1, without special-casing 0 with a distinct message.

15. **Bundle §Architecture — "convention: Python >= 3.13"**

    The bundle targets Python 3.13+ but does not state whether features like `match` statements, `type` statements (PEP 695/702), or other modern syntax should be used. **Module's choice:** uses no version-specific syntax beyond what is available in all Python 3 versions; the code is compatible with any Python ≥ 3.x despite the stated target.
