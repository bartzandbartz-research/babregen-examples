# Ambiguities, silences and contradictions in the regeneration bundle

---

**1. Bundle section: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates"**

The bundle explicitly leaves open whether to use loops, comprehensions or helpers for coordinate-wise operations. The module uses a mix of all three: list comprehensions for `new_path_sigma`, `new_path_c` and `scaled_z`; nested explicit loops for the rank-mu outer product; and a separate double loop for enforcing symmetry. No single style is adopted uniformly across analogous operations (e.g., building the identity matrix in `initial_state` uses a comprehension, while the rank-mu accumulation uses triple-nested loops). The module makes no attempt to be stylistically consistent, which is permitted but worth noting as an open choice left unexercised at the module level.

---

**2. Bundle section: Architecture — "open choice: private helpers and their names"**

The bundle leaves open whether there should be any private helper functions. The module defines none; every computation lives inline in `tell`. This is a valid choice but means that intermediate results like `z`, `bt_y` and `scaled_z` are named local variables rather than encapsulated behind small helpers, which could affect readability for very high dimensions or future maintenance.

---

**3. Bundle section: Architecture — "open choice: the names of local variables"**

The bundle leaves variable naming entirely open. The module adopts descriptive but verbose names (`bt_y`, `scaled_z`, `ps_factor`, `pc_factor`, `wk_over_s2`) that make the intermediate steps traceable back to the formulas in the docstring. This is a stylistic choice, not a correctness issue.

---

**4. Bundle section: Architecture — "open choice: the wording of error messages"**

The bundle leaves error message text open. The module writes its own messages (e.g., `"expected {parameters.popsize} solutions, got {len(solutions)}"`). These are clear but differ from what pycma or any reference implementation might say. No test checks the message text, only the exception type.

---

**5. Bundle section: Public contract — `tell` signature and validation order**

The bundle's Raises section for `tell` lists four conditions that raise `ValueError`, but does not specify the order in which they should be checked. The module checks them in this order: (a) parameters dimension vs. state mean length, (b) number of solutions vs. popsize, (c) number of fitnesses vs. popsize, (d) each solution's length vs. `n`. If a caller violates multiple conditions simultaneously, the first check to fire determines which error message appears. The tests in the bundle only trigger one violation at a time, so order is unobservable from the evaluations.

---

**6. Bundle section: Public contract — `tell` docstring formula for path_sigma (step 3) vs. UPD-4 "first step from identity"**

The docstring of `tell` gives the path-sigma update as `(1 - p.cs) * path_sigma + sqrt(...) / s * z`. On the first step, `path_sigma` is all zeros, so the formula reduces to `sqrt(...) / s * z`. The UPD-4 intent says "both paths are the same move of the mean times their own factor," which is consistent. However, the bundle does not explicitly state that on the first step from identity, `z = y` (since C is the identity and C^{-1/2} is also the identity). The module relies on this implicitly through the eigendecomposition path; it works correctly but requires the reader to verify that eigh of the identity returns eigenvalues of 1 and an orthonormal basis, making `z = y`.

---

**7. Bundle section: UPD-4 — "A very long step sets hsig to 0"**

The intent says a very long step sets `hsig` to 0. The bundle does not define the threshold at which this happens; it is given only in the docstring formula for `hsig`. The module implements the formula as stated: `sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations / popsize)) < 2 + 4 / (N + 1)`. On the first step, with `evaluations = popsize`, this becomes `(1-p.cs)^2` in the denominator. The test `test_a_very_long_step_stalls_the_path_of_the_covariance_matrix` verifies hsig=0 for far=100 but does not verify the exact boundary where hsig transitions from 1 to 0.

---

**8. Bundle section: UPD-4 — "the step size grows by the factor e at most"**

The intent says the step size grows by a factor of `e` at most. The docstring formula for sigma is `s * exp(min(1, ...))`, so the maximum exponent is 1 and the maximum multiplicative factor is indeed `e`. But the bundle does not specify what happens when the argument to min exceeds 1 — it simply caps at 1. The module implements this correctly as `min(1.0, ...)`.

---

**9. Bundle section: Public contract — `tell` docstring formula for hsig (step 4)**

The denominator in the hsig ratio is `1 - (1 - p.cs)**(2 * evaluations / popsize)`. On the very first call to `tell`, `evaluations = popsize`, so this becomes `1 - (1 - p.cs)^2`. If `p.cs` happened to be 0, the denominator would be 0 and we'd divide by zero. The module guards against this with a conditional: `hsig_ratio = ... if denom != 0 else float("inf")`. The bundle does not specify what should happen when the denominator is zero; it is silent on edge cases in the learning rates.

---

**10. Bundle section: Public contract — covariance formula (step 6) and symmetry enforcement**

The docstring gives the covariance update as `(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu * sum(w_k * d_k * d_k^T) / s^2`. The module builds `rank_one` and `rank_mu` separately, combines them with the decayed old covariance, and then enforces exact symmetry by averaging `C[i][j]` and `C[j][i]`. The bundle does not mention that symmetry enforcement is needed or how to achieve it. UPD-5 says the covariance must be symmetric, but this is stated as an invariant of the result, not as a requirement on the implementation. The module's approach (average after combining) introduces no error for mathematically symmetric inputs but could mask asymmetries from floating-point accumulation order in the rank-mu loop.

---

**11. Bundle section: Public contract — `tell` docstring formula for covariance (step 6), definition of d_k**

The docstring says "d_k is the solution of rank k minus m." The module computes `d_k = sol[i] - state.mean[i]`, using the old mean from the state. This is correct per the formula, but the bundle's UPD-5 mentions "the old mean of the rank-mu term" as something that could be wrong and would only show up in multi-step tests. The module uses `state.mean` (the pre-update mean), which is the right choice, but the bundle does not explicitly disambiguate between old and new mean for this subtraction — it relies on the reader interpreting "m" from the docstring preamble as the old mean.

---

**12. Bundle section: Architecture — "convention: a vector is a sequence of numbers"**

The bundle says vectors are sequences, but does not specify whether `State` fields should store tuples or lists internally. The public contract shows tuple types for State fields, and UPD-2 says "its vectors and the rows of its matrix are tuples." The module correctly uses tuples in the returned State. However, intermediate computations use lists extensively (e.g., `new_mean_vec`, `y`, `z`, `rank_mu`). This is consistent with the convention that a function returns new lists or tuples internally but the frozen dataclass holds tuples.

---

**13. Bundle section: Architecture — "convention: numbers are Python floats"**

The bundle says numbers are Python floats, and UPD-1 requires floats in tuples for `initial_state`. The module converts `start` to floats via `tuple(float(x) for x in start)` and sigma via `float(sigma)`. However, the module does not convert the input `solutions` or `fitnesses` to floats before passing them to `new_mean` and `ranked`; it relies on those downstream functions to handle ints. The bundle's argument-errors decision says "An int is as good as a float," so this is consistent but means that if solutions contain integers, the intermediate arithmetic in `tell` (e.g., `y`, `d_k`) will promote them automatically via Python's numeric tower.

---

**14. Bundle section: Public contract — `tell` docstring formula for C^{-1/2} * y**

The docstring says "With the eigenvalues d and the basis B of C, C^{-1/2} is B * diag(1/sqrt(d)) * B^T." The module computes this as three steps: (1) `B^T * y` via `dot(basis, y, transpose=True)`, (2) element-wise division by `sqrt(eigenvalues[i])`, (3) `B * scaled_z` via `dot(basis, scaled_z)`. This is correct but relies on the convention from the linalg contract that "column k of the basis is the eigenvector of eigenvalue k," meaning `basis[i][k]` is coordinate i of eigenvector k. The matrix-vector product `B * v` computes `sum_k basis[i][k] * v[k]`, which is correct for left-multiplication by B when columns are eigenvectors.

---

**15. Bundle section: UPD-6 — validation scope**

UPD-6 says parameters for another dimension raise ValueError, and so do solutions or fitness values whose number or length does not fit the parameters. The module validates all four conditions at the top of `tell`. However, the bundle does not say whether `tell` should also validate that `state.sigma > 0` or that `state.covariance` is positive definite. If a caller somehow constructs a State with sigma=0 (bypassing `initial_state`), the module would divide by zero without a clear error message. The bundle is silent on defensive validation of the incoming state beyond dimension matching.

---

**16. Bundle section: Architecture — "convention: the objective is minimised"**

The bundle states that the smallest fitness value is best. The module relies entirely on `ranked` from recombination to sort solutions, and `new_mean` to compute the weighted mean of the best ones. The module itself does not compare fitness values directly; it delegates all ranking to the dependency. This is consistent with the architecture but means that if `ranked` has a bug in its sorting direction, the error would propagate silently through `tell`.

---

**17. Bundle section: Public contract — `tell` docstring step 4 hsig uses "new path and new evaluations"**

The docstring says hsig uses the new path_sigma and the new number of evaluations. The module computes `sum_ps2` from `new_path_sigma` (the already-updated path) and uses the updated `evaluations`. This is consistent with the docstring but differs from some CMA-ES formulations where hsig might use the old path or old evaluation count. The bundle does not discuss this choice; it simply states the formula, and the module follows it literally.

---

**18. Bundle section: Public contract — `tell` docstring step 7 sigma update**

The formula is `s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))`. The module computes `sum_ps2_new = sum(v*v for v in new_path_sigma)` and uses this for the exponent. This uses the new path_sigma, consistent with step 4's note about using the new path. But the bundle does not explicitly state whether the sigma update should use the old or new path_sigma — it is implied by context but not stated unambiguously. The module uses the new one.

---

**19. Bundle section: Architecture — "open choice: the method of the eigendecomposition"**

The bundle leaves open which eigendecomposition method to use internally, noting that purecma uses tridiagonal QL while the follows-purecma decision says Jacobi rotations are used instead. The module delegates entirely to `eigh` from linalg, so this choice is made in a different module and does not affect `update.py`. However, the bundle's note about "two eigendecompositions for each step" (in the assumes section of follows-purecma) suggests that the caller or some other mechanism might perform two eigh calls per step. The module performs only one eigh call in `tell`.

---

**20. Bundle section: Architecture — "convention: every public function has type hints"**

The bundle requires type hints for all public functions. The module provides them for `initial_state` and `tell`, matching the contract exactly. It also defines a `Matrix` TypeAlias at module level, which is not in the public contract but is used internally. This is an extra public name that the bundle does not mention; consumers could accidentally import it.

---

**21. Bundle section: Public contract — State dataclass field order**

The bundle's public contract shows the State fields in a specific order: mean, sigma, covariance, path_sigma, path_c, evaluations. The module matches this order exactly. However, the bundle does not say whether positional construction of State is part of the public API or only keyword construction. If a consumer constructs `State(0.5, 1e-3, ...)` positionally, changing field order would break them. The module preserves the contract's order, which is safe.

---

**22. Bundle section: UPD-4 — "the covariance matrix is the old one scaled by one minus both learning rates"**

The intent says the first step scales C by `(1 - c1a - cmu)`. On the first step from identity with hsig=0, `c1a = p.c1 * (1 - 1 * p.cc * (2 - p.cc))`, so the decay factor is `1 - c1a - p.cmu`. The module computes this correctly. But when hsig=1 (normal case), `c1a = p.c1 * (1 - 0) = p.c1`, and the decay becomes `1 - p.c1 - p.cmu`. The bundle does not discuss whether these two cases (hsig=0 vs hsig=1) should produce measurably different results for the identity matrix case, or whether this is just a numerical detail.

---

**23. Bundle section: Public contract — `tell` docstring step 6 rank-mu term**

The formula says `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. The module divides by `s*s` (equivalently `s**2`) and multiplies by each weight. It accumulates into a symmetric matrix using only the upper triangle (`for j in range(i, n)`), then symmetrises afterward. The bundle does not specify whether to exploit symmetry for efficiency or just compute all entries; the module exploits it partially (upper triangle accumulation) but then averages for exact symmetry, which is slightly redundant since `d_k[i] * d_k[j]` equals `d_k[j] * d_k[i]`.

---

**24. Bundle section: Architecture — "convention: a function returns new lists or tuples and changes no argument"**

The bundle says functions should not change their arguments. The module does not mutate any input: it reads from `state`, `solutions`, `fitnesses` and `parameters` but constructs all new data structures for the return value. The test `test_a_state_cannot_be_changed_and_tell_returns_a_new_one` verifies this. However, the module passes `solutions` directly to `new_mean` and `ranked` without copying; if those functions mutated their inputs, the caller's solutions would change. The bundle assumes they don't (the recombination contract says "The arguments are not changed"), but `update.py` does not enforce this defensively.

---

**25. Bundle section: Public contract — `tell` return type for covariance rows**

The public contract shows `covariance: tuple[tuple[float, ...], ...]`. The module constructs it as `tuple(tuple(row) for row in new_cov)` where `new_cov` is a list of lists. This correctly produces nested tuples. But the intermediate computation uses lists throughout, and the conversion to tuples happens only at the very end. If an exception occurred during computation (e.g., from eigh), no partial State would be returned, which is correct behavior for a frozen dataclass.

---

**26. Bundle section: UPD-5 — "every field of the state equals the state of purecma within 1e-9"**

The intent says fields should match pycma's purecma within 1e-9 after four to six steps. The module does not import or call pycma; it implements the formulas from scratch. The bundle's follows-purecma decision acknowledges that "a regenerated module may add the same numbers in another order, and the last digits of a float then differ." The module's results will match within tolerance but not bit-for-bit. This is expected and acceptable per the floats-with-tolerance decision.

---

**27. Bundle section: Public contract — `tell` docstring step 3 path_sigma formula uses `/ s`**

The formula divides by `s` (the old step size). The module computes `ps_factor = math.sqrt(p.cs * (2 - p.cs) * p.mueff) / s`. This is correct. But the bundle does not discuss what happens if `s` is very small or zero — it would cause a division by zero or overflow. UPD-1 ensures `sigma > 0` for the initial state, and the sigma update (step 7) multiplies by `exp(...)`, which is always positive, so sigma can never reach zero through normal operation. The bundle relies on this invariant implicitly without stating it as a precondition of `tell`.

---

**28. Bundle section: Architecture — "convention: the state and the parameters are frozen dataclasses"**

The module defines State as `@dataclass(frozen=True)`, which is correct. It does not define StrategyParameters (that's in the parameters module
