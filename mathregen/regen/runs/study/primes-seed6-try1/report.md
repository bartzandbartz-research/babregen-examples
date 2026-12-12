# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — "one module per function"**
   The stated convention is "one module per function," yet `primes.py` contains three functions (`_is_prime`, `_next_prime`, `nth_prime`). The private helpers live in the same file as the public function, which contradicts a strict reading of the convention. **Module's choice:** All three functions are placed in one file; the two private helpers share the module with the single public function, treating them as internal implementation details rather than independently-addressable modules.

2. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle lists trial division vs. sieve and iteration vs. fast doubling as open choices but gives no performance bound or maximum expected index. Different algorithms produce different asymptotic costs with no way to verify which was intended. **Module's choice:** Trial division by odd integers up to √n for each primality test, called iteratively from `_next_prime` in a linear scan. No sieve, no wheel factorisation, no cache of previously computed primes.

3. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle does not prescribe which private helpers exist or what they are named. **Module's choice:** Two private helpers are introduced: `_is_prime(n)` for primality testing and `_next_prime(after)` for finding the next prime above a given integer.

4. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle specifies which exception types to raise but not their message strings. **Module's choice:** `TypeError` gets `"n must be an int, not {type(n).__name__}"`; `ValueError` gets `"n must be at least 1, got {n}"`.

5. **Bundle section: Intent PRI-3 — bool handling order**
   The intent says a `bool` raises `TypeError`, and the durable evaluations confirm this, but the bundle does not specify whether the `isinstance(n, bool)` check must precede the general `isinstance(n, int)` check (since `bool` is a subclass of `int`). Without ordering guidance an implementation could place them in either order; if reversed, the general `int` check would accept booleans. **Module's choice:** The `bool` check comes first; only after it passes does the general `int` check run.

6. **Bundle section: Architecture — "convention: arguments and results are Python ints"**
   This says nothing about what happens when a very large value of `n` is passed to `nth_prime`. The algorithm's time complexity for large `n` (e.g., n = 10⁶) could be prohibitively slow, but no performance envelope or expected maximum index is stated. **Module's choice:** No guard; the function computes whatever `n` the caller provides using the same trial-division approach regardless of magnitude.

7. **Bundle section: Architecture — "allowed / depends_on: nothing inside the package"**
   The bundle says this module may import nothing from inside the package and no third-party packages, but does not explicitly state whether Python standard-library imports are permitted. It could be read as "import absolutely nothing" or as "no intra-package imports; stdlib is fine." **Module's choice:** No imports of any kind; the module uses only built-in operations (`%`, comparison, `isinstance`).

8. **Bundle section: Architecture — "convention: Python >= 3.13"**
   The bundle states a minimum Python version but does not use any syntax or library feature that requires 3.13 specifically (no `type` statement, no new stdlib module). It is unclear whether the implementation should exploit 3.13-only features or merely be compatible with them. **Module's choice:** No 3.13-specific features are used; the code would run on any Python ≥ 3.x that supports type-annotation syntax (≥ 3.0 for basic annotations).

9. **Bundle section: Public contract — docstring**
   The bundle provides a verbatim public-contract docstring including an `Examples` block with a `{python}` fenced code block, but does not state whether the implementation must reproduce that docstring character-for-character or may paraphrase it. **Module's choice:** The public docstring is reproduced exactly as given in the contract.

10. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant describes a property of the output sequence but does not prescribe how it should be enforced algorithmically. A sieve-based implementation would enforce it structurally; an iterative approach enforces it by construction (always finding the next prime). The bundle is silent on which enforcement strategy to use. **Module's choice:** Enforced implicitly: `_next_prime` always returns the smallest prime strictly greater than its argument, so no prime can be skipped between consecutive calls.

11. **Bundle section: Intent PRI-3 — float with integral value**
    The intent says `float` values such as `3.0` raise `TypeError`, and a durable evaluation tests `1.0` and `2.5`. However, the bundle does not address whether `Decimal("3")`, `Fraction(3)`, or `numpy.int64(3)` (if available) should also raise `TypeError`. The rule "not an int raises TypeError" is clear for those types under Python's type system, but the bundle only enumerates specific test cases. **Module's choice:** A general `isinstance(n, int)` check rejects everything that is not exactly an `int` (including all numeric wrappers), which incidentally covers floats, Decimals, Fractions, and numpy scalars without special-casing each one.

12. **Bundle section: Public contract — `_next_prime` helper design**
    The bundle does not specify whether a `_next_prime`-style incremental search is expected or whether the implementation should generate all primes up to the n-th in bulk (e.g., via a sieve). For large `n`, the trial-division-per-candidate approach used here is O(n · √p) overall, whereas a sieve would be O(p log log p). The bundle's "open choice: the algorithm" acknowledges this but gives no guidance on which trade-offs matter. **Module's choice:** Incremental search via `_next_prime`, with no bulk generation and no memoisation of previously computed primes across calls to `nth_prime`.

13. **Bundle section: Architecture — "the package __init__ re-exports the public names"**
    This convention implies that `primes.py` should export only `nth_prime` as a public name (everything else is private). The module uses leading underscores for helpers, which satisfies this, but the bundle does not state whether `__all__` should be defined. **Module's choice:** No `__all__` is defined in the module; privacy is signalled solely by naming convention.

14. **Bundle section: Durable evaluations — test_an_index_that_is_not_an_int_raises_type_error**
    The parametrize list includes `"3"` (a string), which would fail at the type check before any value comparison. However, the bundle does not address whether a subclass of `int` (e.g., an `enum.IntEnum`) should be accepted or rejected. Python's `isinstance` returns `True` for subclasses of `int`, so such values would pass the type guard silently. **Module's choice:** Any object for which `isinstance(n, int)` is `True` and that is not a `bool` is accepted; `IntEnum` members would be silently treated as valid indices.

15. **Bundle section: Intent PRI-1 — "nth_prime(1000) == 7919"**
    The bundle gives this specific value as an evaluation checkpoint but does not state the expected performance for computing it. A naive trial-division approach to find the 1000th prime iterates through ~7919 candidates, each requiring O(√p) work; this is fast enough for the test suite but would become slow for much larger indices. No maximum index or time bound is specified anywhere in the bundle. **Module's choice:** No performance guard; correctness is prioritised over speed.
