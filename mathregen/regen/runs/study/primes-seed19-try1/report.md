# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — `allowed` vs `depends_on`**
   The bundle lists both as "nothing inside the package," yet they are presented as separate concepts with distinct semantics (`allowed` is what the module *may* import; `depends_on` is what it *will* import). This creates ambiguity about whether importing from a sibling module (e.g., another unit in the same package) is forbidden by policy or merely unused. The module sidesteps this entirely by importing only `math`, a standard-library name, so neither field applies.

2. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
   This convention says *no* floating-point arithmetic, yet computing the sieve upper bound via `p_k < k(ln k + ln ln k)` requires evaluating `math.log`, which returns a `float`. The module uses floating-point for the bound calculation (`log_k = math.log(n)`, then `int(n * (log_k + math.log(log_k))) + 2`) and then converts back to `int` via truncation. This is floating-point arithmetic in service of an integer-only function.

3. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle declares the algorithm as open, but does not state any performance requirement beyond "fast." It is silent on whether the sieve must be incremental (reuse a previous sieve for successive calls), cached across calls, or freshly constructed each time. The module builds a fresh `bytearray` sieve on every invocation of `nth_prime`, discarding it after returning. There is no caching or state.

4. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle leaves this open but also says the module has "one public function without state." It is ambiguous whether a private helper *function* (e.g., `_is_prime` or `_sieve`) would be expected, or whether all logic should live inside `nth_prime`. The module inlines everything into `nth_prime`, choosing no helpers.

5. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle marks this open but gives no template or style guide for error messages (e.g., do they include the offending value? the type name?). The module uses f-strings that embed both the expected constraint and the actual bad value (`f"n must be an int, got {type(n).__name__!r}"`, `f"n must be at least 1, got {n}"`).

6. **Bundle section: Intent PRI-3 / Architecture — bool rejection**
   The intent says a `bool` raises `TypeError`. Python's `isinstance(True, int)` returns `True`, so the natural guard (`isinstance(n, int)`) would accept booleans. The bundle does not prescribe *how* to reject bools specifically; it only states that they must be rejected. The module uses `type(n) is not int`, which rejects both `bool` and any subclass of `int`. This is a blunt instrument: it also rejects legitimate `int` subclasses (e.g., from third-party libraries), but the bundle's tests never exercise that case.

7. **Bundle section: Intent PRI-3 — "a float with an integral value such as 3.0"**
   The intent explicitly mentions rejecting `float`, but only in the prose reason; it does not appear in the public contract's Raises section (which says only "If `n` is not an `int`, or is a `bool`"). A reader might wonder whether floats should be coerced silently rather than rejected. The module rejects them via the same `type(n) is not int` guard.

8. **Bundle section: Public contract — Examples block**
   The public contract shows the Examples block as:
   ```python
   print([nth_prime(n) for n in range(1, 11)])
   ```
   with no expected output line. The module's docstring adds `# [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]` as a comment after the print call. This is an embellishment not present in the contract template.

9. **Bundle section: Intent PRI-1 — upper bound for large `n`**
   The bundle requires `nth_prime(1000) == 7919` but says nothing about the maximum supported `n`. For very large `n`, the floating-point computation of `math.log(n)` and `math.log(math.log(n))` can lose precision or even fail (e.g., if `n = 1`, `math.log(1) = 0.0` and `math.log(0.0)` raises). The module handles small `n` with a hard-coded `limit = 15` for `n <= 5`, but does not address the case where `math.log(math.log(n))` could be problematic for intermediate values of `n`.

10. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant is about correctness of the sieve bound, but the bundle gives no guidance on what to do if the computed upper bound turns out to be too small (i.e., fewer than `n` primes are found in `[0, limit]`). The module raises a bare `RuntimeError` with a message noting it "should be unreachable." This is an internal error that leaks implementation details to the caller; the bundle does not specify whether such a scenario should raise, retry, or simply never occur.

11. **Bundle section: Architecture — "Python >= 3.13"**
    The bundle specifies Python ≥ 3.13 but gives no rationale for why this version is required (e.g., specific syntax, standard-library additions). The module uses only features available since Python 3.0 (`type()`, `bytearray`, `range`, f-strings), so the version requirement has no visible effect on the implementation.

12. **Bundle section: Consumers — `scripts/table.py` and `README.md`**
    These are listed as consumers that "must keep working," but their content is not provided (only described). The module cannot verify compatibility beyond matching the public signature, so it has no way to check whether, e.g., `table.py` passes a bool or relies on error message wording.

13. **Bundle section: Architecture — import of `math`**
    The bundle says "import nothing outside `depends_on`" and lists `depends_on` as empty (nothing inside the package). It is ambiguous whether this means *no imports at all*, or merely no intra-package imports. Standard-library imports like `math` are arguably not "inside the package," but the wording of `depends_on` could be read either way. The module imports `math` locally (inside the function body rather than at module level), which is a stylistic choice with no bundle mandate.

14. **Bundle section: Intent PRI-3 — error for non-int types**
    The durable test parametrizes over `[1.0, 2.5, "3", None, [1]]`, all of which must raise `TypeError`. But the module's guard (`type(n) is not int`) would also reject a valid integer-like object from any custom class implementing `__index__` or inheriting from `int`. The bundle does not address whether such objects should be accepted.

15. **Bundle section: Public contract — docstring format**
    The convention says "Google-style docstring with a live `{python}` Examples block." The module's docstring matches the contract template verbatim (including the import path `from mathregen.primes import nth_prime`). It is ambiguous whether the "live" in the Examples block means it must actually execute during test/doc builds, or merely that it should be syntactically valid Python.

16. **Bundle section: Intent PRI-2 — sieve correctness for edge cases**
    The invariant says every result is prime and no prime is skipped, but gives no specification for what happens at the boundary of the sieve (e.g., if `limit` equals exactly a prime number). The module's inner loop uses `range(start, limit + 1, i)` which includes `limit`, so this edge case is handled, but only by accident of the implementation rather than by any bundle mandate.

17. **Bundle section: Architecture — "one module per function"**
    This convention implies each public function gets its own file. It is silent on whether a future second function (e.g., `is_prime`) would share infrastructure or duplicate it. The module has no mechanism for sharing, consistent with this convention, but the convention itself raises questions about scalability that the bundle does not address.
