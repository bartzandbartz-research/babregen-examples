# Ambiguities, silences and contradictions in the bundle

---

1. **Bundle section: Architecture — "open choice: private helpers and their names" / Provenance follows-purecma**  
   The recombination module exports a public `ranked` function that sorts solutions by fitness. The bundle never says whether `tell` should call it or implement its own ranking. The module defines a private `_ranked` helper instead of importing the public one, duplicating logic and creating a maintenance risk if the two diverge on tie-breaking or stability guarantees.

2. **Bundle section: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates"**  
   The bundle lists this as an open choice but does not constrain which linalg operations may be used inside `tell`. The module uses `dot` from linalg for matrix-vector products (B^T y and B z_eigen) but then writes raw Python loops for the rank-one outer product, the rank-mu sum, and several scalar reductions. No linalg function exists for an outer product or a weighted matrix sum, so the module is forced to write these loops; however, the bundle never acknowledges that the linalg API is incomplete for this purpose.

3. **Bundle section: Architecture — "convention: numbers are Python floats"**  
   The convention says every number is a float, yet `initial_state` receives integers in practice (e.g. `[3, 4]`). The module converts them with `float()` inside the tuple comprehension for `mean`, but passes the result of `eye(n)` directly into `covariance`. If `eye` ever returned ints instead of floats the convention would be violated silently; the bundle does not specify whether `initial_state` must defend against a non-float-returning `eye`.

4. **Bundle section: UPD-6 / Public contract — error checking in `tell`**  
   The Raises clause says ValueError is raised when "the number of solutions, the number of fitness values or the length of a solution does not fit parameters." It does not say whether these checks belong to `tell` itself or are delegated to downstream functions like `new_mean` (which has its own identical Raises). The module duplicates all four checks at the top of `tell`. If `new_mean` also validates, the same error is checked twice; if it does not, the contract is broken for callers that bypass `tell`.

5. **Bundle section: Public contract — `tell` docstring formula 3 vs. UPD-4**  
   The docstring writes the path_sigma update as `(1 - p.cs) * path_sigma + sqrt(...) / s * z`, using `path_sigma` without qualification for both old and new values. It is only clear from context that the right-hand side refers to the *old* path. A reader could interpret this as a self-referential definition. The module uses the old value correctly by iterating over `state.path_sigma`.

6. **Bundle section: UPD-4 — "A very long step sets hsig to 0"**  
   The intent says that with a very long step, hsig becomes 0 and "the path of the covariance matrix stays zero." This is only true when the old path_c is already zero (as in the first step from the identity). For later steps where path_c is non-zero, `(1 - p.cc) * path_c` would keep it alive even with hsig = 0. The intent overstates the effect; the module implements the formula correctly but does not guard against a caller expecting path_c to be exactly zero after any long step.

7. **Bundle section: Public contract — `tell` docstring formula 4 (hsig)**  
   The denominator of the hsig test is `1 - (1 - p.cs)^(2 * evaluations / popsize)`. When evaluations equals 0 this would be `1 - 1 = 0`, causing a division by zero. The bundle does not mention this edge case or prescribe what to do. The module adds a guard (`if denom > 0 and ...`) that silently sets hsig to 0 when the denominator vanishes, which is never exercised because evaluations is always ≥ popsize inside `tell`.

8. **Bundle section: Public contract — `dot` signature**  
   The linalg contract declares `def dot(matrix: Matrix, vector: Sequence[float], transpose: bool=False)` where `Matrix` appears as a type but is never defined in any visible contract or import list. The module passes `[list(row) for row in old_covariance]` (a `list[list[float]]`) to `dot`. It works because Python does not enforce type aliases at runtime, but the bundle leaves the type of `Matrix` ambiguous: it could be `Sequence[Sequence[float]]`, a type alias defined elsewhere, or simply `Any`.

9. **Bundle section: UPD-5 — "the covariance matrix … symmetric with strictly positive eigenvalues"**  
   The intent states this as an invariant that must hold after every step. No module code enforces it at runtime (no assertion, no check). If a numerical issue makes the covariance slightly indefinite, `math.sqrt` of a negative eigenvalue would raise rather than produce a useful error message. The bundle does not say whether `tell` should detect and report this or whether it is purely an expectation tested externally.

10. **Bundle section: Architecture — "open choice: the method of the eigendecomposition"**  
    The bundle leaves this open but says in follows-purecma that the Jacobi method replaces the tridiagonal method used by purecma. This implies the `eigh` function from linalg uses Jacobi, which may produce a different eigenvalue ordering or sign convention for degenerate eigenvalues than the tridiagonal method would. The module does not compensate for any such difference; it relies on `eigh` returning eigenvalues in increasing order as documented.

11. **Bundle section: Public contract — `tell` docstring formula 6**  
    The formula writes `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. The division by `s**2` is written outside the sum, implying it applies to the whole expression. However, since every term in the sum has the same denominator, this is mathematically equivalent to dividing each term individually. The module divides inside the inner loop (`/ s_sq`) for efficiency, which can introduce a slightly different floating-point rounding than dividing once after the sum.

12. **Bundle section: UPD-3 — "the mean is new_mean of the solutions"**  
    The intent says the new mean equals `new_mean(solutions, fitnesses, parameters)`. The module calls this function but then converts its result to a tuple via `tuple(float(v) for v in new_mean_vec)`. If `new_mean` already returns floats (as documented), the `float()` call is redundant; if it could return ints or other numerics, the conversion is necessary. The bundle does not specify whether `tell` must coerce types that dependencies are expected to provide.

13. **Bundle section: Public contract — `tell` docstring formula 7 (sigma)**  
    The formula uses `sum(path_sigma**2)` without specifying old or new path. Reading the context of formulas 4 and 5, it should be the *new* path. The module correctly uses the newly computed `sum_sq_ps`. However, a reader who processes the docstring sequentially might interpret "path_sigma" in formula 7 as referring to the field name on the returned State (which is indeed the new one), creating a circular dependency: the state contains sigma which depends on path_sigma which depends on z which depends on y which depends on mean which is set in the same step. The module resolves this by computing everything in order before constructing the final State, but the bundle never states that the update must be computed synchronously (all from old values) rather than sequentially (each sub-step feeding into the next).

14. **Bundle section: Architecture — "convention: a vector is a sequence of numbers and a matrix a sequence of rows"**  
    The convention says functions return new lists or tuples but does not say which. The module's `tell` returns a State whose fields are all tuples, while intermediate computations use lists. The bundle never specifies whether the boundary between list and tuple is observable from outside the module or whether it matters for equality testing.

15. **Bundle section: Architecture — "open choice: the wording of error messages"**  
    The module raises ValueError with f-string messages that include the actual values (e.g., `f"expected {parameters.popsize} solutions, got {len(solutions)}"`). The bundle says this is an open choice but does not constrain whether messages must be machine-parseable, localised, or match any reference implementation's wording.

16. **Bundle section: Public contract — `tell` Raises clause**  
    The docstring lists four conditions that raise ValueError. It does not mention what happens if `state.sigma` is zero or negative (which would cause a division by zero in the path updates). The bundle assumes sigma is always positive but never states whether `tell` should validate this precondition on its input state, relying instead on `initial_state` and the update formula to maintain the invariant.

17. **Bundle section: UPD-2 — "A state cannot be changed"**  
    The State dataclass is frozen, but its fields contain tuples of floats (immutable) and a tuple of tuples (also immutable). However, the module constructs `new_covariance` as a `list[list[float]]` internally before converting to tuples at the end. If an exception occurred during construction, no partial state would be visible—but the bundle does not discuss whether intermediate mutable structures are acceptable or whether they must be built immutably from the start.

18. **Bundle section: Provenance follows-purecma — "the order of the updates in one step"**  
    The provenance says cmaregen follows purecma's update order. The module computes y, then path_sigma, then hsig, then path_c, then covariance, then sigma—matching the docstring numbering. However, the bundle does not state whether this order is semantically required (i.e., whether using the new path_sigma in the hsig test vs. the old one would produce a different result). The module follows the order without commenting on its importance.

19. **Bundle section: Architecture — "allowed" imports**  
    The bundle says update may import linalg, parameters, and recombination. It also uses `math` (standard library) for `sqrt`, `exp`. The bundle's convention says "Python >= 3.13, standard library only" for dependencies, which could be read as prohibiting even stdlib imports in the module itself. The module imports `math` without issue, but the tension between "import nothing outside depends_on" and using stdlib is never resolved explicitly.

20. **Bundle section: Public contract — `_ranked` stability**  
    The recombination module's public `ranked` function documents that equal fitness values keep their original order (stable sort). Python's built-in `sorted` is stable, so the private `_ranked` in the module inherits this property. However, if `_ranked` were to diverge from `ranked` on tie-breaking (e.g., by using a different key or reversing), the covariance update would select different solutions for equal fitness values, producing a different state. The bundle never says whether this must match exactly.
