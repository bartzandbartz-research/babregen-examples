# Ambiguity, silence and contradiction analysis for `update.py`

---

1. **Bundle section: Architecture – open choice "the method of the eigendecomposition"**  
   **Problem:** The bundle lists this as an open choice but does not prescribe which method to use for computing C^{−1/2}. The module must compute it somewhere; the docstring formula in step 3 shows B · diag(1/√d) · B^T, implying an eigendecomposition.  
   **Module's choice:** Imports `eigh` from `cmaregen.linalg` and uses its result (presumably Jacobi-based per the provenance decision). This is a reasonable choice but the bundle does not mandate it in this module.

2. **Bundle section: Architecture – open choice "loops, comprehensions or helper functions"**  
   **Problem:** The bundle leaves the coding style for sums over coordinates open.  
   **Module's choice:** Uses inline list comprehensions and explicit nested `for` loops throughout (e.g., building the rank-μ outer-product term with double-indexed loops). No private helpers are defined.

3. **Bundle section: Architecture – open choice "private helpers and their names"**  
   **Problem:** The bundle says this is an open choice but does not state whether any should exist.  
   **Module's choice:** Defines no private helper functions; all logic lives inside `tell` and `initial_state`.

4. **Bundle section: Architecture – open choice "the wording of error messages"**  
   **Problem:** The bundle explicitly leaves the wording open, yet UPD-1 through UPD-6 only require that `ValueError` is raised, not what message it carries.  
   **Module's choice:** Writes its own f-string messages (e.g., `"sigma must be positive, got {sigma}"`). These are untested and may differ from any reference implementation.

5. **Bundle section: Public contract – `tell` signature**  
   **Problem:** The public contract imports `StrategyParameters` in the type annotation but does not show it among the import statements at the top of the file. The generator must infer that this name comes from `cmaregen.parameters`.  
   **Module's choice:** Imports `StrategyParameters` from `cmaregen.parameters` alongside `strategy_parameters`, though only `StrategyParameters` is used in a type annotation.

6. **Bundle section: Public contract – `tell` signature**  
   **Problem:** The contract imports `Sequence` from `typing` but does not show it among the import statements at the top of the file. Same for `dataclass`.  
   **Module's choice:** Imports both `Sequence` from `typing` and `dataclass` from `dataclasses`, as well as `math`.

7. **Bundle section: Public contract – `tell` formula step 3**  
   **Problem:** The formula says "C^{−1/2} is B · diag(1/√d) · B^T" but does not specify what happens when an eigenvalue d_k is zero or negative (numerically it could be slightly negative). A naive `1/sqrt(d)` would fail.  
   **Module's choice:** Guards with `if ev > 0 else 0.0`, silently treating non-positive eigenvalues as contributing nothing to the inverse square root. This prevents a crash but may produce an incorrect C^{−1/2} if the covariance has become slightly indefinite due to accumulated floating-point error, and it is not documented in any intent item.

8. **Bundle section: Public contract – `tell` formula step 4 (hsig)**  
   **Problem:** The denominator of the hsig ratio, `1 − (1−cs)^{2·evaluations/popsize}`, can be zero when evaluations = 0 or cs = 0. The bundle does not say what to do in that case.  
   **Module's choice:** Checks `if denominator > 0` and falls back to `hsig_check = False`, meaning hsig is forced to 0 when the denominator is zero. This prevents a division-by-zero but the fallback behaviour is unspecified by the bundle.

9. **Bundle section: UPD-6 (argument-errors) vs Public contract – `tell` validation**  
   **Problem:** The intent says "solutions or fitness values whose number or length does not fit the parameters" raise ValueError, and the provenance decision says a function that combines sequences raises ValueError when lengths do not fit. However, the module performs four separate validations (dimension match between parameters and state, solution count vs popsize, fitnesses count vs solutions count, each solution's length). The bundle does not prescribe which checks are in this module versus delegated to `new_mean` or other callees.  
   **Module's choice:** Performs all four checks eagerly at the top of `tell`, before any computation. This is more defensive than strictly necessary (some checks overlap with what `new_mean` would do), but it ensures early, clear error messages.

10. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The covariance update formula says "sum(p.weights[k] · d_k · d_k^T) / s²" where the sum runs over the p.mu best solutions and d_k is "the solution of rank k minus m." The symbol m in "minus m" could refer to the old mean or the new mean. The bundle does not disambiguate.  
    **Module's choice:** Uses `mean_list` (the new mean returned by `new_mean`) as the subtraction target for d_k. This matches pycma/purecma convention but is an interpretation of an ambiguous formula.

11. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The formula does not mention symmetrisation of the covariance matrix after the update, yet UPD-5 requires symmetry and the State docstring says "It is symmetric." Floating-point arithmetic on a non-symmetric computation could break this.  
    **Module's choice:** Explicitly symmetrises by averaging C[i][j] and C[j][i] for all i < j after building the matrix. This is an extra step not called for in the formula but required by the invariant.

12. **Bundle section: UPD-2 – "changes neither the old one nor the solutions"**  
    **Problem:** The module mutates `state.covariance` rows by converting them to lists (`old_cov = [list(row) for row in state.covariance]`). Since State is frozen and covariance rows are tuples, this is safe. But the bundle does not explicitly require that input sequences (solutions, fitnesses) are left unmodified by `tell`; UPD-2 says "the solutions" are unchanged, which could mean either the sequence objects or their contents.  
    **Module's choice:** Creates new lists from the solutions when building d_k (`sol = [float(v) for v in ranked_solutions[k][0]]`) and never modifies the input sequences in place. This satisfies UPD-2 but is not explicitly required by any formula in the bundle.

13. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The module re-ranks solutions with its own `sorted(zip(solutions, fitnesses), key=lambda pair: pair[1])[:parameters.mu]` instead of importing and using `cmaregen.recombination.ranked`. The bundle lists `recombination` as a dependency but the public contract for `tell` does not prescribe whether to use `ranked` or sort independently.  
    **Module's choice:** Sorts locally by fitness value (ascending). This duplicates what `ranked` would do and could diverge in tie-breaking behaviour: Python's `sorted` is stable, so ties preserve input order (same as `ranked`), but the module does not rely on this contract.

14. **Bundle section: Architecture – depends_on**  
    **Problem:** The bundle says update may import from linalg, parameters and recombination. The module imports only three names from linalg (`dot`, `eigh`, `eye`, `minus`), one type and one function from parameters (`StrategyParameters`, `strategy_parameters`), and one function from recombination (`new_mean`). It does not import `ranked` or any other name that might be available.  
    **Module's choice:** Imports a minimal set of names. The unused import of `strategy_parameters` (the factory function) is present in the import line but never called; only `StrategyParameters` is used for the type annotation.

15. **Bundle section: Public contract – `tell` formula step 7**  
    **Problem:** The sigma update uses `min(1, ...)` as a cap on the exponent. The bundle does not say whether there should also be a floor (e.g., preventing sigma from shrinking too much), or whether negative exponents are allowed without bound.  
    **Module's choice:** Implements exactly what the formula says: `s * exp(min(1.0, ...))`. No lower cap is applied; the exponent can be arbitrarily negative, allowing sigma to shrink by an arbitrary factor in one step.

16. **Bundle section: Public contract – `tell` formula step 4**  
    **Problem:** The hsig condition uses `evaluations / p.popsize`, which equals the total number of steps taken so far (including the current one). The bundle does not specify whether this should be integer division or float division, nor whether it should count steps or evaluations. Since popsize is an int and evaluations grows by popsize each step, the ratio is always an integer in practice.  
    **Module's choice:** Computes `factor = evaluations / parameters.popsize` using Python 3 true division (producing a float). The subsequent exponentiation `(1 - cs) ** (2 * factor)` uses this float. Since the result is mathematically an integer, this produces the correct value but relies on floating-point exactness for small integers.

17. **Bundle section: Public contract – `tell` formula step 3**  
    **Problem:** The module computes C^{−1/2} · y via three separate matrix-vector multiplications (B^T · y, then scale by 1/√d, then B · result). This requires two calls to `dot`. The bundle's formula shows this as a single product but does not prescribe the implementation.  
    **Module's choice:** Uses two calls to `dot` with an intermediate scaling step. This is correct but introduces two function-call overheads and two intermediate lists that are not required by any intent item.

18. **Bundle section: Architecture – convention "numbers are Python floats"**  
    **Problem:** The bundle says numbers should be Python floats, but does not specify whether `initial_state` should convert integer inputs to floats or preserve them. The test checks `type(state.mean[0]) is float`, requiring conversion.  
    **Module's choice:** Explicitly converts every element of `start` with `float(value)` and casts sigma with `float(sigma)`. This satisfies the type check in the evaluation but adds work that the bundle does not prescribe as an intent item (it is implied by UPD-1's "with floats in tuples").

19. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The covariance update divides d_k · d_k^T by s² (the old sigma squared). The module implements this as `/(state.sigma ** 2)` inside the double loop, computing the division once per element rather than factoring it out. This is correct but potentially less efficient and could accumulate different floating-point rounding depending on whether the division is applied to each term or to the sum.  
    **Module's choice:** Divides each individual outer-product contribution by s² within the accumulation loop: `parameters.cmu * wk * d_k[i] * d_k[j] / (state.sigma ** 2)`. This differs from factoring out `1/s²` as a common multiplier, which could produce slightly different last-bit results.

20. **Bundle section: Public contract – `tell` return type**  
    **Problem:** The module returns `mean=tuple(mean_list)` where `mean_list` is already a list returned by `new_mean`. The conversion to tuple is required by the State type annotation, but the bundle does not explicitly state that `tell` must convert lists to tuples in its return value. UPD-2 says "its vectors and the rows of its matrix are tuples."  
    **Module's choice:** Converts all sequences to tuples: `mean`, `path_sigma`, `path_c`, and each row of `covariance`. This is consistent with UPD-2 but involves extra conversion work not shown in any formula.

21. **Bundle section: Public contract – `tell` formula step 5**  
    **Problem:** The path_c update uses the new mean's displacement y = mean − m, not C^{−1/2} · y. This is correct per the standard CMA-ES formulation but could be confused with step 3 which uses z = C^{−1/2} · y. The bundle does not warn about this distinction or explain why path_sigma uses z while path_c uses y directly.  
    **Module's choice:** Follows the formulas literally: path_sigma is updated with z, path_c with y. No additional explanation or safeguard is provided.

22. **Bundle section: UPD-1 – initial_state validation**  
    **Problem:** The bundle says "a step size that is not positive raises ValueError" but does not specify whether NaN should raise an error (NaN > 0 evaluates to False in Python, so the check `not sigma > 0` catches it). The module also does not validate that start contains actual numbers.  
    **Module's choice:** Uses `if not sigma > 0`, which catches zero, negative values and NaN. This is a reasonable interpretation of "not positive" but the bundle does not specify NaN handling.

23. **Bundle section: Public contract – module docstring**  
    **Problem:** The bundle says the module docstring should be `"""The state of a CMA-ES and its update from the points of one step."""` and includes `from __future__ import annotations`. The module reproduces both, but the bundle does not explain why `annotations` is needed (presumably for forward references in type hints with Python 3.9 compatibility, though the convention says Python ≥ 3.13 where this is unnecessary).  
    **Module's choice:** Includes `from __future__ import annotations`, matching the public contract exactly even though it may be redundant on Python 3.13.

24. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The covariance update uses `(1 - c1a - p.cmu)` as the coefficient for the old C. If c1a + cmu > 1, this would be negative, potentially making C indefinite. The bundle does not discuss whether parameters should guarantee positive definiteness or whether the module should enforce it.  
    **Module's choice:** Computes the coefficient as-is without any clamping or enforcement of positive definiteness. UPD-5 says the covariance "is symmetric and positive definite" but this is an invariant that holds for correct default parameters, not something the module enforces.

25. **Bundle section: Public contract – `tell` formula step 4**  
    **Problem:** The hsig check uses a strict less-than comparison (`<`). The bundle's formula says "is smaller than," confirming this, but does not address what happens when the ratio equals exactly the threshold (2 + 4/(N+1)). In floating-point arithmetic this boundary case is unlikely but unspecified.  
    **Module's choice:** Uses `<` (strict), so hsig is 0 when the ratio equals the threshold exactly. This matches the formula literally.

26. **Bundle section: Public contract – `tell` return**  
    **Problem:** The module does not validate that the resulting covariance matrix is positive definite or symmetric after the update, even though UPD-5 requires these properties. It relies on the symmetrisation step and on correct parameters to maintain positive definiteness.  
    **Module's choice:** Performs no post-hoc validation of the new state beyond what the formulas produce plus explicit symmetrisation. Positive-definiteness is assumed, not enforced.

27. **Bundle section: Public contract – `tell` formula step 3**  
    **Problem:** The eigendecomposition is performed on every call to `tell`. In pycma/purecma, the eigendecomposition may be deferred or cached across steps. The bundle's provenance decision says "the delayed eigendecomposition" is left out, but does not explicitly state that it should happen every step.  
    **Module's choice:** Performs a full eigendecomposition on every call to `tell`, with no caching or deferral. This matches the provenance decision to omit the delay but may be slower than necessary for large dimensions (though the bundle assumes at most ~10 coordinates).

28. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The module uses `parameters.cmu` in the rank-μ term accumulation, matching the formula. However, `StrategyParameters` has a field called `cmu` (lowercase) while the formula uses `p.cmu`. These are the same value but the naming inconsistency between the dataclass field and the docstring notation could cause confusion.  
    **Module's choice:** Uses `parameters.cmu` consistently throughout, matching both the dataclass field name and the formula.

29. **Bundle section: Architecture – convention "a function returns new lists or tuples and changes no argument"**  
    **Problem:** The module creates intermediate mutable lists (e.g., `covariance_matrix`, `new_path_sigma`) during computation but converts them to immutable tuples only in the return statement. During the computation, these are plain lists that could theoretically be mutated by a buggy helper function. The bundle does not require immutability of intermediates.  
    **Module's choice:** Uses mutable lists for all intermediate computations and converts to tuples only at the boundary (the returned State). This is efficient but means the internal representation differs from the public contract during computation.

30. **Bundle section: Public contract – `tell` formula step 6**  
    **Problem:** The module builds the rank-μ update by iterating over `range(parameters.mu)` and indexing into `ranked_solutions[k]`. If `parameters.mu` exceeds the number of available solutions (which should not happen given validation), this would raise an IndexError. The bundle does not specify whether this is a valid concern.  
    **Module's choice:** Assumes mu ≤ popsize (guaranteed by `strategy_parameters` where mu = popsize // 2) and trusts the earlier validation that len(solutions) == parameters.popsize. No additional guard is added.
