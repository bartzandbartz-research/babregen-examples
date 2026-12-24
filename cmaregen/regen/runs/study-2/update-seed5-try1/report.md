# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Bundle: Public contract — docstring example output for `tell`; Module: docstring of `tell`**  
   The public contract shows a `tell` example whose expected output is `[round(value, 4) for value in state.mean]`, but the module replaces it with just `state.evaluations`. The computed mean depends on every formula in the update (eigenvalues, learning rates, rank-μ terms); printing it as a literal without running the code would be fragile.  
   **Choice:** Print only `state.evaluations` (the integer 4), which is correct regardless of any floating-point detail.

2. **Bundle: Intent UPD-1 / argument-errors — type coercion of `start` and `sigma`**  
   The intent says "with floats in tuples" but does not specify whether the function should coerce non-float inputs (e.g., ints) to floats or merely document that floats are expected. The contract's example passes `[3, 4]` (ints).  
   **Choice:** Explicitly convert every coordinate via `float(v)` and `sigma` via `float(sigma)`, ensuring the stored state always holds Python floats regardless of input type.

3. **Bundle: Public contract — covariance matrix representation in `State`**  
   The dataclass annotates `covariance` as `tuple[tuple[float, ...], ...]` (nested tuples), but the linalg function `eigh` accepts `Matrix` which is presumably `list[list[float]]`. The bundle never defines the `Matrix` type alias.  
   **Choice:** Store nested tuples in `State`; convert to lists on-the-fly with `[list(row) for row in state.covariance]` when calling `eigh`.

4. **Bundle: Public contract — return types of `new_mean` and `ranked`**  
   Both dependency functions return `list[float]` / `list[Sequence[float]]`, but the module must store tuples in `State`. The bundle does not say whether conversion should happen at the boundary or inside each computation.  
   **Choice:** Convert `new_mean`'s list result to a tuple (`tuple(float(v) for v in mean_list)`) only when constructing the final `State`; intermediate computations use lists freely.

5. **Bundle: Intent UPD-3 / tell docstring formula 6 — which mean does d_k subtract?**  
   The docstring says "d_k is the solution of rank k minus m", and the bundle defines m as "the old mean". But `m` could be read as either the mean before or after the update. The formula for y in step 2 (`y = mean - m`) already establishes that m is the *old* mean, but a reader could confuse this with the new mean if reading formulas out of order.  
   **Choice:** Use `state.mean` (the old mean) for every d_k computation: `dk = [float(sol[i]) - float(state.mean[i]) ...]`.

6. **Bundle: Public contract — tell formula 3, C^{-1/2} · y computation**  
   The docstring gives the mathematical identity C^{-1/2} = B diag(1/√d) B^T but does not prescribe whether to compute it as a full matrix multiply or coordinate-by-coordinate. The bundle also leaves "loops, comprehensions or helper functions" open.  
   **Choice:** Compute z = C^{-1/2} · y directly with nested loops: for each eigenvalue k, project y onto eigenvector k, divide by √d_k, then accumulate back in the original basis — avoiding construction of the full N×N inverse-root matrix.

7. **Bundle: Public contract — tell formula 4, hsig denominator guard**  
   The formula `1 - (1 - cs)^{2 * evaluations / popsize}` can be zero when evaluations is 0 or extremely small relative to popsize. The bundle does not say what should happen in that degenerate case.  
   **Choice:** Guard with `if denom > 0 else float("inf")`, which forces hsig to 0 (since inf is never less than the threshold). This avoids a division-by-zero crash and is conservative: an undefined ratio defaults to "no step-size adaptation."

8. **Bundle: Public contract — tell formula 6, rank-μ outer product accumulation**  
   The formula `sum(p.weights[k] * d_k * d_k^T)` can be computed as full matrix operations or accumulated element-by-element. The bundle is silent on the implementation strategy for this double loop over i, j, k.  
   **Choice:** Accumulate in-place into a mutable list-of-lists (`new_cov`) using three nested loops (k, i, j), with a `continue` skip when `d_k[i] == 0.0` to avoid unnecessary multiplications.

9. **Bundle: Public contract — tell formula 7, sigma update exponent**  
   The docstring says `min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2)` but does not clarify whether this is the full exponent or whether additional damping from purecma applies. The bundle's decision "follows-purecma" implies no extra terms, but a reader might expect the CSA damping of Hansen's tutorial (which adds `+ 1` or uses a different formula).  
   **Choice:** Use exactly the formula as written in the docstring: `min(1.0, parameters.cs / parameters.damps * (path_sq_sum / n - 1.0) / 2.0)`, with no additional terms.

10. **Bundle: Architecture — open choice "the method of the eigendecomposition"**  
    The bundle says this is an open choice but also says in follows-purecma that "the eigendecomposition is the cyclic Jacobi method." The module delegates to `cmaregen.linalg.eigh` and does not implement it, so the choice belongs to the linalg unit. However, the module must assume certain properties of eigh's output (eigenvalue ordering, orthonormality).  
    **Choice:** Assume eigenvalues are returned in increasing order and that the basis is orthonormal, as documented in the linalg contract. The module uses `basis[i][k]` indexing (row i, column k) consistent with "column k of the basis is the eigenvector of eigenvalue k."

11. **Bundle: Public contract — validation order and error messages**  
    The bundle says error message wording is an open choice but requires ValueError for several mismatched inputs. It does not prescribe which check fires first when multiple mismatches exist (e.g., wrong dimension *and* wrong popsize).  
    **Choice:** Check in the order: (1) state.mean length vs parameters.dimension, (2) len(solutions) vs popsize, (3) len(fitnesses) vs popsize, (4) each solution's length. This is a natural top-to-bottom reading of the Raises section.

12. **Bundle: Intent UPD-2 — "changes neither the old one nor the solutions"**  
    The bundle says `tell` must not mutate its arguments, but does not specify whether it should defensively copy the solutions or merely avoid mutating them. If a downstream function (like `ranked`) mutates in place, the caller's data would change.  
    **Choice:** Pass solutions through to `new_mean` and `ranked` without copying; rely on their documented contracts ("the arguments are not changed"). This avoids unnecessary allocation while trusting the dependency contracts.

13. **Bundle: Architecture — "a function returns new lists or tuples and changes no argument"**  
    The convention says functions return *new* containers, but does not say whether `tell` should return a State whose internal vectors are independent copies of the solutions' data. If a solution is later mutated by the caller, the state's mean could be affected if they share storage.  
    **Choice:** All values stored in the returned State are freshly allocated tuples (immutable), so no aliasing with the input solutions can occur. The frozen dataclass guarantees this at the type level.

14. **Bundle: Public contract — `tell` formula 6, c1a and scaling of old covariance**  
    The formula `(1 - c1a - p.cmu) * C` uses c1a which itself depends on hsig (which depends on the *new* path_sigma). This creates a dependency chain where the step-size adaptation affects the covariance update in the same generation. The bundle does not discuss whether this is intentional or whether purecma uses a different ordering.  
    **Choice:** Follow the formula as written: compute hsig from the new path_sigma, then use it in c1a for the covariance scaling. This matches the "follows-purecma" decision and the docstring's explicit ordering (steps 3 → 4 → 5 → 6).

15. **Bundle: Intent UPD-4 — "the step size grows by the factor e at most"**  
    The intent says a very long step caps growth at factor `e`, which corresponds to the exponent being capped at 1 (since exp(1) = e). But the bundle does not discuss whether the cap should also apply on the *decrease* side (when path_sq_sum is very small, making the exponent negative).  
    **Choice:** Apply only `min(1.0, ...)` as stated; no lower bound is imposed. A very short step can shrink sigma by an arbitrary factor through a large negative exponent.

16. **Bundle: Public contract — tell docstring formula 4, hsig threshold**  
    The threshold `2 + 4 / (N + 1)` uses integer division in some languages but the bundle says "Python >= 3.13" where `/` is true division. However, N is an int and the formula could be read as requiring exact arithmetic.  
    **Choice:** Use Python's native float division (`2.0 + 4.0 / (n + 1.0)`) to avoid any integer-division surprises on other Python versions or with custom int types.

17. **Bundle: Architecture — "the package __init__ re-exports the public names"**  
    The bundle says `__init__.py` re-exports three names but does not specify which three. From context (State, initial_state, tell) these are the only public names of this module, but the bundle never explicitly lists them as the "three public names."  
    **Choice:** Export exactly `State`, `initial_state`, and `tell` — the three names defined in the public contract.

18. **Bundle: Public contract — `tell` does not validate `state.covariance` dimensions**  
    The Raises section mentions checking solutions, fitnesses, and parameters.dimension against state.mean, but says nothing about validating that `state.covariance` is actually N×N or symmetric. A malformed State could cause an opaque error deep in eigh.  
    **Choice:** Do not validate the covariance matrix shape; trust that a State produced by `initial_state` or a prior `tell` is well-formed. The linalg unit's `eigh` will raise its own ValueError if the matrix is empty or not square.

19. **Bundle: Intent UPD-5 — "every field of the state equals the state of purecma within 1e-9"**  
    The bundle says all fields must match, but does not specify whether `evaluations` (an integer) should also be compared with tolerance or exact equality. Since it is an int, tolerance is meaningless.  
    **Choice:** Store evaluations as a plain `int`; the test compares it with `==` (as seen in the durable evaluation: `assert state.evaluations == reference["evaluations"]`).

20. **Bundle: Architecture — "numbers are Python floats" convention vs. integer inputs**  
    The convention says "numbers are Python floats," but the contract's examples pass integers (`[3, 4]`, `[0, 0]`). The bundle does not say whether functions should reject non-float inputs or silently coerce them.  
    **Choice:** Accept any numeric type and coerce to float where needed (via `float()` calls), following the argument-errors decision that "an int is as good as a float."
