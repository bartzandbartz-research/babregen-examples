# Ambiguities, silences and contradictions in the bundle

---

1. **Bundle section: Architecture — "open choice: private helpers and their names" / UPD-6**  
   **Problem:** The module introduces `_best`, a private function that sorts solutions by fitness and returns the μ best. No intent item calls for this helper, and `cmaregen.recombination` already exports `ranked`, which does exactly the same job (sorts by ascending fitness, ties keep original order). The bundle never says whether update.py may define its own sorting or must delegate to `ranked`.  
   **Module's choice:** Defines `_best` as a private helper that duplicates `ranked`'s logic. It also adds a check for `mu < 1`, which `ranked` does not perform and no intent item requires at this level.

---

2. **Bundle section: Architecture — "open choice: loops, comprehensions or helper functions" / UPD-5**  
   **Problem:** The bundle leaves the implementation style open. The module uses both a private helper `_covariance` with explicit triple-nested `for` loops and list comprehensions for the eigenvalue scaling. No intent item constrains this choice, but it affects readability and performance in high dimensions.  
   **Module's choice:** Uses explicit nested loops for the covariance update and list comprehensions where convenient (eigenvalue inversion).

---

3. **Bundle section: Public contract — `tell` docstring, formula 6**  
   **Problem:** The formula reads `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`, placing `/s²` outside the summation. If the division applies only to the last term of the sum rather than to every weighted outer product, the result differs by a factor of `s²`. The parenthesisation is ambiguous in plain text.  
   **Module's choice:** Divides each rank-μ contribution by `n` (the dimension) inside `_covariance`, not by `s²`. This matches purecma but contradicts the docstring formula as written. See item 4 for the deeper issue.

---

4. **Bundle section: Public contract — `tell` docstring, formula 6 vs. UPD-5 / follows-purecma**  
   **Problem:** The docstring says `d_k = solution of rank k minus m`, where `m` is defined as the *old* mean (the beginning of the same docstring says "``m`` for the old mean"). But purecma subtracts the *new* mean from each selected point in its rank-μ term. The module computes `steps = [minus(point, state.mean) ...]`, where `state.mean` is the old mean — consistent with the docstring but inconsistent with purecma's actual behaviour and therefore potentially inconsistent with the REFERENCE values in the test file.  
   **Module's choice:** Subtracts `state.mean` (the old mean), following the docstring literally. If the tests pass, either the docstring is correct after all or the error cancels across steps; if they fail, this is the bug.

---

5. **Bundle section: Public contract — `tell` docstring, formula 6 vs. UPD-4 / test `test_the_first_step_from_the_identity_follows_the_formulas`**  
   **Problem:** The docstring has no division by N (or `s²`) in the rank-μ term; it reads `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. But the test divides the rank-μ contribution by 0.25 (= σ_old² = 0.5²), which is consistent with the docstring's `/s**2` but not with the module, which divides by `n` instead. The bundle does not reconcile these two formulas.  
   **Module's choice:** Divides each rank-μ outer product by `n`, following purecma's convention (`(1/n) * Σ w_k d_k d_kᵀ`). This contradicts the docstring formula unless one reads `/s**2` as a typo for `/N`.

---

6. **Bundle section: Public contract — `tell` docstring, formulas 3 and 5 vs. UPD-4 / test `test_the_first_step_from_the_identity_follows_the_formulas`**  
   **Problem:** The docstring says the path_sigma update divides by `s` (the old sigma) and the path_c update also divides by `s`. But the test computes `csn = sqrt(...) / 0.5` where 0.5 is the *initial* sigma, and expects `state.path_sigma[i] ≈ csn * y[i]`. If `y` already includes a factor of σ (through `new_mean`), then dividing by σ in the path formula removes that factor; but if `y = new_mean - old_mean` does not include σ as an explicit multiplier, the division by σ inflates the path. The bundle never states whether the paths should be scaled by 1/σ or left unscaled relative to the mean shift.  
   **Module's choice:** Divides both paths by `state.sigma`, following the docstring formula and matching purecma.

---

7. **Bundle section: Public contract — `tell` docstring, formula 4 (hsig)**  
   **Problem:** The hsig condition reads `sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations / p.popsize))`. When the denominator is zero or negative (e.g., on the very first call when `evaluations` has just become positive but `(1-cs)^0 = 1`, giving a denominator of zero), the formula divides by zero. The bundle does not say what to do in this edge case.  
   **Module's choice:** Adds an early return of 1.0 when `evaluations == 0`. However, in `tell` the module passes `state.evaluations + parameters.popsize`, which is always ≥ popsize > 0, so the guard never triggers in normal use. The test calls `_hsig` directly with `evaluations=4`, bypassing this path.

---

8. **Bundle section: UPD-1 / Public contract — `initial_state`**  
   **Problem:** The intent says "An empty start and a step size that is not positive raise ValueError." But it does not say whether NaN or infinity should also be rejected as sigma values. The module checks `not isfinite(sigma)`, which rejects both NaN and ±∞, but the bundle only mentions "not positive."  
   **Module's choice:** Rejects any non-finite or non-positive sigma (NaN, +inf, −inf, 0, negatives).

---

9. **Bundle section: Public contract — `tell` Raises**  
   **Problem:** The docstring says ValueError is raised if "the length of a solution does not fit parameters." But the module only checks this inside `_best`, and only for the μ best solutions. A solution with the wrong dimension among the non-selected ones (worse fitness) would never be checked by `tell`. Meanwhile, `new_mean` from recombination also validates lengths; if it raises first, the error message comes from a different module.  
   **Module's choice:** Checks each of the μ best solutions individually in the loop that builds `steps`, but does not check the remaining (worse) solutions. This is consistent with the intent ("lengths where they are combined") but means some malformed inputs pass silently if they fall outside the top-μ.

---

10. **Bundle section: Architecture — "convention: a function returns new lists or tuples and changes no argument"**  
    **Problem:** The convention says functions return "new lists or tuples." But `State` fields are all tuples, and the module converts intermediate lists (from `plus`, `minus`) to tuples only at the final `State` construction. The bundle does not say whether every public function should return tuples (to match State's type annotations) or lists (matching linalg's convention).  
    **Module's choice:** Returns a `State` with tuple fields; intermediate computations use lists from linalg functions and convert to tuples at the boundary.

---

11. **Bundle section: Architecture — "open choice: the method of the eigendecomposition"**  
    **Problem:** The bundle says this is an open choice (Jacobi vs. tridiagonal QL). But it also says `cmaregen.linalg.eigh` provides the eigendecomposition, so the module under discussion does not implement it — it calls `eigh`. The "open choice" therefore applies to linalg, not update.py. This is a misattribution in the bundle's architecture section.  
    **Module's choice:** Calls `eigh` from linalg without concern for its method; uses eigenvalues and eigenvectors to compute C^(−1/2).

---

12. **Bundle section: Public contract — `tell` docstring, formula 3 (C^{-1/2})**  
    **Problem:** The docstring says `z = C^{-1/2} * y` where `C^{-1/2} = B * diag(1/sqrt(d)) * B^T`. But the module computes this as `dot(scaled, y, transpose=True)` where `scaled[i][j] = basis[i][j] / sqrt(eigenvalue[j])`. The formula `B * diag(1/√d) * B^T` applied to `y` is `(B * (1/√d * (B^T * y)))`, which equals `dot(B_scaled, y)` without transpose if B's columns are eigenvectors. With `transpose=True`, the module computes `Σ_i scaled[i] * y[i]` element-wise per row, which is `(B_scaled)^T * y`. Since B is orthogonal, `B^T = B^{-1}`, and this gives `B^{-1} * diag(1/√d) ...` — actually it's not simply `C^{-1/2} * y` unless the multiplication order works out. The bundle does not specify whether the basis from eigh has eigenvectors as columns or rows, making the correct invocation of `dot` ambiguous.  
    **Module's choice:** Uses `transpose=True`, relying on linalg.eigh returning a basis where column k is the eigenvector for eigenvalue k (as documented in the eigh contract).

---

13. **Bundle section: UPD-4 / Public contract — formula 7 (sigma update)**  
    **Problem:** The docstring says `s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))`. But purecma's step-size adaptation uses a different damping: the exponent is `(‖p_σ‖/E‖p_σ‖ − 1)` scaled differently. The bundle says "follows-purecma" but then gives a formula that may or may not match purecma exactly. If it doesn't, the REFERENCE values in the test file (which come from pycma) will disagree with the module's output.  
    **Module's choice:** Implements the docstring formula literally: `exp(min(1, cs/damps * (psq/n - 1)/2))`.

---

14. **Bundle section: Public contract — `tell` docstring vs. `_covariance` helper**  
    **Problem:** The docstring describes the covariance update as `(1 − c1a − p.cmu) * C + ...`, but the module's `_covariance` computes the factor as `(1 - c1*(1-(1-hsig)*cc*(2-cc)) - cmu) / n`. The division by `n` is applied to the entire old covariance term, not just the rank-μ part. This means the docstring formula and the implementation disagree: the docstring has no `/N` on the `(1-c1a-cmu)*C` term.  
    **Module's choice:** Divides both the C term and the rank-μ terms by `n`, following purecma's convention where all learning rates are effectively per-dimension. The docstring omits this division.

---

15. **Bundle section: Architecture — "convention: numbers are Python floats"**  
    **Problem:** The bundle says all numbers should be Python floats, but the `State` dataclass accepts any numeric type in its constructor (Python does not enforce types at runtime). The module casts mean components to float with `float(value)` and sigma to float, but does not cast individual entries of the covariance matrix or path vectors. If linalg functions return ints for integer inputs, the state could contain mixed int/float values.  
    **Module's choice:** Casts mean and sigma explicitly; relies on linalg (plus, minus, dot) to produce floats throughout. The eye function returns `list[list[float]]`, so the initial covariance is float-only.

---

16. **Bundle section: UPD-2 / Public contract — `tell` Raises**  
    **Problem:** The test `test_parameters_or_points_that_do_not_fit_the_state_raise_value_error` checks that a solution with 1 coordinate (when dimension is 2) raises ValueError. But the module only checks this for the μ best solutions inside `_best`. If all four solutions have length 1 and `mu=2`, then `_best` returns two of them, and the check in the loop catches it. However, if only *some* solutions have the wrong length (e.g., one among the non-selected), no error is raised by `tell` itself — only by `new_mean` if it validates all solutions. The bundle does not say whether `tell` should validate every solution or just the selected ones.  
    **Module's choice:** Validates only the μ best in its own loop; delegates full validation to `new_mean`.

---

17. **Bundle section: Public contract — `_covariance` weights indexing**  
    **Problem:** The module slices `parameters.weights[:len(steps)]`, which is always `parameters.weights[:mu]` since `steps` has exactly μ rows. But the bundle does not say what happens if `parameters.weights` has fewer entries than `mu` (which would be a bug in parameters.py, but the module should arguably guard against it).  
    **Module's choice:** Slices defensively with `[:len(steps)]`, which silently truncates rather than raising an error.

---

18. **Bundle section: Architecture — "open choice: the wording of error messages"**  
    **Problem:** The bundle says this is open, but the module's error messages are quite specific (e.g., naming exact counts). If a consumer matches on message text (the test only checks for `ValueError`, not the message), different wording would be fine. This is truly open and causes no conflict, but it's worth noting that the module commits to specific wording without bundle guidance.  
    **Module's choice:** Uses f-strings with descriptive messages including the actual values.

---

19. **Bundle section: UPD-5 / follows-purecma — "The covariance matrix is symmetric and positive definite"**  
    **Problem:** The invariant says the covariance must be symmetric, but the module's `_covariance` computes `value = factor * covariance[i][j] + c1 * path_c[i] * path_c[j] + ...`. Since `path_c[i]*path_c[j] == path_c[j]*path_c[i]`, symmetry is preserved if the old C was symmetric. But floating-point rounding in the eigenvalue computation (eigh) could break exact symmetry across steps. The bundle does not address whether symmetrisation should be enforced explicitly.  
    **Module's choice:** Does not enforce symmetry; relies on the mathematical structure to maintain it approximately.

---

20. **Bundle section: Public contract — `tell` docstring, formula 6 vs. module**  
    **Problem:** The docstring says "``d_k`` is the solution of rank ``k`` minus ``m``" where `m` is the old mean. But purecma subtracts the *new* mean (after recombination) from each selected point in its rank-μ update. This means the module's `steps` list (which uses `state.mean`, the old mean) differs from what purecma does. The REFERENCE values were computed with pycma, so if this is wrong, every multi-step test fails.  
    **Module's choice:** Subtracts the old mean (`state.mean`). This follows the docstring but may diverge from purecma. If tests fail, this is a likely cause.

---

21. **Bundle section: Architecture — "open choice: private helpers and their names"**  
    **Problem:** The module defines `_hsig` as a standalone function taking `path_sigma`, `n`, `evaluations`, and `parameters`. But the hsig computation depends on both old and new state (the path_sigma passed in is already the *new* one, computed in `tell`). The bundle does not specify whether hsig should be computed from the new or old path. The docstring says "it uses the new path," but purecma might use the old path.  
    **Module's choice:** Uses the new path_sigma (after the update), as stated in the docstring formula 4.

---

22. **Bundle section: Public contract — `tell` docstring, formula ordering**  
    **Problem:** The formulas are numbered 1–7, suggesting an evaluation order. But the module computes them in a different order: it computes `new_mean` (formula 2) before updating path_sigma (formula 3), which is correct because `y` depends on the new mean. However, formula 6 says `d_k = solution minus m`, and if `m` means the *updated* mean (formula 2's result), then the covariance update needs the new mean, not the old one. The numbering doesn't clarify whether `m` in formula 6 refers to the old or new mean.  
    **Module's choice:** Uses the old mean (`state.mean`) for `d_k`, consistent with the docstring's definition of `m` at the top ("``m`` for the old mean").

---

23. **Bundle section: Architecture — "convention: the state and the parameters are frozen dataclasses"**  
    **Problem:** The convention says both State and StrategyParameters are frozen, but `tell` accepts a `StrategyParameters` object whose fields (like `weights`) could be mutated if they were lists rather than tuples. The bundle does not say whether `tell` should defensively copy or validate the parameters.  
    **Module's choice:** Uses parameters as-is without copying; relies on the frozen dataclass guarantee for StrategyParameters.

---

24. **Bundle section: Public contract — `_covariance` and the rank-one term**  
    **Problem:** The docstring formula 6 says `p.c1 * path_c * path_c^T`. But
