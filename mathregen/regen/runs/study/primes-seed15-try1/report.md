# Ambiguity, silence, and contradiction audit for `primes.py`

---

1. **Bundle §Architecture — "one module per function" vs. private helper**
   The convention says *"one module per function"*, yet the bundle also lists *"open choice: private helpers and their names."* These two statements pull in opposite directions: a strict reading of the convention forbids any second top-level callable, while the open-choice clause explicitly anticipates one. The module adds `_is_prime` as a module-level private function, resolving the tension by treating the open-choice clause as permission to override the convention when performance or clarity demands it.

2. **Bundle §Architecture — "import nothing inside the package" contradicts the consumer `__init__.py`**
   Both `allowed` and `depends_on` say *"nothing inside the package"*, meaning `primes.py` must not import from any sibling module. Yet the Consumers section lists `src/mathregen/__init__.py` as re-exporting `nth_prime`, implying that `__init__.py` *does* import from `mathregen.primes`. The constraint is one-directional (the child cannot reach sideways), which the module honours by importing nothing at all, but the bundle never states this asymmetry explicitly.

3. **Bundle §Architecture — "fast doubling" as an algorithm option**
   The open choice lists *"iteration or fast doubling"* as possible algorithms. Fast doubling is a technique specific to computing Fibonacci numbers (via matrix exponentiation); it has no natural meaning for prime enumeration. This looks like a copy-paste artefact from the `fibonacci` unit's bundle. The module ignores the suggestion and uses trial division with 6*k ± 1 wheel factorisation, which is reasonable but was not what the open choice seemed to recommend.

4. **Bundle §Intent PRI-3 — "a `float` with an integral value such as `3.0`" raises TypeError**
   The intent explicitly requires that a float whose value happens to be integral (e.g., `3.0`) must raise `TypeError`. A natural implementation would write `if not isinstance(n, int)`, which in Python 3 already rejects every non-`int` type including all floats, but the module adds an explicit `isinstance(n, bool)` check *before* the general `isinstance(n, int)` check. This two-step guard is redundant (a single `not isinstance(n, int)` suffices because `bool` is a subclass of `int`, and `isinstance(3.0, int)` is already `False`). The bundle does not explain *why* bool needs separate treatment or whether the author intended it to produce a different error message; the module uses an identical message for both cases.

5. **Bundle §Public contract — Examples block has no expected output**
   The contract's docstring example ends with:
   ```python
   print([nth_prime(n) for n in range(1, 11)])
   ```
   but shows no comment or assertion indicating the expected result. The module adds `# [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]` as an inline comment. This is a deviation from the contract's docstring: if the contract docstring were treated as canonical (e.g., for doctest or literal-include purposes), the added comment could cause a mismatch.

6. **Bundle §Public contract — `Raises:` section omits the bool-specific rationale**
   The contract's `Raises` section says *"TypeError: If `n` is not an `int`, or is a `bool`"*, but PRI-3 explains that `bool` must be rejected because Python silently accepts it where `int` is expected. The docstring gives no hint of *why* bool is called out separately; the module reproduces the contract wording verbatim, so this rationale is invisible to callers reading only the docstring.

7. **Bundle §Architecture — "Python >= 3.13" vs. absence of runtime version guard**
   The bundle states Python ≥ 3.13 as a convention but provides no guidance on whether the module should enforce it at import time (e.g., via `sys.version_info` or a `requires-python` check). The module adds no such guard, relying entirely on external packaging metadata to enforce the constraint.

8. **Bundle §Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
   This invariant is stated as a property of the function's output but gives no guidance on whether it should hold for arbitrarily large `n` or only within tested ranges. The module uses an unbounded trial-division search with no upper-bound estimate, so correctness is guaranteed for any `n` representable in memory—but performance degrades without bound and no maximum index is documented or enforced.

9. **Bundle §Intent PRI-1 — "nth_prime(1000) == 7919" as an invariant vs. open upper bound**
   The intent pins a specific value at `n = 1000` but says nothing about whether the function should handle indices beyond that (e.g., `n = 10⁶`). The module imposes no limit, which is correct in principle, but the bundle's silence on maximum supported index means callers have no documented performance expectation for large inputs.

10. **Bundle §Architecture — "open choice: the wording of error messages"**
    The bundle explicitly marks error message wording as an open choice but provides no style guide or examples of acceptable phrasing (e.g., should messages include the offending value? use backtick quoting? follow a template?). The module uses f-strings that embed `type(n).__name__` and the actual value of `n`, which is informative but not necessarily consistent with whatever house style other modules in the package adopt.

11. **Bundle §Consumers — "scripts/table.py prints the first values"**
    The Consumers section lists a script that presumably calls `nth_prime` for several indices, but the bundle never states how many or up to what index. If the script requests an extremely large index, the module's O(√p) per-candidate trial division could be unacceptably slow; no performance contract exists in either direction.

12. **Bundle §Public contract — return type annotation vs. runtime enforcement**
    The signature is `def nth_prime(n: int) -> int`, but Python type annotations are not enforced at runtime. The module enforces the input type at runtime (raising `TypeError` for non-`int`) but never validates the *return* type, which is fine in practice because `_is_prime` always returns a `bool` and the function always returns an `int`. However, the bundle does not state whether output validation is expected.

13. **Bundle §Intent PRI-3 — bool rejection rationale vs. Python semantics**
    The intent says *"Python accepts a `bool` wherever an `int` is expected unless the function refuses it."* This is correct: `isinstance(True, int)` returns `True`. But the bundle does not clarify whether `bool` should raise `TypeError` with a distinct message (e.g., mentioning that bools are excluded) or the same generic message. The module uses an identical error-message template for both cases, which may confuse callers who pass `True` and expect a more specific diagnostic.

14. **Bundle §Durable evaluations — `test_an_index_that_is_not_an_int_raises_type_error` parametrizes with `[1.0, 2.5, "3", None, [1]]`**
    The test includes `1.0` (a float) and `"3"` (a string), but does not include other numeric types that could appear in Python 3.13+ (e.g., `complex`, `Fraction`, `Decimal`). The bundle's intent says "an index that is not an int raises TypeError" without enumerating every possible non-int type, leaving the boundary of the contract defined only by what the test happens to cover.

15. **Bundle §Architecture — convention: "the package \_\_init\_\_ re-exports the public names"**
    The bundle says the `__init__.py` re-exports public names, but the module's docstring example uses `from mathregen.primes import nth_prime` (direct module import) rather than `from mathregen import nth_prime`. This is not a contradiction—both paths should work—but the bundle never states whether the direct-module path is part of the contract or an implementation detail that could change.

16. **Bundle §Purpose — "The module is one public function without state"**
    The purpose says the module contains *one* public function, but does not say whether private functions are counted toward this statement. If "one" is a hard architectural constraint (e.g., enforced by a linting rule), then `_is_prime` as a second top-level callable violates it; if "one" refers only to the public API surface, the module complies. The bundle's open-choice clause ("private helpers and their names") suggests the latter reading, but this is never stated unambiguously.

17. **Bundle §Intent PRI-2 — "Every result is a prime" implies correctness of the primality test**
    The invariant says every returned value must be prime, but gives no specification for how primality should be determined or tested beyond the durable evaluations. The module's `_is_prime` uses trial division up to √candidate with 6*k ± 1 wheel factorisation. For very large candidates (beyond what Python can handle efficiently), this approach is exponential in the number of digits; no alternative (e.g., Miller–Rabin) is suggested or ruled out by the bundle.

18. **Bundle §Public contract — module docstring "Prime numbers."**
    The contract shows `"""Prime numbers."""` as the module-level docstring. This is a bare sentence with no indication of whether it should be expanded (e.g., to include the OEIS reference, the indexing convention, or usage notes). The module reproduces it verbatim, which is correct per the contract but may leave users without context if they read only `help(mathregen.primes)`.

19. **Bundle §Architecture — "convention: Google-style docstring with a live ```{python} Examples block"**
    The word *"live"* implies the example should be executable (e.g., via `pytest --doctest-modules` or Sphinx's `literalinclude`). The module adds an expected-output comment (`# [2, 3, ...]`) that was absent from the contract. If a doctest runner parses this block, the presence or absence of the comment matters; if it is rendered by Quarto/Jupyter as indicated by the `{python}` syntax, the comment may or may not appear depending on the renderer configuration. The bundle does not specify which tooling consumes these blocks.

20. **Bundle §Intent PRI-1 — "An implementation that follows the habit is off by one index for every caller"**
    This reason statement warns against a common off-by-one error but gives no guidance on whether the function should accept `n = 0` and raise, or silently shift the convention. The module raises `ValueError` for `n < 1`, which matches PRI-3's requirement, but the bundle never explicitly says "the function must reject zero" — it only implies it through the combination of PRI-1 (count from 1) and PRI-3 (index below 1 raises ValueError).
