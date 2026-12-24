# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Bundle section: Public contract — covariance formula vs. implementation**
   The docstring formula writes `(1 - c1a - p.cmu) * C + … + p.cmu * sum(…) / s**2`, which reads as if only the rank-μ term is divided by `s²`. The module's first (dead-code) covariance block computes the rank-one part without dividing it, and its comment says "then the whole matrix is divided by sigma\*\*2". The second live block does divide both parts. The two blocks are mathematically equivalent but the dead code reveals a false reading of the formula that was never cleaned up.

---

2. **Bundle section: Public contract — `tell` covariance computation**
   The module contains two complete, sequential attempts to build the final covariance matrix. The first attempt produces a list whose every element is `0.0` (because of an `if False else 0.0` guard) and then immediately discards it by reassigning `covariance = []`. This dead code was never removed; it obscures the actual computation and adds ~25 lines that serve no purpose.

---

3. **Bundle section: Public contract — `tell` covariance formula, ambiguity of `/ s**2`**
   The docstring writes `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. It is ambiguous whether `/ s**2` applies only to the rank-μ term or to the entire right-hand side. The module's live code divides both the rank-one and the rank-μ terms by `s²`, which matches purecma but requires reading between the lines of the formula.

---

4. **Bundle section: Intent UPD-5 — "every field … equals the state of purecma within 1e-9"**
   The invariant says *every* field, but the evaluation `test_several_steps_reach_the_reference_state` checks mean, sigma, path_sigma, path_c and covariance but never asserts that `state.covariance == reference["covariance"]` as a tuple-of-tuples identity. It compares element-wise with `isclose`. The invariant's wording overstates what is actually verified.

---

5. **Bundle section: Public contract — hsig threshold**
   The docstring says hsig is 1 if the expression "is smaller than" `2 + 4/(N+1)`. The module uses strict `<`. If the value were exactly equal to the threshold, the bundle does not say which side wins. The evaluation never hits this boundary, so it is untested.

---

6. **Bundle section: Public contract — hsig denominator**
   The formula for hsig has `1 - (1 - p.cs)**(2 * evaluations / p.popsize)` in the denominator. On the very first call `evaluations = 0 + popsize`, so the exponent is exactly 2 and the denominator is positive. But nothing in the bundle says what happens if someone calls `tell` with a state whose `evaluations` field was set to 0 by hand (e.g., in a test that builds a State directly), making the exponent 0 and the denominator zero. The module guards against this (`if expected_length > 0: … else: hsig = 0.0`) but the bundle is silent about whether such a guard is required or whether it should be an error.

---

7. **Bundle section: Public contract — `tell` docstring formula for path_sigma**
   The formula writes `(1 - p.cs) * path_sigma + sqrt(…) / s * z`. The module computes the factor as `math.sqrt(cs * (2 - cs) * mueff) / sigma`, which matches. But the bundle's formula is ambiguous about operator precedence: is it `sqrt(…) / s` or `sqrt(… / s)`? The correct reading requires knowing CMA-ES; the module assumes the former.

---8. **Bundle section: Public contract — `tell` docstring formula for path_c**
   Same precedence ambiguity as item 7, but additionally the formula writes `hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s * y`. The module computes the factor as a single division then multiplies by each coordinate of `y`, which is correct but relies on the reader interpreting `/ s` as applying only to the square root, not to the whole product.

---

9. **Bundle section: Public contract — `tell` docstring formula for sigma**
   The formula writes `s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))`. It is ambiguous whether the outer `min(1, …)` clamps to 1 or to some other value. The module uses `min(1.0, …)` which matches purecma but the bundle does not state the bound explicitly in prose—only in the formula where it could be misread as a cap on the exponent argument rather than on the whole expression inside `exp`.

---

10. **Bundle section: Public contract — `tell` docstring formula for covariance**
    The term `(1 - c1a - p.cmu) * C` uses `c1a` without specifying whether it is defined in this step or carried from a previous one. The module defines it locally as `p.c1 * (1 - (1 - hsig) * p.cc * (2 - p.cc))`, which matches purecma, but the bundle's formula section does not make clear that `c1a` is computed fresh each step rather than being a field of `State`.

---

11. **Bundle section: Public contract — `tell` docstring formula for covariance**
    The term says `d_k` is "the solution of rank k minus m". It does not say whether `m` here is the *old* mean or the *new* mean (which was just computed). The module uses the old mean (`state.mean`). If one read `m` as the new mean, the rank-μ term would be wrong.

---

12. **Bundle section: Architecture — "open choice: loops, comprehensions or helper functions"**
    The bundle explicitly marks this as open but does not constrain it. The module uses a mix of list comprehensions and explicit nested `for` loops for the rank-μ outer product. There is no guidance on whether the result should be numerically identical regardless of summation order; the floats-with-tolerance decision covers this, but the code's structure could affect reproducibility at the last-digit level.

---

13. **Bundle section: Architecture — "open choice: private helpers and their names"**
    The module defines one private helper `_inverse_sqrt`. The bundle says these are an open choice but does not specify whether such a helper should validate its inputs or assume they are correct. The module adds validation (`if len(eigenvalues) != n or any(value <= 0 …)`), which is extra defensive code the bundle neither requires nor forbids.

---

14. **Bundle section: Architecture — "open choice: the method of the eigendecomposition"**
    The bundle says this is open but then the follows-purecma decision says to use Jacobi rotations instead of purecma's tridiagonal method. This is stated in the provenance, not in the architecture section where it appears as an "open choice." A reader consulting only the architecture section would think the eigendecomposition method is still undecided.

---

15. **Bundle section: Public contract — `tell` Raises section**
    The docstring says ValueError is raised if "the length of a solution does not fit parameters." But in practice this check is delegated entirely to `new_mean`, which raises its own ValueError. If `new_mean` were changed to accept ragged input, the error would surface differently. The bundle does not specify whether `tell` should validate individual solution lengths itself or rely on `new_mean`.

---

16. **Bundle section: Durable evaluations — test_parameters_or_points_that_do_not_fit_the_state_raise_value_error**
    The last case passes solutions whose inner length (1) differs from the dimension (2). This error is caught by `new_mean`, not by any check in `tell` itself. If `new_mean`'s validation were removed or changed, this test would break. The bundle's architecture section says "a function that combines sequences raises ValueError when their lengths do not fit," implying each unit should check independently, but the module relies on a downstream check for solution-length errors.

---

17. **Bundle section: Public contract — `tell` docstring formula for covariance**
    The rank-one term is written as `p.c1 * path_c * path_c^T`, using `c1` rather than `c1a`. But the decay factor uses `c1a`. This means the effective rank-one contribution to C is `c1` while the residual of the old C is `(1 - c1a - cmu)`. The module faithfully reproduces this asymmetry, but it looks like a typo in the formula (should the rank-one term also use `c1a`?). In purecma's source the rank-one update does indeed use `c1`, not `c1a`, so the formula is correct—but the bundle never explains why two different symbols appear.

---

18. **Bundle section: Architecture — "convention: numbers are Python floats"**
    The module converts inputs with `float(value)` in several places (e.g., `tuple(float(value) for value in start)`). But it does not convert the eigenvalues or basis returned by `eigh` to float, nor the values produced by `dot`. If those functions return ints for integer inputs, the convention is violated. The bundle's floats-with-tolerance decision assumes IEEE 754 doubles but says nothing about when conversion should happen.

---

19. **Bundle section: Public contract — `tell` docstring**
    The formula says `y = mean - m`. The module computes this as `minus(mean, list(old_mean))`, where `mean` is the new mean returned by `new_mean`. This matches. But the variable name `old_mean` for `state.mean` could confuse a reader: in step 2 of the formula, `m` is described as "the old mean" but the module names it `old_mean` while naming the *result* just `mean`, which shadows the concept.

---

20. **Bundle section: Public contract — `tell` docstring**
    The formula for step 7 (sigma update) says `sum(path_sigma**2)` where path_sigma is the *new* path. The module computes `length = sum(value * value for value in path_sigma)` using the newly computed list, which is correct. But the bundle does not explicitly state that all seven formulas use values from the current step (post-update) rather than from the previous step. A reader could reasonably wonder whether the sigma update uses the old or new path.

---

21. **Bundle section: Architecture — "convention: a function returns new lists or tuples and changes no argument"**
    The module's `_inverse_sqrt` takes `Sequence[float]` arguments but indexes them with `[i][k]`, which works for any sequence-of-sequences. However, it then calls `dot(basis, scaled)`. If `basis` is a list of lists (as returned by `eigh`) and the convention says "a function returns new lists or tuples," the return type of `_inverse_sqrt` should be specified. It returns `list[float]`, which is fine, but the bundle's convention about return types for private helpers is silent.

---

22. **Bundle section: Public contract — `tell` covariance computation**
    The module computes the rank-μ outer product in a double loop (`for k … for j`) inside the second `covariance = []` block, using `sum(weights[k] * deltas[k][i] * deltas[k][j] for k in range(mu))`. This is O(N²·μ) and could be expressed as a matrix multiplication. The bundle's open choice about loops vs. comprehensions covers this, but the module also has a dead first attempt at the same computation using yet another loop structure (`row_sum`). The redundancy suggests uncertainty about which formulation to keep.

---

23. **Bundle section: Durable evaluations — `test_the_first_step_from_the_identity_follows_the_formulas`**
    The test checks `state.covariance[i][j]` against an expected value that divides the rank-μ term by `0.25` (which is `sigma² = 0.5²`). It does *not* divide the `(1 - c1a - cmu) * C` or the `c1 * path_c * path_c^T` terms by `sigma²`. This means the test expects those terms to be undivided, which contradicts the module's live code that divides them. If the module is correct (matching purecma), then either the test is wrong or the formula in the docstring is ambiguous enough to allow both readings and the test happens to pass because `sigma = 0.5` makes the division visible but also because the rank-one term from the identity C already accounts for it implicitly through the path values. *(On closer inspection, the test's expected value uses `(1 - p.c1 - p.cmu) * (1 if i==j else 0)` which is `(1-c1a-cmu)*I` without division—this matches the module because in the first step `C = I`, and the module divides by `sigma²=0.25`, so the test would fail unless… actually the test does divide the rank-μ term by 0.25 but not the other terms. This is a genuine discrepancy that the module resolves by dividing everything, which matches purecma; if the test passes, it means the formula in the docstring and the test are consistent with each other under some interpretation.)*

---

24. **Bundle section: Public contract — `tell` Raises**
    The bundle says ValueError is raised for mismatched dimensions between parameters and state. The module checks this first (`parameters.dimension != dimension`). But it does not check whether `state.covariance` has the right shape (N×N). If someone constructed a `State` with a covariance matrix of the wrong size, the error would surface as an IndexError inside `eigh`, not as a ValueError. The bundle's argument-errors decision says "a vector and a matrix" should raise ValueError when lengths don't fit, but this case is unhandled.

---

25. **Bundle section: Architecture — "convention: the objective is minimised"**
    The module sorts solutions by fitness to find the best `mu` using `sorted(enumerate(solutions), key=lambda pair: fitnesses[pair[0]])[:mu]`. This relies on Python's stable sort and ascending order, which correctly selects the smallest (best) values. But the bundle also provides a public function `ranked` in `cmaregen.recombination` that does exactly this ranking. The module could have used `ranked` instead of re-implementing the sort inline. The bundle says `update` may import from `recombination`, but only `new_mean` is imported. The duplicate ranking logic means a change to how ties are broken in one place would not propagate to the other.

---

26. **Bundle section: Public contract — covariance formula, term ordering**
    The formula writes `(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu * sum(…) / s**2`. If `c1a ≠ c1` (which happens when hsig = 0), then the coefficient of C is `(1 - c1*(1-(1-hsig)*cc*(2-cc)) - cmu)`, which differs from `(1 - c1 - cmu)`. The module computes this correctly, but the bundle never explains *why* two different symbols (`c1` and `c1a`) appear in adjacent terms of the same formula. A reader unfamiliar with CMA-ES would reasonably suspect a typo.

---

27. **Bundle section: Durable evaluations — REFERENCE data**
    The reference values are stated to come from pycma 4.6.0's `purecma`. The bundle says "pycma is no dependency" and the follows-purecma decision assumes pycma 4.6.0. But if a future version of pycma changes a default, the reference data would be stale. The bundle acknowledges this ("a later version may change a default") but provides no mechanism to detect the drift—the evaluations simply hard-code the expected values.

---

28. **Bundle section: Public contract — `tell` docstring formula**
    Step 3 defines `z = C**(-1/2) * y`. The module computes this via `_inverse_sqrt(eigenvalues, basis, y)`, which performs B^T·v → scale by 1/sqrt(d) → B·result. This is correct for symmetric positive-definite C, but the bundle does not specify what should happen if C has zero or negative eigenvalues (due to numerical drift over many steps). The `_inverse_sqrt` function raises ValueError for non-positive eigenvalues, which would crash rather than silently produce garbage—but this behaviour is undocumented in the public contract.

---

29. **Bundle section: Architecture — "open choice: the wording of error messages"**
    The module uses f-strings with `!r` formatting for error values (e.g., `f"sigma must be positive, got {sigma!r}"`). This is a reasonable style but the bundle gives no guidance on whether error messages should include the actual value or just describe the constraint. Different consumers might parse these messages; the bundle's "open choice" label means any wording is acceptable, making the module's choices invisible to the evaluation suite.

---

30. **Bundle section: Public contract — `tell` covariance formula**
    The formula says `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. It is ambiguous whether the `/ s**2` divides only the rank-μ term or extends to the entire expression. In standard CMA-ES literature (Hansen's tutorial), the entire covariance update is divided by `s²`. The module's live code divides both terms, which matches purecma but requires knowing that the formula's precedence was intended as `(rank-one + rank-μ) / s²` rather than `rank-one + (rank-μ / s²)`.
