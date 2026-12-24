# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Bundle section: Public contract / Intent UPD-4 vs. pycma's actual behavior**  
   **Problem:** The docstring formula for `path_c` (step 5) reads `(1 - p.cc) * path_c + hsig * sqrt(...) / s * y`, which is a single arithmetic expression that always adds the rank-one term scaled by `hsig`. When `hsig = 0` this reduces to just `(1 - cc) * old_path_c`. But UPD-4 says "the path of the covariance matrix stays zero" when hsig is 0, and the test `test_a_very_long_step_stalls_the_path_of_the_covariance_matrix` asserts `state.path_c == (0.0, 0.0)` exactly. These are compatible only if pycma omits the entire update (keeping path\_c unchanged at its old value) when hsig is 0, not merely scaling by zero. The bundle never states this branching rule explicitly; it must be inferred from the test and the reference to pycma.  
   **Module's choice:** Branches on `hsig_value`: when true, applies the full formula including the rank-one term; when false, sets `new_path_c = [(1 - cc) * v for v in state.path_c]` with no additive term. The inline comment labels this "BUNDLE-CONFLICT."

2. **Bundle section: Architecture / Open choice — "the method of the eigendecomposition"**  
   **Problem:** The bundle lists as an open choice whether to use Jacobi rotations or tridiagonal QL for `eigh`. It never specifies which one to use here, and the module imports `eigh` from `cmaregen.linalg`, so the choice belongs to that dependency. However, the module itself calls `eigh` and then computes `1/sqrt(eigenvalue)` for every eigenvalue without guarding against zero or negative values. The bundle does not discuss what happens if a covariance matrix becomes singular or indefinite during optimization.  
   **Module's choice:** Assumes all eigenvalues are strictly positive (the UPD-5 test checks positive-definiteness but the module itself does not enforce it). Divides by `sqrt(eigenvalue)` unconditionally.

3. **Bundle section: Architecture / Open choice — "loops, comprehensions or helper functions"**  
   **Problem:** The bundle leaves this open but provides no guidance on whether the rank-mu outer-product accumulation should use an upper-triangle optimization (exploiting symmetry) or compute all N² entries independently. The module implements a partial optimization for the rank-mu term (accumulates only the upper triangle, then mirrors), but computes the full covariance assembly in a double loop without exploiting symmetry of `path_c * path_c^T` or `old_covariance`.  
   **Module's choice:** Optimizes the rank-mu accumulation with an upper-triangle loop and mirror step; does not optimize the final covariance assembly.

4. **Bundle section: Architecture / Open choice — "private helpers and their names"**  
   **Problem:** The bundle says nothing about whether a `_ranked` helper should exist in this module or whether `cmaregen.recombination.ranked` (which is listed as a dependency) should be called instead. Both the recombination contract and this module need to sort solutions by fitness; duplicating that logic is arguably wrong.  
   **Module's choice:** Defines its own private `_ranked` function rather than importing `ranked` from `cmaregen.recombination`, even though the bundle lists `cmaregen.recombination` as an allowed import.

5. **Bundle section: Public contract — `tell` docstring step 6**  
   **Problem:** The formula says `sum(p.weights[k] * d_k * d_k^T) / s**2`. It is ambiguous whether the division by `s**2` applies to each term inside the sum or to the whole sum. Mathematically they are equivalent, but numerically in floating point they can differ (dividing once at the end vs. dividing each outer product before accumulation). The bundle does not specify which order pycma uses.  
   **Module's choice:** Accumulates all `w_k * d_k * d_k^T` terms first, then multiplies by `1/sigma**2` once at the end (divides once after the full sum).

6. **Bundle section: Intent UPD-4 — hsig threshold**  
   **Problem:** The docstring formula for hsig uses `sum(path_sigma**2) / N / (1 - (1 - cs)**(2 * evaluations / popsize))`. When this denominator is zero or negative (e.g., if `evaluations` is 0 and `cs = 1`, giving `(1-1)^anything = 0`), the comparison is undefined. The bundle does not specify what to do in that edge case.  
   **Module's choice:** If the denominator is ≤ 0, sets `hsig_value = True` unconditionally (the else branch). This avoids a division-by-zero but is an arbitrary fallback the bundle never prescribes.

7. **Bundle section: Public contract — `tell` signature**  
   **Problem:** The bundle shows `tell(state, solutions, fitnesses, parameters)` with positional arguments only. It does not discuss whether any of these should be keyword-only or whether the order matters for consumers. The module matches the positional order exactly but does not add `*` to enforce it.  
   **Module's choice:** Accepts all four as positional-or-keyword parameters in the documented order, matching the contract signature verbatim.

8. **Bundle section: Architecture — "convention: numbers are Python floats"**  
   **Problem:** The bundle says "numbers are Python floats" but `initial_state` receives `start: Sequence[float]` which may contain ints (the test passes `[3, 4, 5]`). It is unclear whether the module should coerce to float or trust the caller. Similarly, `sigma` is typed as `float` but could arrive as an `int`.  
   **Module's choice:** Explicitly coerces every value in `start` and `sigma` to `float` inside `initial_state`, regardless of input type.

9. **Bundle section: Intent UPD-6 — error checking scope**  
   **Problem:** The bundle says parameters for a different dimension raise ValueError, and solutions/fitnesses whose number or length doesn't fit also raise ValueError. But it does not specify the order in which these checks should be performed (dimension first? count of solutions first?). A caller passing both wrong-dimension parameters and wrong-length solutions would get whichever error fires first.  
   **Module's choice:** Checks `parameters.dimension` against `state.mean` length first, then solution count against popsize, then fitness count against popsize, then each individual solution's length.

10. **Bundle section: Architecture — "depends_on"**  
    **Problem:** The bundle lists `cmaregen.recombination` as a dependency and the recombination contract exports both `ranked` and `new_mean`. It is ambiguous whether `tell` should use `ranked` from recombination or implement its own sorting. The module uses only `new_mean` from recombination (for computing the new mean) but sorts independently for the rank-mu term.  
    **Module's choice:** Imports `new_mean` from `cmaregen.recombination` but implements `_ranked` privately rather than using `ranked` from the same module, presumably to avoid a dependency on an internal detail of how ranked solutions are represented (list vs. sequence).

11. **Bundle section: Public contract — `tell` docstring step 3**  
    **Problem:** The formula for `path_sigma` divides by `s` (the old sigma), and the formula for `path_c` in step 5 also divides by `s`. But pycma's actual implementation may divide path\_sigma by sigma and then use that in hsig, while dividing path\_c by sigma separately. The bundle does not clarify whether both divisions use the same sigma or whether one uses a different scaling.  
    **Module's choice:** Both divisions use the old `state.sigma` (the sigma before this step), consistent with reading "s for the old step size" in the docstring preamble.

12. **Bundle section: Architecture — "open choice: the names of local variables"**  
    **Problem:** The bundle leaves variable naming entirely open, but certain names carry semantic weight for correctness review (e.g., whether `y` is truly the move of the mean or something else). The module must choose unambiguous names that make the correspondence to the formulas clear.  
    **Module's choice:** Uses `y` for the move of the mean (`new_mean - old_mean`), `z` for `C^{-1/2} y`, matching the docstring notation directly.

13. **Bundle section: Intent UPD-5 — tolerance**  
    **Problem:** The bundle says evaluations compare with a relative tolerance of 1e-9, but the module performs floating-point arithmetic whose accumulated error depends on operation order (especially in the rank-mu accumulation and the eigendecomposition-based `C^{-1/2}`). There is no guarantee that the module's arithmetic produces results within 1e-9 of pycma without careful ordering.  
    **Module's choice:** Uses straightforward double-precision arithmetic without any special compensation; relies on the test tolerance being sufficient for the natural floating-point differences to fall within bounds.

14. **Bundle section: Public contract — `tell` docstring step 6**  
    **Problem:** The formula says `d_k` is "the solution of rank k minus m" where `m` is the old mean. But it is ambiguous whether this means the old mean (before update) or the new mean (after computing step 2). In pycma's purecma, the rank-mu term uses the *new* mean as the reference point for `d_k`.  
    **Module's choice:** Uses `new_mean_vec` (the newly computed weighted mean from step 2) as the subtraction target for `d_k`, i.e., `d_k = ranked_solution[k] - new_mean`. The docstring says "m" which it defines as "the old mean," creating a potential discrepancy with pycma's actual behavior.

15. **Bundle section: Architecture — "convention: the state and the parameters are frozen dataclasses"**  
    **Problem:** The bundle says both are frozen, but `StrategyParameters` is defined in `cmaregen.parameters`, not here. The module imports it and uses its fields directly without copying. It is unclear whether the module should defensively copy parameter values or trust immutability.  
    **Module's choice:** Trusts that `StrategyParameters` is truly immutable (frozen dataclass) and reads its fields directly without defensive copies.

16. **Bundle section: Intent UPD-2 — "tell returns a new State and changes neither the old one nor the solutions"**  
    **Problem:** The bundle says solutions must not be changed, but does not specify whether `tell` should copy them internally or merely avoid mutating them. If a caller passes mutable lists as solutions, `tell` could accidentally mutate them through aliasing.  
    **Module's choice:** Creates new list copies of solutions in `_ranked` (`list(s) for ...`) and converts to float lists for arithmetic, ensuring the original solution sequences are never mutated.

17. **Bundle section: Architecture — "open choice: private helpers and their names"**  
    **Problem:** The bundle allows private helpers but does not specify whether they should be tested independently or only through public API tests. The module introduces `_ranked` as a private helper, making it part of the module's internal API surface without any contract guaranteeing its stability.  
    **Module's choice:** Defines `_ranked` with a leading underscore, documents it with a Google-style docstring, but does not export it or guarantee its interface beyond this module.

18. **Bundle section: Public contract — `tell` docstring step 7 (sigma update)**  
    **Problem:** The formula uses `min(1, ...)` which caps the exponent at 1, meaning sigma can grow by at most a factor of `e` per step. But the bundle does not discuss whether there should also be a lower cap or floor on how much sigma can shrink in one step. pycma may have asymmetric clamping that the docstring formula omits.  
    **Module's choice:** Implements exactly `min(1, ...)` as stated, with no additional lower bound on the exponent.

19. **Bundle section: Architecture — "convention: a vector is a sequence of numbers and a matrix a sequence of rows"**  
    **Problem:** The bundle says vectors are sequences but does not specify whether they should be lists or tuples internally during computation. Using lists for mutable accumulation and converting to tuples only at the end is one choice; using tuples throughout (and rebuilding on each update) is another. Performance differs significantly in high dimensions.  
    **Module's choice:** Uses `list` for all intermediate computations (accumulation, eigenvalue decomposition input), converts to `tuple` only when constructing the final `State`.

20. **Bundle section: Intent UPD-1 — "floats in tuples"**  
    **Problem:** The bundle says the initial state should have floats in tuples, but does not specify whether `sigma` itself must be stored as a float or merely accept an int that will be coerced later. The test checks `type(state.sigma) is float`, which means coercion must happen eagerly.  
    **Module's choice:** Coerces `sigma` to float with `float(sigma)` immediately upon receiving it, before storing in the State.
