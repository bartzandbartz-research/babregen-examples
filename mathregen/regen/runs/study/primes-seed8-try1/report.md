# Ambiguity / silence / contradiction audit of `primes.py` against the regeneration bundle

1. **Bundle section: "Architecture — open choice: private helpers and their names"**  
   **Problem:** The bundle explicitly leaves it open whether to use private helper functions (and what they are called). It does not specify any signature or name for a primality-testing helper.  
   **Module's choice:** Introduces `_is_prime(n: int) -> bool` as a module-private trial-division helper. The leading underscore marks it as private; the name is descriptive and conventional.

2. **Bundle section: "Architecture — open choice: the algorithm"**  
   **Problem:** The bundle says "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)" without prescribing one. Different algorithms have very different performance characteristics for large indices.  
   **Module's choice:** Uses naive trial division up to √n in `_is_prime`, called once per candidate integer in `nth_prime`. This is simple and correct but slow for large n (e.g., nth_prime(10⁶) would be extremely slow). No sieve, no wheel factorization.

3. **Bundle section: "Architecture — open choice: the wording of error messages"**  
   **Problem:** The bundle does not specify the exact text of `TypeError` or `ValueError` messages.  
   **Module's choice:**  
   - `TypeError`: `"n must be an int, got {type(n).__name__}"`  
   - `ValueError`: `"n must be at least 1, got {n}"`  
   Both are informative but were not prescribed.

4. **Bundle section: "Intent PRI-3 — type checking of bool"**  
   **Problem:** The intent says an index that is not an `int` raises `TypeError`, and explicitly includes `bool`. However, the bundle does not specify *how* to reject `bool`. Python's `isinstance(True, int)` returns `True`, so a naive `isinstance(n, int)` check would accept booleans.  
   **Module's choice:** Uses `type(n) is not int` (exact type identity) rather than `isinstance(n, int)`. This rejects both `bool` and any hypothetical subclass of `int`, but also means that legitimate subclasses of `int` (e.g., from libraries like `numpy.int64`) would be rejected. The bundle's intent says to reject `bool`, which this achieves; the side effect on other int-like types is an unstated trade-off.

5. **Bundle section: "Intent PRI-3 — type checking of float with integral value"**  
   **Problem:** The intent explicitly mentions that a `float` with an integral value such as `3.0` must raise `TypeError`. The bundle does not say whether the check should be on the type or on the value.  
   **Module's choice:** Rejects all non-`int` types (including floats) via the exact-type check, which satisfies this requirement implicitly.

6. **Bundle section: "Architecture — convention: one module per function"**  
   **Problem:** The bundle states "one module per function" as a convention, yet also says private helpers are an open choice. It is ambiguous whether `_is_prime` counts as violating the "one module per function" rule or is exempt because it is private.  
   **Module's choice:** Places `_is_prime` in the same `primes.py` file alongside `nth_prime`, treating private helpers as implementation details that do not need their own module.

7. **Bundle section: "Architecture — allowed / depends_on"**  
   **Problem:** The bundle says "allowed, what primes may import: nothing inside the package" and "depends_on … nothing inside the package." It is silent on whether *any* standard-library imports are permitted or expected (e.g., `math.isqrt` for a faster trial-division bound).  
   **Module's choice:** Imports nothing at all. The primality test uses only arithmetic operators (`%`, comparison, multiplication) and no library functions.

8. **Bundle section: "Durable evaluations — test_an_index_that_is_not_an_int_raises_type_error"**  
   **Problem:** The evaluation parametrizes over `[1.0, 2.5, "3", None, [1]]` but does not include a custom int-like class or `numpy.int64`. It is ambiguous whether the contract intends to reject *all* non-exact-int types or only those listed in tests.  
   **Module's choice:** Rejects everything whose type is not exactly `int`, which is the strictest reading and passes all given evaluations, but would also reject values that duck-type as integers.

9. **Bundle section: "Purpose — Pace"**  
   **Problem:** The bundle says "Pace: fast" referring to the regeneration process speed, not runtime performance of the function itself. It does not specify any time complexity requirement for `nth_prime`.  
   **Module's choice:** No attempt at optimization beyond skipping even numbers in `_is_prime`. For large indices (e.g., n = 10⁶), the O(n√n) total time would be impractical, but the bundle provides no benchmark or bound that would force a better algorithm.

10. **Bundle section: "Public contract — docstring Examples block"**  
    **Problem:** The contract shows an example block with `from mathregen.primes import nth_prime` and a list comprehension printing the first 10 primes. It is ambiguous whether this exact output must be reproducible or merely illustrative.  
    **Module's choice:** Reproduced verbatim in the module docstring, which will produce `[2, 3, 5, 7, 11, 13, 17, 19, 23, 29]` when executed—correct per PRI-1.

11. **Bundle section: "Intent PRI-2 — no prime is skipped"**  
    **Problem:** The invariant states that results increase strictly and no prime lies between consecutive outputs. It does not specify whether this should be *enforced* at runtime (e.g., by assertion) or merely guaranteed by the algorithm's correctness.  
    **Module's choice:** Not enforced at runtime; relies on the algorithm being correct by construction (linear scan over candidates, testing each for primality).

12. **Bundle section: "Architecture — convention: Python >= 3.13"**  
    **Problem:** The bundle specifies Python ≥ 3.13 but does not use any 3.13-specific features or syntax in the contract. It is ambiguous whether modern type-annotation syntax (e.g., `type` statement, `override`) should be used.  
    **Module's choice:** Uses only basic annotations (`n: int`, `-> bool`, `-> int`) that are valid in Python 3.9+. No version-specific features are employed.

13. **Bundle section: "Consumers — src/mathregen/__init__.py"**  
    **Problem:** The bundle says the `__init__.py` re-exports public names, but does not specify which names are considered "public" beyond `nth_prime`. It is ambiguous whether `_is_prime` should be excluded from any `__all__` or star-import.  
    **Module's choice:** Only `nth_prime` is defined as a non-private name. No `__all__` is declared in the module itself (that would belong in `__init__.py`, which is not part of this file).

14. **Bundle section: "Intent PRI-3 — Raises TypeError if n is a bool"**  
    **Problem:** The docstring in the public contract says `TypeError: If n is not an int, or is a bool.` This phrasing ("or is a bool") could be read as redundant (since a bool *is* technically an int subclass) or as emphasizing that the function must be stricter than normal Python conventions.  
    **Module's choice:** The docstring reproduces this wording exactly. The implementation enforces it via `type(n) is not int`.
