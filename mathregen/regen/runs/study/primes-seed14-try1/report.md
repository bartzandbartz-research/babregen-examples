# Ambiguities, silences, and contradictions in the bundle

---

1. **Module-level exports / public API surface**
   - **Bundle section:** Purpose ("The module is one public function without state"), Architecture conventions ("one module per function; the package `__init__` re-exports the public names").
   - **Problem:** The bundle says "one public function" and lists only `nth_prime`, but does not say whether a private helper like `_is_prime` may exist at module level. A strict reading of "one public function without state" could be taken to mean no other functions at all, or it could simply mean one *public* function is permitted while private helpers are fine.
   - **Module's choice:** Introduces a private top-level helper `_is_prime(candidate: int) -> bool` with its own Google-style docstring.

2. **Algorithm**
   - **Bundle section:** Architecture ("open choice: the algorithm (iteration or fast doubling; trial division or a sieve)").
   - **Problem:** Explicitly left open. No guidance on whether efficiency matters beyond "pass the tests," and no bound is placed on how large an index callers might supply.
   - **Module's choice:** Uses naive trial division for every candidate, scanning odd numbers up to √candidate via a private `_is_prime` helper. No sieve, no memoisation, no caching of previously found primes between calls.

3. **Error-message wording**
   - **Bundle section:** Architecture ("open choice: the wording of error messages").
   - **Problem:** Explicitly left open; tests only check exception type, not message content.
   - **Module's choice:** `"n must be an int, got {type(n).__name__}"` for `TypeError`; `"n must be at least 1, got {n}"` for `ValueError`.

4. **Upper bound on the index**
   - **Bundle section:** Provenance (`integers-only`: "assumes: no caller needs an approximate value for a very large index"); Intent PRI-2 (invariant about strict increase).
   - **Problem:** The bundle never states a maximum or even an expected range for `n`. Python's arbitrary-precision integers mean there is no hard limit, but the O(n log log n)-ish search could be impractically slow for large indices. No guidance on whether performance at scale matters beyond passing the durable evaluations.
   - **Module's choice:** No bound; accepts any `int ≥ 1` and computes linearly through candidates.

5. **`__all__` definition**
   - **Bundle section:** Architecture conventions ("the package `__init__` re-exports the public names").
   - **Problem:** The bundle does not say whether the module should define an `__all__` list, nor what it should contain if so. Without `__all__`, `from mathregen.primes import *` would also export `_is_prime`.
   - **Module's choice:** No `__all__` is defined; private names are prefixed with `_` by convention only.

6. **Docstring for the private helper**
   - **Bundle section:** Architecture conventions ("Google-style docstring … for every public function").
   - **Problem:** The convention says "every public function," leaving the documentation of private helpers unspecified. Should a private helper carry a full Google-style docstring or be left bare?
   - **Module's choice:** `_is_prime` receives a full Google-style docstring with Args and Returns sections, treated as if it were public.

7. **Type-hint precision for the index**
   - **Bundle section:** Public contract (signature `nth_prime(n: int) -> int`).
   - **Problem:** The type hint says `int`, but PRI-3 requires rejecting `bool` at runtime even though `bool` is a subclass of `int`. There is no way to express "int but not bool" in the annotation. The bundle does not discuss whether the hint should be narrowed (e.g., via a type alias) or left as-is with the mismatch acknowledged only in prose.
   - **Module's choice:** Keeps the signature exactly as given (`n: int`), relying on runtime checks and docstring to communicate the bool rejection.

8. **Error raised for `bool`**
   - **Bundle section:** Intent PRI-3 ("An index that is not an `int` raises `TypeError`; this includes `bool`").
   - **Problem:** The bundle says a `bool` should raise `TypeError`, but Python's type system considers `bool` to *be* an `int`. The intent treats `bool` as "not an int" for validation purposes, which is a semantic override of the language. No guidance on whether this check should be implemented via `isinstance(n, bool)` before or after `isinstance(n, int)`, nor whether a custom exception message would differ.
   - **Module's choice:** Checks `isinstance(n, bool)` first (raising `TypeError` with the same message pattern), then checks `not isinstance(n, int)`. Both raise the same type of error and use essentially the same message format.

9. **Ordering of validation (ValueError vs TypeError)**
   - **Bundle section:** Intent PRI-3; Durable evaluations (`test_an_index_below_one_raises_value_error`, `test_a_bool_index_raises_type_error`).
   - **Problem:** The bundle does not specify which exception takes priority when an argument could trigger both checks. For example, if someone passed a value that is both "not an int" and somehow also conceptually below 1 (impossible in practice for the tested types, but the ordering principle matters). More importantly: what about `n = False`? It is a `bool`, so it should raise `TypeError`, but its integer value is 0 which is below 1. The bundle doesn't discuss this interaction.
   - **Module's choice:** Type check runs first (both bool and non-int checks precede the value-range check), so `False` raises `TypeError` before the `ValueError` path can be reached.

10. **Performance expectation / algorithmic complexity**
    - **Bundle section:** Purpose ("Pace: fast"); Intent PRI-2; Durable evaluations (tests up to n=1000).
    - **Problem:** "Fast" is ambiguous — it could mean wall-clock performance, development speed, or asymptotic complexity. The tests only exercise indices up to 1000, but PRI-2 states a universal invariant ("every result … no prime lies between nth_prime(n) and nth_prime(n+1)") that applies for all valid inputs. No guidance on whether the function should handle very large indices efficiently.
    - **Module's choice:** Uses straightforward trial division with 6k±1 wheel factorisation; recomputes primality from scratch for every candidate with no caching or incremental sieve. Adequate for test-scale usage but O(n log n) in the index.

11. **Statelessness across calls**
    - **Bundle section:** Purpose ("The module is one public function without state").
    - **Problem:** The bundle says "without state" but does not clarify whether this means no mutable module-level variables, or also prohibits caching / memoisation between calls (e.g., keeping a list of found primes in a closure or class variable).
    - **Module's choice:** Fully stateless; every call to `nth_prime` starts from scratch with no memory of prior invocations.

12. **Thread safety**
    - **Bundle section:** Purpose ("without state").
    - **Problem:** Not mentioned anywhere in the bundle. A stateless function is trivially thread-safe, but if a future implementation added caching or a sieve, this would become relevant. The silence means there is no requirement either way.
    - **Module's choice:** Trivially safe because it holds no state.

13. **Import of `math` module for `_is_prime`**
    - **Bundle section:** Architecture ("this unit may import: nothing inside the package"; "standard library only").
    - **Problem:** The bundle says standard-library imports are allowed but does not enumerate which ones. It is ambiguous whether importing from `math`, `itertools`, or other stdlib modules is expected or discouraged. No explicit prohibition, no explicit permission beyond the general "standard library only" convention.
    - **Module's choice:** Imports nothing at all — uses only built-in arithmetic operators and control flow.

14. **Negative index handling**
    - **Bundle section:** Intent PRI-3 ("An index below 1 raises `ValueError`"); Durable evaluations (`test_an_index_below_one_raises_value_error` tests 0, −1, −100).
    - **Problem:** The bundle says "below 1" which includes all integers ≤ 0. But it doesn't discuss whether the check should happen before or after type validation (already covered in item 9), nor whether there is any semantic difference between 0 and negative values in the error message.
    - **Module's choice:** A single `if n < 1` check catches all non-positive integers uniformly, with the offending value included in the error message.

15. **Docstring example output**
    - **Bundle section:** Public contract (Examples block shows `[nth_prime(n) for n in range(1, 11)]`).
    - **Problem:** The example block does not show expected output inline (no `# =>` comment or similar). It is unclear whether the doc-test infrastructure will execute this and compare against anything, or merely use it as illustrative code.
    - **Module's choice:** Reproduces the example verbatim from the contract without adding expected-output annotations.
