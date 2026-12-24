# Ambiguities, Silences and Contradictions in the Bundle

1. **Bundle: Public contract — covariance matrix formula uses old mean; implementation uses new mean.**  
   The docstring of `tell` states that ``d_k`` is "the solution of rank k minus m", where ``m`` is defined as the *old* mean. However, the module's code computes `di = float(sol_k[i]) - state.mean[i]`, which subtracts the old mean (since `state.mean` is the input state). This matches the docstring but contradicts UPD-4, which says "measured from the mean before the step." The two formulations are equivalent here because both refer to the old mean. No contradiction in practice, but the bundle uses inconsistent language ("before the step" vs. "m as old mean").

2. **Bundle: Intent UPD-4 — ambiguity about what "the mean" is in the rank-mu term.**  
   UPD-4 says the covariance update involves "the weighted sum over the mu best points of the step measured from the mean before the step." The docstring formula uses ``m`` (old mean). These agree, but the bundle never explicitly states that `state.mean` is the old mean when describing the inputs to `tell`. A reader could confuse the new and old mean.

3. **Bundle: Public contract — `eigh` basis convention vs. usage in C^{-1/2}.**  
   The bundle's `linalg.eigh` docstring says "Column k of the basis is the eigenvector of eigenvalue k," meaning `basis[i][k]` gives coordinate i of eigenvector k. This means the matrix B has columns as eigenvectors, so C = B diag(d) B^T. The module computes C^{-1/2} y by first computing B^T y (via `_matvec_transpose`), then scaling by 1/sqrt(d), then multiplying by B (via `_matvec`). This is correct for the column-eigenvector convention: C^{-1/2} = B diag(1/sqrt(d)) B^T. However, the bundle's `eigh` contract says "basis[i][k]" but does not explicitly state whether this means row-major or column-major storage. The module assumes rows of `basis` correspond to coordinates (i.e., basis is stored as a list of rows where each inner list is a coordinate across all eigenvectors), which would mean B^T is applied correctly only if the matrix is stored transposed relative to the mathematical notation.

4. **Bundle: Public contract — `eigh` return layout ambiguity.**  
   The `linalg.eigh` docstring says "basis as a list of rows" and "Column k of the basis is the eigenvector." If basis is a list of N lists (rows), then basis[i] is row i, containing N entries. Column k means varying i for fixed k, giving the k-th eigenvector. The module's `_matvec_transpose(basis, y)` computes sum_i basis[i][j] * y[i] for each j — this is B^T y where B[j][i] = basis[i][j]. But if basis stores rows (basis[i] = row i), then basis[i][k] is element (i,k) of the matrix, and `_matvec_transpose` computes sum_i basis[i][j]*y[i], which indexes column j across all rows — this gives B^T y only if we interpret basis as having basis[row][col]. The module's helper assumes `matrix[i]` is row i (standard), so `_matvec_transpose(matrix, vector)` computes matrix^T * vector. This matches the eigh contract. No actual error, but the bundle could have been clearer about whether "list of rows" means Python list-of-lists indexed as [row][col].

5. **Bundle: Intent UPD-4 — silence on how `hsig` threshold denominator behaves at first step.**  
   The formula for hsig divides by `1 - (1-cs)^{2*evaluations/popsize}`. At the very first call to `tell`, `state.evaluations` is 0, so after adding popsize we get evaluations = popsize, making the exponent exactly 2. The denominator becomes `1 - (1-cs)^2`. The module handles this correctly by computing it from the new evaluation count. But if a caller were to somehow call tell with an initial state that already had evaluations > 0, the formula would differ. The bundle does not specify whether `tell` should validate that the incoming state's evaluations are consistent with prior calls — it silently accepts any integer.

6. **Bundle: Public contract — `tell` docstring step 3 uses old path_sigma; implementation agrees but bundle is ambiguous about ordering.**  
   Step 3 says `(1 - p.cs) * path_sigma + ...`, referring to the *old* path_sigma (from the input state). The module correctly uses `state.path_sigma[i]`. But the bundle does not explicitly say "the old path" — it just writes `path_sigma` without qualification. A reader might wonder whether this refers to the new or old value.

7. **Bundle: Public contract — step 4 hsig formula says "it uses the new path and the new number of evaluations."**  
   This is stated clearly, but the bundle does not explain *why* the denominator involves `evaluations/popsize` rather than just a constant. The module faithfully implements the formula as given, but the rationale (that this approximates the expected norm of the path under stationarity) is left implicit.

8. **Bundle: Public contract — step 6 covariance formula writes `p.c1 * path_c * path_c^T` using the NEW path_c.**  
   The module computes `parameters.c1 * pi * new_path_c[j]` where `pi = new_path_c[i]`, so this is indeed c1 * (new_path_c)(new_path_c)^T. This matches the docstring. However, the bundle does not clarify whether `path_c` in step 6 refers to the old or new path — it only says "path_c" without qualification. The module uses the new path, which is correct per standard CMA-ES.

9. **Bundle: Public contract — step 7 sigma formula uses `sum(path_sigma**2)` from the NEW path.**  
   Again, the bundle writes `path_sigma` without specifying old vs. new. The module computes `path_sq_sum` from `new_path_sigma`, which is correct. But the ambiguity exists in the bundle's notation.

10. **Bundle: Intent UPD-4 — "A very long step sets hsig to 0" but no specification of what constitutes "very long."**  
    The threshold formula is given, but the bundle does not guarantee that any particular input will trigger this branch. The test `test_a_very_long_step_stalls_the_path_of_the_covariance_matrix` uses far=100.0 to ensure hsig=0, but the bundle leaves it to the evaluator to choose parameters that exercise this path.

11. **Bundle: Public contract — `tell` signature imports `StrategyParameters` from `cmaregen.parameters`, but the module places the import at the bottom.**  
    The module has `from cmaregen.parameters import StrategyParameters` at line 234 (after helper definitions). This works in Python because imports are executed at module load time and names are resolved at call time, not definition time. However, this is unconventional and could confuse readers or tools that expect imports at the top. The bundle's "convention" section says nothing about import ordering.

12. **Bundle: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates."**  
    The module uses explicit nested `for` loops for the covariance matrix update (the O(N^3) part). This is a valid choice but differs from what a comprehension-based approach might produce. No functional difference, but the bundle acknowledges this as an open choice without constraining it.

13. **Bundle: Architecture — "open choice: private helpers and their names."**  
    The module defines `_matvec` and `_matvec_transpose`. These duplicate functionality available in `cmaregen.linalg.dot` (which accepts a `transpose` flag). The bundle allows this but does not require using the dependency's function. This creates a maintenance concern if `dot` changes behaviour.

14. **Bundle: Public contract — `eigh` is listed as a dependency of `linalg`, but the module imports it at the bottom.**  
    The line `from cmaregen.linalg import eigh, minus` appears after helper definitions with a comment saying "after helper definitions above is fine." This works but violates PEP 8 and could break under certain import configurations (circular imports). The bundle does not specify import ordering conventions.

15. **Bundle: Intent UPD-6 — error messages are an open choice, but the module's choices may not match evaluator expectations.**  
    The module raises `ValueError` with specific messages like "state has dimension {len(state.mean)} but parameters require {n}". The bundle says "open choice: the wording of error messages" so any message is acceptable. However, if an evaluator checks for substring matches in error messages (beyond just checking that ValueError is raised), a mismatch could occur.

16. **Bundle: Public contract — `tell` docstring example uses `strategy_parameters(2, popsize=4)` but does not show the expected output.**  
    The example prints `[round(value, 4) for value in state.mean]` and `state.evaluations`, but the bundle provides no expected values. A reader cannot verify correctness from the example alone.

17. **Bundle: Intent UPD-5 — "every field of the state equals the state of purecma within 1e-9" but does not specify which fields.**  
    The evaluation `test_several_steps_reach_the_reference_state` checks mean, sigma, path_sigma, path_c, covariance, and evaluations. The bundle's UPD-5 says "every field," which includes all six. This is consistent with the test but could be read as excluding some fields.

18. **Bundle: Public contract — `State.covariance` type is `tuple[tuple[float, ...], ...]`, but the module builds it as a list of lists internally before converting.**  
    The module creates `new_cov: Matrix = [[0.0]*n for _ in range(n)]` (list of lists) and then converts to tuples in the return statement. This is correct per the contract, but intermediate mutable structures exist during computation. The bundle's convention says "a function returns new lists or tuples" — it does not prohibit internal lists.

19. **Bundle: Intent UPD-2 — "A state cannot be changed" relies on `@dataclass(frozen=True)`, but the covariance matrix contains tuples of floats, which are immutable.**  
    The module correctly stores everything as tuples in the returned State. However, during computation it uses mutable lists (`cov_matrix`, `new_cov`). This is fine because only the final State is frozen. No issue, but worth noting that immutability is enforced at the boundary, not internally.

20. **Bundle: Public contract — `tell` does not validate that `state.covariance` is symmetric or positive-definite before using it.**  
    The module passes whatever covariance matrix is in the state directly to `eigh`. If a caller constructs an invalid State (asymmetric or with non-positive eigenvalues), `eigh` may fail or produce unexpected results. The bundle does not specify whether `tell` should validate its input state beyond dimension checks.

21. **Bundle: Architecture — "convention: numbers are Python floats" but the module accepts integers in `initial_state`.**  
    The function converts with `float(value)`, which is correct. But the bundle's convention could be read as requiring callers to pass floats only. The module is permissive, converting ints to floats. This matches UPD-1 ("with floats in tuples") but goes beyond what the convention strictly requires of callers.

22. **Bundle: Public contract — `tell` docstring says "the points were sampled from state" but does not require this to be true.**  
    The function accepts any solutions regardless of whether they came from the given state's distribution. This is correct for a pure function, but the docstring implies a causal relationship that is not enforced. A caller could pass arbitrary points and get a valid (but perhaps nonsensical) new state.

23. **Bundle: Intent UPD-4 — "the step size grows by the factor e at most" refers to `min(1, ...)` capping the exponent.**  
    The module implements `sigma_exponent = min(1.0, ...)`, so sigma_new <= s * exp(1) = s * e. This matches UPD-4's statement. However, the bundle does not specify whether this cap should ever be lifted or is a hard limit.

24. **Bundle: Public contract — `StrategyParameters.weights` is described as "the largest first" but the module indexes them by rank position.**  
    The module uses `weights[k]` for the k-th best solution (0-indexed). If weights are stored largest-first, then `weights[0]` is the largest weight, corresponding to the best solution. This matches the `ranked` function's output order (best first). Consistent but relies on implicit agreement between modules.

25. **Bundle: Architecture — "open choice: the method of the eigendecomposition" but the module delegates entirely to `linalg.eigh`.**  
    The module does not implement its own eigendecomposition; it calls the dependency. This is the correct architectural choice given the bundle's structure, but means that correctness depends on `eigh` being implemented correctly elsewhere. The bundle acknowledges this as an open choice for the `linalg` unit, not for `update`.
