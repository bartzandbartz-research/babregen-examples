# Ambiguities, Silences, and Contradictions in the Bundle

---

1. **Bundle: Architecture — "one module per function" vs. module content.**
   The bundle states the convention *"one module per function; the package `__init__` re-exports the public names."* This implies `primes.py` should contain only the single public function `nth_prime`. However, the implementation contains two additional private functions (`_is_prime`, `_nth_prime_sieve`) that embody independent algorithms (trial division vs. sieve). The module makes no attempt to enforce one-module-per-function at the private level; it co-locates all helpers in `primes.py` and treats them as implementation details rather than separate modules.

2. **Bundle: Architecture — "open choice: the algorithm."**
   The bundle leaves the primality-testing algorithm open ("iteration or fast doubling; trial division or a sieve"). It is also silent on which *search strategy* to use for finding the n-th prime (incremental testing vs. sieving). The module uses two strategies depending on `n`: a full sieve of Eratosthenes for `n ≤ 10⁶`, and incremental trial division for larger `n`. Neither strategy is mandated by the bundle; both are the module's choice.

3. **Bundle: Architecture — "open choice: private helpers and their names."**
   The bundle does not prescribe any private helper functions or their names. The module introduces `_is_prime` (trial-division primality test) and `_nth_prime_sieve` (sieve-based n-th-prime search). These names and the decision to have exactly two helpers are entirely the module's choice.

4. **Bundle: Architecture — "open choice: the wording of error messages."**
   The bundle does not specify any error message strings. The module writes its own: `"n must be an int, not bool (got {n!r})"`, `"n must be an int, got {type(n).__name__}"`, `"n must be >= 1, got {n}"`, and a `RuntimeError` with `"sieve limit too small"` for the unreachable case. All wording is chosen by the module.

5. **Bundle: Architecture — "no floating-point arithmetic" vs. the natural log upper bound.**
   The bundle states as a convention that arguments and results are Python ints with *"no floating-point arithmetic."* However, computing an upper bound on the n-th prime naturally involves `ln(n)` and `ln(ln(n))`, which require floating point. The module avoids all floating point by using `n.bit_length()` (an integer) as a proxy for logarithmic growth, substituting `2 * n * (bit_length + 4)` for the analytic bound. This substitution is an interpretive choice to satisfy the no-float constraint while still bounding the sieve limit.

6. **Bundle: Public contract — example block has no expected output.**
   The public-contract docstring shows a live `{python}` example that prints `[nth_prime(n) for n in range(1, 11)]` but does not include the expected output line (no `# [2, 3, ...]` comment). The module adds the expected-output comment (`# [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]`) to make the example self-documenting. This is an addition beyond what the bundle prescribes.

7. **Bundle: Public contract — return type annotation says `int`, docstring `Returns:` section also says `int`.**
   The public-contract signature annotates the return as `-> int` and the Returns section says "int: The n-th prime number." This is consistent but slightly unusual in that the type annotation already communicates this. The module preserves both verbatim. No real ambiguity, but worth noting that a reader might wonder whether a more specific type alias was intended.

8. **Bundle: Intent PRI-3 — `bool` rejection mechanism unspecified.**
   PRI-3 states that an index that is not an `int` raises `TypeError`, "this includes `bool`." The bundle does not specify *how* to reject `bool`. Since `isinstance(True, int)` returns `True` in Python (because `bool` subclasses `int`), the module uses strict identity checks: `type(n) is bool` followed by `type(n) is not int`. This rejects all non-exact-`int` types including any hypothetical `int` subclass. The bundle does not mandate this approach; it only mandates that `bool` raises `TypeError`.

9. **Bundle: Intent PRI-3 — upper bound on `n` unspecified.**
   PRI-3 says an index below 1 raises `ValueError`, but places no upper limit on `n`. The module silently introduces a performance threshold at `n = 10⁶`: below it, the sieve path is used; above it, incremental trial division. This split point and its rationale are entirely the module's choice.

10. **Bundle: Intent PRI-2 — "no prime lies between `nth_prime(n)` and `nth_prime(n+1)`."**
    This invariant is trivially true for any correct enumeration of primes in order, but the bundle frames it as a non-trivial property that an implementation could violate (e.g., by skipping primes). The module satisfies this implicitly through both code paths. No explicit design decision was needed; the invariant follows from correctness of `_is_prime` and the counting loop / sieve scan.

11. **Bundle: Architecture — `allowed` vs. `depends_on`.**
    The bundle lists two separate fields: `allowed` (what `primes` may import) says "nothing inside the package," and `depends_on` says the same thing for imports outside the package ("nothing inside the package"). Neither field explicitly states whether *standard-library* imports are permitted. The module imports nothing at all, so this ambiguity is moot in practice.

12. **Bundle: Architecture — convention "Python >= 3.13."**
    The bundle specifies Python ≥ 3.13 but does not leverage any 3.13-specific features (e.g., no use of `type statement`, pattern matching enhancements, or new stdlib additions). The module uses only features available since well before 3.13 (`int.bit_length()`, `bytearray`, type hints). The bundle is silent on whether modern syntax should be preferred.

13. **Bundle: Intent PRI-2 — "every result is a prime."**
    This invariant requires that the function never returns a composite number. For the sieve path, correctness depends on the upper bound being large enough to contain at least `n` primes up to `limit`. The module computes `limit = 2 * n * (bl + 4)` where `bl = max(2, n.bit_length())`. This formula is not derived from any theorem stated in the bundle; it is a heuristic chosen by the module. If the bound were too small for some large `n`, the function would raise `RuntimeError` rather than returning a wrong answer — but the threshold at which this could happen is unspecified and untested beyond the durable evaluations.

14. **Bundle: Architecture — "open choice" on whether to use `_is_prime` as a standalone helper or inline it.**
    The bundle does not prescribe any decomposition. The module chooses to expose `_is_prime` as a named private function used only in the incremental-trial-division path (for `n > 10⁶`). The sieve path does not call `_is_prime`; it uses its own logic. This asymmetry is a design choice: the two code paths use fundamentally different primality strategies and share no code.

15. **Bundle: Public contract — docstring says "Raises: TypeError" but PRI-3 also mentions `float` with integral value.**
    The Raises section in the public contract says "If `n` is not an `int`, or is a `bool`." It does not separately mention `float`. Since `float` is indeed "not an `int`," this is technically covered, but a reader might expect an explicit mention. The module's implementation rejects floats via `type(n) is not int`, which covers them, but the docstring wording could be more precise.

16. **Bundle: Durable evaluations — test for very large `n` absent.**
    The durable tests check up to `nth_prime(1000)` (= 7919). They do not exercise the incremental-trial-division path (which activates at `n > 10⁶`). The module includes this code path but it is untested by the bundle's evaluations. Whether this path should exist at all, or whether a better strategy exists for large `n`, is left to the implementor with no guidance.

17. **Bundle: Architecture — "the package `__init__` re-exports the public names."**
    The bundle states that `__init__.py` re-exports `nth_prime`. This implies the module should be importable as both `mathregen.primes.nth_prime` and `mathregen.nth_prime`. The example in the docstring uses `from mathregen.primes import nth_prime`, which is the direct-module path. No ambiguity here, but it constrains the package layout outside this file.

18. **Bundle: Intent PRI-1 — "no prime is skipped."**
    This invariant is stated as a property of the sequence but is not directly testable for arbitrary `n` without an independent reference. The durable evaluation `test_every_result_is_prime_and_no_prime_is_skipped` tests it only up to `nth_prime(79)`. For large `n`, correctness relies on the algorithm being right, not on a test oracle.

19. **Bundle: Architecture — "convention: Google-style docstring."**
    The bundle specifies Google-style docstrings with live example blocks for every *public* function. There is only one public function (`nth_prime`). The private helpers have brief docstrings that follow the Args/Returns pattern but lack `Examples` blocks, which is consistent with the convention applying to "every public function" only. No contradiction, but the boundary between "public" and "private" (leading underscore) is an implicit Python convention not restated in the bundle.

20. **Bundle: Intent PRI-3 — rejection of `bool` vs. acceptance of `int` subclass.**
    The bundle says to reject `bool` with `TypeError`. It does not say whether other hypothetical `int` subclasses (e.g., from a library) should be accepted or rejected. The module uses `type(n) is not int`, which rejects *all* subclasses of `int`, including any third-party integer-like types. This is stricter than necessary if only `bool` needed rejection; using `isinstance(n, bool)` for the bool check and `isinstance(n, int)` for the general check would accept other `int` subclasses. The module's choice to use strict identity checks is more conservative than the bundle requires.
