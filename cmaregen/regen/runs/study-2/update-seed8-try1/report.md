# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates"**
   The bundle explicitly leaves this open but provides no guidance on whether to use `linalg.dot` (which is imported) for matrix-vector products vs. writing explicit nested loops. The module imports `dot` from `cmaregen.linalg` yet never uses it, opting instead for hand-written triple-nested loops in the rank-mu update and manual inner products for B^T·y and B·(scaled). This creates an unused import that may trigger lint warnings or confuse a reader about which linalg functions are actually needed.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The module introduces `_ranked_for_update`, a private helper that re-implements the ranking of solutions by fitness. The bundle provides `cmaregen.recombination.ranked` in its dependency contract, which does exactly this (returns all solutions sorted best-first). Using `_ranked_for_update` instead duplicates logic and bypasses the dependency's validation (e.g., `ranked` raises ValueError if lengths differ). The module chooses to write its own helper rather than delegate.

3. **Bundle section: Architecture — "open choice: the names of local variables"**
   Not ambiguous in itself, but worth noting that variable names like `ev`, `bt_y`, `scaled_bt_y`, `z` are purely internal choices with no external constraint. This is listed for completeness since the bundle flags it as open.

4. **Bundle section: Architecture — "open choice: wording of error messages"**
   The module uses f-strings with specific wording (e.g., `"sigma must be positive, got {sigma}"`). No ambiguity, but the bundle acknowledges this is unconstrained.

5. **Bundle section: Public contract / UPD-1 vs. implementation — `initial_state` argument types**
   The bundle says "numbers are Python floats" and that `initial_state` should produce "floats in tuples." However, the test passes integers (`[3, 4]`). The module converts with `tuple(float(value) for value in start)` which handles this correctly. But the bundle is silent on whether `sigma` arriving as an integer (e.g., `2`) should be coerced to float — the module does coerce it via `float(sigma)`, but the test asserts `type(state.sigma) is float`, confirming coercion is required. The bundle never states this explicitly in UPD-1; one must infer from the type annotation and the test.

6. **Bundle section: Public contract — `tell` docstring formula for path_sigma (item 3)**
   The formula says `(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s * z`. This is ambiguous about operator precedence: it could mean either `(sqrt(...) / s) * z` or `sqrt(...) / (s * z)`. The module interprets it as the former (standard left-to-right for `/` and `*`), which matches CMA-ES convention. The bundle's prose does not disambiguate further.

7. **Bundle section: Public contract — `tell` docstring formula for covariance (item 6)**
   The formula writes `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. It is ambiguous whether the division by `s**2` applies to each term inside the sum or to the entire sum. Mathematically they are equivalent (since `s` is a scalar), but the module divides each outer product by `s*s` individually in the inner loop, which could accumulate different floating-point rounding than dividing the final matrix once. The bundle does not specify which order of operations to use for numerical reproducibility with pycma.

8. **Bundle section: UPD-4 / Public contract — hsig threshold comparison**
   The formula says hsig is 1 if a ratio "is smaller than `2 + 4/(N+1)`." The module uses strict `<`. But the bundle does not state whether equality should trigger hsig=0 or hsig=1. In edge cases where the ratio equals exactly the threshold, the choice matters.

9. **Bundle section: Public contract — `tell` formula item 7 (sigma update)**
   The exponent is `min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2)`. The module computes this and caps at 1.0 via `min(1.0, ...)`. But the bundle does not say whether there should also be a lower bound on the exponent (e.g., clamping to avoid sigma shrinking without limit). pycma's purecma may or may not have such a clamp; the module adds none beyond what the formula states.

10. **Bundle section: UPD-5 / follows-purecma — eigenvalue clamping**
    The bundle says "every step must leave... strictly positive eigenvalues." But `eigh` from linalg returns eigenvalues that could theoretically be zero or negative due to numerical error in the Jacobi method. The module handles this by checking `if ev > 0` and setting `inv_sqrt = 0.0` for non-positive eigenvalues (i.e., treating them as if the covariance matrix is singular in that direction). The bundle never specifies what should happen with a zero or negative eigenvalue — whether to clamp, raise an error, or proceed. The module silently zeros out the contribution.

11. **Bundle section: Public contract — `tell` formula item 4 (hsig denominator)**
    The denominator is `1 - (1 - p.cs)**(2 * evaluations / p.popsize)`. When this equals zero (e.g., if cs=0, which shouldn't happen with valid parameters), the ratio would be infinity. The module handles this by checking `if denom > 0` and setting ratio to infinity otherwise. The bundle does not discuss this edge case; it assumes parameters are always valid.

12. **Bundle section: Architecture — "depends_on" lists linalg, parameters, recombination**
    The module imports `dot`, `eigh`, `eye`, and `minus` from `cmaregen.linalg`. Of these, only `minus` and `eye` are actually used. `dot` is imported but unused. `eigh` is used. The bundle's "allowed" list says linalg may be imported; it does not require using every importable function. But the unused import of `dot` is dead code that the module introduces without justification.

13. **Bundle section: UPD-2 — "tell returns a new State and changes neither the old one nor the solutions"**
    The module converts `state.covariance` (a tuple of tuples) to lists via `[list(row) for row in state.covariance]` before passing to `eigh`. This is safe because it creates copies. But the bundle does not specify whether the covariance matrix passed to `eigh` should be a fresh copy or can reference the original — this matters if `eigh` were to mutate its argument (the contract says it doesn't, but the module defensively copies anyway).

14. **Bundle section: Public contract — `tell` return type for path_sigma and path_c**
    The State dataclass declares these as `tuple[float, ...]`. The module constructs them via `tuple(float(v) for v in new_path_sigma)`. But `new_path_sigma` is built from arithmetic on floats that may already be float. The explicit `float()` coercion is redundant but harmless; the bundle does not require it.

15. **Bundle section: Architecture — "convention: a vector is a sequence of numbers and a matrix a sequence of rows"**
    The module passes `[list(row) for row in state.covariance]` to `eigh`, which expects a `Matrix` (a sequence of rows). This works, but the bundle never defines what type alias `Matrix` resolves to. Looking at linalg's contract, `dot` uses it as an argument annotation — presumably `Sequence[Sequence[float]]`. The module doesn't need to know; it just passes lists.

16. **Bundle section: UPD-4 — "A very long step sets hsig to 0"**
    The bundle says this is a branch that ordinary steps don't reach, and the test verifies it with `far=100`. But the bundle doesn't specify whether hsig should be an integer (0 or 1) or a float (0.0 or 1.0). The module uses `hsig = 1.0 if ... else 0.0` (floats), which propagates through multiplication naturally. If pycma used integers, the arithmetic would differ in edge cases where hsig multiplies other floats — though mathematically identical.

17. **Bundle section: Public contract — `tell` formula item 6 — "d_k is the solution of rank k minus m"**
    The bundle says `m` here means "the old mean" (stated in the preamble as "``m`` for the old mean"). But this could be confused with the new mean. The module correctly uses `old_mean` (= `state.mean`, the mean before the step) when computing `d_k`. This is correct but requires careful reading of the bundle's notation convention.

18. **Bundle section: UPD-6 — argument validation**
    The bundle says parameters for a different dimension raise ValueError, and so do mismatched solution lengths or fitness counts. The module checks all four conditions (dimension vs state, number of solutions, number of fitnesses, length of each solution). But the bundle is silent on whether `tell` should validate that the state's covariance matrix has the right dimensions — it only checks `state.mean`. If someone constructed a State with mismatched mean and covariance lengths, the module would fail later in arithmetic rather than raising ValueError.

19. **Bundle section: Public contract — `_ranked_for_update` vs. recombination.ranked**
    The bundle provides `recombination.ranked` which sorts all solutions by fitness. The module's private helper does the same thing but only returns `mu` of them (via slicing). It also doesn't validate lengths (no ValueError if solutions and fitnesses differ in length — it would fail with an IndexError or produce wrong results). However, the public `tell` function validates lengths before calling `_ranked_for_update`, so this is safe in practice. The duplication exists because the module chose not to import `ranked`.

20. **Bundle section: Architecture — "open choice: the method of the eigendecomposition"**
    This refers to how `eigh` works internally (Jacobi vs tridiagonal). It's listed as open for the linalg unit, not for update.py. But it affects update.py because different eigenvalue orderings or numerical properties could affect reproducibility with pycma within 1e-9 tolerance.

21. **Bundle section: Public contract — `tell` formula item 3 (z = C^{-1/2} * y)**
    The bundle says "C**(-1/2) is B * diag(1/sqrt(d)) * B^T." This gives the mathematical definition but doesn't specify whether to compute it as a full matrix multiplication or via the vectorized approach (B^T·y, then scale, then B·). The module uses the vectorized approach. Both are mathematically equivalent but can differ in floating-point rounding order, which matters for the 1e-9 tolerance requirement against pycma.

22. **Bundle section: follows-purecma — "the order of the updates in one step"**
    The bundle says to follow purecma's order. But it doesn't enumerate what that order is beyond what the `tell` docstring provides. If purecma computes some quantities differently (e.g., updates sigma before covariance, or uses a different formula for the rank-one term), the module would need to match exactly. The module follows the order given in its own docstring, which presumably matches pycma 4.6.0's purecma.

23. **Bundle section: Public contract — `tell` formula item 5 (path_c)**
    The formula is `(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s * y`. Note that this uses the raw displacement `y`, not `z = C^{-1/2} * y`. This is consistent with standard CMA-ES but differs from some formulations. The module implements it correctly per the formula, using `float(y[i])` directly.

24. **Bundle section: UPD-3 — "the mean is new_mean of the solutions"**
    The bundle says to use `new_mean(solutions, fitnesses, p)` from recombination. The module does this correctly. But it then computes `y = minus(new_mean_list, old_mean)`. The bundle doesn't specify whether `old_mean` should be converted to a list or kept as a tuple for the subtraction — `minus` accepts sequences, so either works.

25. **Bundle section: Architecture — "convention: numbers are Python floats"**
    Throughout the module, values from `state.mean`, `state.covariance`, etc., are accessed and used in arithmetic without explicit float conversion (e.g., `state.path_sigma[i]` is used directly). Since State fields are typed as `float`, this works. But if someone passed an integer-valued state, Python would handle the arithmetic correctly anyway. The bundle's convention says "numbers are Python floats" but doesn't mandate runtime checking.

26. **Bundle section: UPD-4 — covariance formula uses "path_c" (new or old?)**
    The docstring formula for item 6 writes `p.c1 * path_c * path_c^T`. It's ambiguous whether this is the new path_c (computed in step 5) or the old one from the state. Since step 5 computes a new path_c and step 6 follows, the natural reading is that it uses the new value. The module does use `new_path_c`, which is correct. But if someone read "path_c" as referring to the State field name (which holds the old value), they would get a different result.

27. **Bundle section: UPD-4 — covariance formula uses "C" for old covariance**
    The preamble says "``C`` for the old covariance matrix." Item 6 writes `(1 - c1a - p.cmu) * C`. This is unambiguous given the preamble, but the module accesses it as `state.covariance[i][j]`, which is correct.

28. **Bundle section: Public contract — `tell` formula item 7 uses "path_sigma"**
    Again ambiguous whether this is new or old. Since the sigma update (item 7) comes after path_sigma is computed (item 3), and hsig (item 4) already used the new path, it's natural that item 7 also uses the new path. The module computes `sum_ps2` from `new_path_sigma`, which is correct.

29. **Bundle section: Architecture — "depends_on" but module imports `dot` unused**
    This is a concrete dead-code issue. The import of `dot` from linalg serves no purpose in the current implementation. It should either be removed or used (e.g., for computing B^T·y via `dot(basis, y, transpose=True)`).

30. **Bundle section: Public contract — `tell` formula item 6 — rank-mu sum divided by s**²**
    The module divides each term in the rank-mu update by `s * s` (i.e., `/(s*s)` computed as a float division per element). An alternative implementation would accumulate all terms and divide once at the end. This could produce slightly different floating-point results. The bundle says to match pycma within 1e-9, so either approach should work given that tolerance, but the choice affects exact bit-for-bit reproducibility.

31. **Bundle section: UPD-5 — "strictly positive eigenvalues"**
    The test checks this via Cholesky-like elimination (checking pivots are positive). But the module itself doesn't verify positive definiteness of the covariance matrix after updating it. It trusts that the formula produces a valid result. If numerical errors caused negative eigenvalues in C, the next step's `eigh` would return them, and the clamping logic (`if ev > 0`) would silently zero out those directions rather than raising an error. The bundle doesn't specify whether this situation should be treated as an error or handled gracefully.

32. **Bundle section: Public contract — `tell` raises ValueError for mismatched dimensions**
    The module checks `len(state.mean) != n` where `n = parameters.dimension`. But it doesn't check that the covariance matrix has the right shape (N×N). If someone constructed a State with mean of length 2 but covariance of size 3×3, the function would pass validation but fail later. The bundle's UPD-6 says "parameters for another dimension than that of the state raise ValueError" — it only mentions the mean implicitly.

33. **Bundle section: Architecture — "convention: one module per unit; the package __init__ re-exports the public names"**
    This tells us `__init__.py` re-exports from update.py, but doesn't constrain what update.py exports beyond the three public names (State, initial_state, tell). The private `_ranked_for_update` is not exported, which is correct.

34. **Bundle section: Public contract — `tell` docstring says "``p.popsize`` sequences of N numbers"**
    But the module validates that each solution has exactly `n` coordinates (where n comes from parameters.dimension). The bundle doesn't specify whether solutions should be lists or tuples — the type annotation says `Sequence[Sequence[float]]`, and the validation only checks length, not mutability.

35. **Bundle section: follows-purecma decision item (1) — "the default population size"**
    The module relies on `parameters.popsize` from StrategyParameters, which is computed by `strategy_parameters`. This is fine; no ambiguity here for update.py specifically.
