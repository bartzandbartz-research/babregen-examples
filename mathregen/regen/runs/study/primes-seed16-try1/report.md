# Ambiguities, silences and contradictions in the bundle for `mathregen.primes`

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle explicitly leaves helper design open but never states whether a module may contain any private functions at all versus keeping everything inside `nth_prime`. The bundle also says "one public function without state" (Purpose) which could be read as "no other function of any kind." The module introduces one private helper `_is_prime`; this is consistent with the spirit of the open choice but exercises a reading that requires interpretation.

2. **Bundle section: Architecture — "open choice: the algorithm"**
   Trial division vs. sieve, iteration vs. fast doubling are left to the implementor. The bundle does not constrain performance for large indices (e.g., `nth_prime(1_000_000)`). The module chooses naive trial division with a √candidate bound and skips even candidates — correct but O(n log log n · √p) in aggregate, which is fine for the tested range (up to 7919) but would be slow for large indices.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle does not prescribe message text, only that `TypeError` and `ValueError` are raised. The module chooses its own f-string messages; any downstream test or caller that matches on message content (none is specified) would need to agree with these exact strings.

4. **Bundle section: Intent PRI-3 / Public contract — bool rejection**
   The bundle says a `bool` must raise `TypeError`. In Python, `isinstance(True, int)` returns `True`, so the check for `bool` must precede the check for `int`. The module does this correctly (checks `isinstance(n, bool)` first). However, the bundle never specifies whether the two checks should produce *different* error messages or the same one. The module produces the same message text for both cases (`"n must be an int, not 'bool'"` vs `"n must be an int, not 'float'"`) — i.e., it reports `type(n).__name__` in both branches but uses identical template wording.

5. **Bundle section: Intent PRI-3 — "a float with an integral value such as 3.0"**
   The bundle lists `float` among types that must raise `TypeError`, and the durable test includes `1.0`. However, the bundle does not address whether a caller subclassing `int` (e.g., from a numeric library) should be accepted or rejected. The module uses `isinstance(n, int)` which accepts subclasses of `int`; this is untested but could matter in exotic contexts.

6. **Bundle section: Architecture — "convention: one module per function"**
   This convention says "one module per function," yet the bundle's own public contract shows only `nth_prime` as a public name. The module adds `_is_prime` as a private helper, which is not a violation (it is not public), but the convention could be read strictly as "no other top-level def in this file." The bundle never clarifies whether private helpers count toward this rule.

7. **Bundle section: Architecture — "convention: Python >= 3.13"**
   The module uses no 3.13-specific features (e.g., no `type` statement, no pattern matching on types). The convention is stated but not exercised. If the intent were to use modern type syntax (`type candidate = int`) or other new idioms, that would be a different implementation.

8. **Bundle section: Architecture — "convention: Google-style docstring with a live `{python}` Examples block for every public function"**
   The bundle's own contract provides the exact docstring including an `Examples` block. The module reproduces it verbatim. However, the convention says "for every public function" and there is exactly one; no ambiguity arises here in practice, but if `_is_prime` were considered "public" by some reading (it isn't — leading underscore), its lack of a docstring would be a violation.

9. **Bundle section: Durable evaluations — `test_every_result_is_prime_and_no_prime_is_skipped`**
   The test iterates indices 1–79 and checks that no composite lies between consecutive results and that every result is prime. This implicitly requires the implementation to find primes in strictly increasing order with no gaps. The bundle's PRI-2 states this invariant but does not discuss whether `nth_prime` must be *efficient* for large n beyond index 1000. A naive trial-division approach (chosen by the module) passes all tests but would time out for very large indices; the bundle never sets a performance bound.

10. **Bundle section: Public contract — type annotation `n: int`**
    The signature annotates `n` as `int`, yet PRI-3 requires rejecting non-int types at runtime. Python's type annotations are not enforced at runtime (unless a tool like pydantic or a custom validator is used). The bundle does not discuss whether the function should also carry a `@runtime_checkable` protocol, use `__annotations__` introspection, or rely solely on manual checks. The module uses manual `isinstance` guards — the standard approach — but this relies on an unstated assumption that annotations are decorative only.

11. **Bundle section: Provenance "integers-only" — "The functions accept an int and refuse everything else with TypeError"**
    This states the policy uniformly for both `fibonacci` and `nth_prime`, yet the bundle's scope is only `primes`. The module implements the policy for `nth_prime` alone. If a future sibling module (`fibonacci.py`) were to disagree, the provenance entry would be contradictory across modules — but that is outside this unit's concern.

12. **Bundle section: Architecture — "this unit may import: nothing inside the package"**
    The bundle says no intra-package imports, yet also says "`__init__.py` re-exports the public names." The module itself does not import anything (no `import` statements at all), which is consistent. However, the module docstring's example block contains `from mathregen.primes import nth_prime`, implying that a package structure with `mathregen/__init__.py` must exist for the example to work. The bundle assumes this external scaffolding without defining it inside this file.

13. **Bundle section: Purpose — "The module is one public function without state"**
    The phrase "without state" could mean (a) no mutable module-level variables (which is satisfied), or (b) the function itself must not use memoization, caching, or any persistent data structure across calls. The module's `nth_prime` recomputes from scratch on every call with no caching — this satisfies both readings but only by accident; a future implementor might add an LRU cache and violate reading (b).

14. **Bundle section: Intent PRI-1 — specific values**
    The bundle pins `nth_prime(100) == 541` and `nth_prime(1000) == 7919` in the durable tests but does not specify behaviour for negative indices beyond "raises ValueError." It is silent on whether index 0 should raise `ValueError` or something else. The module raises `ValueError` for all n < 1, which matches PRI-3 and the test (which includes 0), so this works out — but the bundle's wording ("smaller than 1") leaves open whether 0 is "an index" at all conceptually.

15. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
    The module indeed performs only integer arithmetic (modular division, comparison). However, the bundle does not discuss what should happen if a caller passes an `int` subclass that overloads `__mod__` or `__lt__` with side effects. This is a theoretical concern but illustrates that "no floating-point arithmetic" is stated without addressing other numeric protocols (e.g., `numpy.int64`, which is not a Python `int` on all platforms).
