# Ambiguities, silences, and contradictions in the regeneration bundle

Below is every place where the bundle left a decision open, said nothing at all, or pulled in two directions. For each I state what the module chose.

---

1. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle explicitly leaves the primality-testing strategy unspecified (trial division vs. sieve, iteration vs. fast doubling). The module chooses **6*k ± 1 trial division** with an early-exit on factors of 2 and 3, which is simple, exact, and has no auxiliary data structures.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle says nothing about whether the module may define private helpers or what they should be called. The module introduces one helper named `_is_prime(n)`. A regeneration could have inlined the test, used a different name (`_prime?`, `_trial_division?`), or added more helpers (e.g., a sieve).

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle leaves error-message text open. The module chooses f-strings such as `"n must be an int, not {type(n).__name__}"` and `"n must be at least 1, got {n}"`. Any other reasonable wording would satisfy the contract.

4. **Bundle section: Architecture — "convention: one module per function"**
   This convention says each public function gets its own module, implying that private helpers should live in separate modules too (or at least that the architecture is designed for one-function-per-module granularity). The bundle does not say where a helper like `_is_prime` belongs. The module places it in the same file (`primes.py`) as `nth_prime`, which contradicts a strict reading of "one module per function" but is pragmatic.

---

5. **Bundle section: Architecture — "allowed, what primes may import: nothing inside the package"**
   This states that `primes` may not import anything from within the package (e.g., no importing from `mathregen.fibonacci`). However, it does not say whether `primes` *must* have zero imports at all. The module happens to use only builtins and therefore imports nothing, but a different regeneration could legitimately import `itertools`, `functools`, or `sys` without violating the stated rule.

---

6. **Bundle section: Architecture — "convention: Python >= 3.13"**
   This pins the minimum Python version to 3.13, which provides access to modern features (e.g., `type` statement for runtime type aliases, improved error messages). The bundle does not say *which* 3.13+ features are expected or encouraged. The module uses no version-specific features; it would work on earlier Python versions too.

---

7. **Bundle section: Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function"**
   The bundle says the Examples block should be "live," but does not define what "live" means in this context (executed by Sphinx? by quarto? by pytest?). The module copies the example verbatim from the Public Contract section, so this ambiguity is inherited rather than resolved.

---8. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
   This convention governs both `fibonacci` and `nth_prime`. For `nth_prime`, the constraint is easy to satisfy since all inputs/outputs are indices and primes (both integers). However, a trial-division implementation *could* use `math.sqrt(n)` or `n ** 0.5` as an optimization for the loop bound; doing so would introduce floating-point arithmetic. The module avoids this by using integer comparison (`i * i <= n`) instead of computing a square root, but the bundle never explicitly forbids that particular substitution — it only states the convention at a high level.

---

9. **Bundle section: Intent PRI-3 and Public Contract — bool handling**
   PRI-3 says `bool` must raise `TypeError`. The Public Contract docstring says "If `n` is not an `int`, or is a `bool`." Since `isinstance(True, int)` returns `True` in Python, the module must check for `bool` *before* checking for `int`. The bundle does not discuss this ordering subtlety; it simply states that both should raise. The module handles it by testing `isinstance(n, bool)` first and then `not isinstance(n, int)`, which is correct but is a non-obvious implementation detail the bundle leaves to the writer.

---

10. **Bundle section: Intent PRI-3 — float with integral value**
    PRI-3 says "a `float` with an integral value such as `3.0`" must raise `TypeError`. The module's check (`not isinstance(n, int)`) catches all floats regardless of whether they are integral. The bundle does not say *how* to distinguish; it just lists the requirement. A regeneration that tried to be clever (e.g., accepting `float('inf')` or using `n.is_integer()`) could behave differently but would still satisfy PRI-3 for the tested cases.

---

11. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant is about the *sequence* of results, not about a single call. It constrains `nth_prime` to be correct for all tested indices simultaneously. The module satisfies this by iterating candidates from 2 upward and counting primes, which naturally produces consecutive primes. But the bundle does not say whether `nth_prime` must maintain state between calls (e.g., caching previous results). The module chooses **no state** — each call starts fresh from candidate = 2 — which matches the Purpose section ("one public function without state") but means large indices are recomputed every time.

---

12. **Bundle section: Durable evaluations — `has_divisor` helper in test file**
    The test helper `has_divisor(k)` iterates from 2 to k-1, which is O(k) per call and will be extremely slow for large primes. This is a property of the *test*, not the module, but it implicitly constrains how large the test expects `nth_prime` to go (the largest tested index is 1000, giving nth_prime(1000) = 7919). The bundle does not state any performance bound or maximum expected index. The module makes no attempt to optimize for very large indices; it uses a simple linear scan of candidates.

---

13. **Bundle section: Public Contract — the `...` body**
    The Public Contract shows the function body as `...` (Ellipsis). This is standard Python for "body omitted," but the bundle does not say whether the module should literally contain `...` or a real implementation. Obviously a real implementation is needed, but the contract's presentation could confuse a regeneration that treats it as literal code.

---

14. **Bundle section: Purpose — "Pace: fast"**
    The word "fast" appears with no quantitative definition. It likely refers to development pace (the team wants this unit done quickly), not runtime performance of the algorithm. The module interprets it as a reason to keep the implementation simple rather than optimizing for speed, but a regeneration could have read "fast" as a runtime-performance requirement and chosen a sieve-based approach instead.

---

15. **Bundle section: Consumers — `src/mathregen/__init__.py` re-exports nth_prime**
    The bundle says the package `__init__.py` re-exports `nth_prime`, but does not specify whether this module (`primes.py`) should define an `__all__` list or any other export mechanism. The module defines no `__all__`; it relies on the consumer's `__init__.py` to import by name. A regeneration could have added `__all__ = ["nth_prime"]` without violating anything in the bundle.

---

16. **Bundle section: Intent PRI-3 — "An index below 1 raises ValueError"**
    The bundle says indices "below 1" raise `ValueError`. It does not say what happens for very large indices (e.g., `nth_prime(10**9)`). The module will simply loop until it finds the prime, which could take an arbitrarily long time. No upper-bound check is performed or mentioned anywhere in the bundle.

---

17. **Bundle section: Architecture — "depends_on, what this unit may import: nothing inside the package"**
    This line is identical to the `allowed` line above it. Both say "nothing inside the package." The bundle uses two separate bullet points for what appears to be the same constraint, which could suggest that `allowed` and `depends_on` are meant to convey different information (e.g., one about intra-package imports and one about external dependencies). Since both say the same thing, the distinction is unclear. The module treats them as redundant.

---

18. **Bundle section: Provenance — "integers-only" decision mentions `fibonacci`**
    The provenance entry discusses decisions made for `fibonacci` alongside `nth_prime`. It references `src/mathregen/fibonacci.py` as evidence, but this module has no access to that file and the bundle does not reproduce its interface. This is irrelevant context that could mislead a regeneration into thinking it needs to coordinate with fibonacci's implementation (e.g., sharing a primality helper). The module ignores all cross-function references.

---

19. **Bundle section: Public Contract — docstring wording**
    The Public Contract provides an exact docstring for `nth_prime`, including the Examples block. It is not stated whether this docstring must be reproduced *verbatim* or may be paraphrased. The module reproduces it verbatim, but a regeneration could have changed the wording while preserving the semantics.

---

20. **Bundle section: Durable evaluations — test parametrization of non-int types**
    The test `test_an_index_that_is_not_an_int_raises_type_error` is parametrized with `[1.0, 2.5, "3", None, [1]]`. This tests five specific non-int types. The bundle does not say whether the module should handle *all* possible non-int types or only these. The module's `isinstance` check handles all of them generically, but a regeneration that used duck-typing (e.g., trying `n < 1` and catching exceptions) might behave differently for exotic types like complex numbers or custom objects.

---

21. **Bundle section: Architecture — "convention: the package __init__ re-exports the public names"**
    This convention implies that there is a `__init__.py` in the package, but the bundle does not provide its contents. The module (`primes.py`) is written as if it exists inside the `mathregen` package, but no directory structure or `__init__.py` is created by this regeneration. The choice is to write only `primes.py` and assume the rest of the packaging infrastructure already exists.

---

22. **Bundle section: Intent PRI-1 — specific known values**
    PRI-1 states that `nth_prime(1000) == 7919`. This is a mathematical fact, not an ambiguity per se, but it implicitly sets an expectation that the implementation must be correct at least up to this index. The bundle does not say whether correctness beyond this point (e.g., for very large indices where Python's arbitrary-precision integers interact with algorithmic complexity) matters. The module makes no special accommodations for large indices.
