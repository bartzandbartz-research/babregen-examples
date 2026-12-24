# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Bundle section: Public contract / UPD-6 — validation of individual solution lengths**  
   The contract's `Raises` clause for `tell` says "If … the length of a solution does not fit `parameters`, or if `parameters.dimension` is not the length of `state.mean`." This implies per-solution length checks. However, UPD-6 itself and the provenance section on argument-errors ("The numbers inside a vector are not checked") could be read as disclaiming such checks entirely. The module's `_check_inputs` validates only aggregate counts (number of solutions, number of fitness values) and `parameters.dimension`, but never verifies that each individual solution has exactly `dimension` coordinates. It relies on downstream code (`new_mean`, arithmetic in `_update_covariance`) to raise if a length is wrong.

2. **Bundle section: Public contract / UPD-1 — validation of sigma for finiteness**  
   The contract says `initial_state` raises `ValueError` "If … `sigma` is not positive." A value like `float('inf')` is strictly positive but arguably not a valid step size. The module adds an explicit check via `math.isfinite(sigma_value)` before testing positivity, going beyond what the bundle literally specifies.

3. **Bundle section: Public contract / UPD-1 — conversion of start values to floats**  
   The contract says "with floats in every field but `evaluations`." It is ambiguous whether this means the function must coerce integer inputs (e.g., `[3, 4]`) into float tuples, or merely that the type annotation declares them as such. The module explicitly converts via `tuple(float(v) for v in start)` and creates a new tuple rather than aliasing the input sequence.

4. **Bundle section: Public contract / UPD-6 — validation of weights length**  
   Neither UPD-6 nor the provenance on argument-errors mentions checking that `len(parameters.weights) == parameters.mu`. The module adds this check in `_check_inputs`, which is a defensive measure not called for by any bundle item.

5. **Bundle section: Public contract, formula 4 — hsig factor at the first step**  
   The formula reads `(1 - p.cs)**(2 * evaluations / p.popsize)`. At the very first step, `evaluations` equals `p.popsize`, so the exponent is exactly 2 and the factor is `1 - (1-cs)^2 > 0`. But if a caller were to construct a state with `evaluations == 0` by hand (the bundle says "a function that advances them returns a new object," implying states can exist), the factor would be zero, causing division by zero. The module guards against this in `_compute_hsig` by returning 0 when the factor is ≤ 0 or when `square_path_sigma == 0`.

6. **Bundle section: Public contract, formula 4 — hsig comparison operator**  
   The bundle says hsig is 1 if the chi-squared statistic "is smaller than" `2 + 4/(N+1)`, implying strict inequality `<`. The module uses `chi < threshold` (strict), which matches. However, the boundary case where equality holds is not addressed anywhere in the bundle; the choice of strict vs. non-strict could matter for reproducibility against purecma.

7. **Bundle section: Public contract / UPD-2 — type of State fields**  
   The dataclass declares `mean`, `path_sigma`, and `path_c` as `tuple[float, ...]` and `covariance` as `tuple[tuple[float, ...], ...]`. The bundle says "its vectors and the rows of its matrix are tuples." However, it is ambiguous whether intermediate computations must also use tuples or may freely use lists. The module computes with lists throughout and converts to tuples only in the final `State` constructor call.

8. **Bundle section: Public contract, formula 6 — rank-mu term uses new mean**  
   The formula says "d_k is the solution of rank k minus m." The variable `m` was defined at the top as "the old mean," but in context of a CMA-ES step, subtracting the *new* weighted mean from each solution is what makes the rank-mu term correct. The module passes `mean_list` (the new mean) to `_update_covariance`, which subtracts it from each selected solution. If `m` were truly the old mean, every covariance entry would be wrong by a shift-dependent amount.

9. **Bundle section: Public contract — no check that solutions is non-empty or popsize ≥ 1**  
   The bundle says `strategy_parameters` requires `popsize >= 2`, so via normal usage this cannot arise. But the module does not guard against a hypothetical `popsize == 0` in `_check_inputs`; it would pass all checks and produce an empty rank-mu sum, yielding zero off-diagonal contributions silently.

10. **Bundle section: Architecture conventions — return types of helper functions**  
    The convention says "a function returns new lists or tuples." It is ambiguous whether private helpers should return lists or tuples. The module's helpers (`_identity`, `_inverse_sqrt_apply`, `_update_covariance`, `_symmetrize`) all return lists; only the public `initial_state` and `tell` convert to tuples at the boundary.

11. **Bundle section: Public contract, formula 7 — sigma update uses new path_sigma**  
    The bundle says "sum(path_sigma\*\*2)" in formula 7 for the step-size update. It is ambiguous whether this refers to the *new* path (computed in step 3) or the *old* path. Standard CMA-ES theory and purecma both use the new path. The module computes `square_ps` from `new_path_sigma_list`, matching standard practice, but the bundle's prose could be read either way.

12. **Bundle section: Public contract — eigh usage for C^{-1/2}**  
    The bundle says "With the eigenvalues d and the basis B of C, C\*\*(-1/2) is B * diag(1/sqrt(d)) * B^T." This presumes all eigenvalues are positive. If any eigenvalue were zero or negative (due to numerical drift over many steps), `math.sqrt` would fail or produce complex numbers. The bundle says nothing about clamping or guarding; the module does not guard either, relying on the algorithm's structure to keep C positive definite.

13. **Bundle section: UPD-5 — "every field of the state equals the state of purecma within 1e-9"**  
    This is a tolerance specification for tests, not for implementation. It does not tell the implementer what arithmetic ordering or precision guarantees are needed to achieve this. The module uses standard Python float operations without any special care (no `math.fsum`, no Kahan summation), relying on IEEE 754 double precision being sufficient.

14. **Bundle section: Public contract, formula 6 — symmetrization**  
    The covariance update `(1 - c1a - cmu) * C + c1a * path_c * path_c^T + ...` is mathematically symmetric by construction. It is ambiguous whether the implementer should enforce symmetry explicitly or trust the arithmetic. The module adds a `_symmetrize` helper that averages `M[i][j]` and `M[j][i]`, which is defensive but potentially masks bugs in other parts of the update.

15. **Bundle section: Public contract — ordering of steps within tell**  
    The numbered list (steps 1–7) implies a specific order of computation. In particular, step 3 computes the new `path_sigma` before step 4 computes `hsig`, and step 4 uses the *new* path for the chi-squared test. Step 5 then uses this hsig to compute `path_c`. The bundle is explicit about this ordering in formulas 4–5 ("it uses the new path"), but does not explicitly state that steps must be computed in sequence rather than in parallel or any order.

16. **Bundle section: Architecture — "import nothing outside depends_on"**  
    The module imports `math`, `dataclasses.dataclass`, and `typing.Sequence` from the standard library. The bundle says "standard library only" as a convention but does not enumerate which stdlib modules are allowed. The use of `math.isfinite` in `initial_state` (for the sigma check) is an addition beyond what the contract's Raises clause literally requires; it imports `math` for this purpose and also for `math.sqrt`, `math.exp`.

17. **Bundle section: Public contract, formula 6 — rank-mu term divided by s²**  
    The formula says "p.cmu * sum(p.weights[k] * d_k * d_k^T) / s\*\*2". It is ambiguous whether the division applies to the entire weighted sum or only to the last term. The module computes `cmu * rank_mu / sigma_sq` where `rank_mu` is already the full weighted sum, so the division applies uniformly—matching standard CMA-ES.

18. **Bundle section: UPD-4 — "A very long step sets hsig to 0"**  
    The bundle says this as an invariant but does not specify what threshold triggers it beyond formula 4. The module's `_compute_hsig` implements the chi-squared test from formula 4, and for sufficiently large steps the statistic exceeds `2 + 4/(N+1)`, setting hsig to 0. But the bundle also says "the step size grows by the factor e at most," which follows from `min(1, ...)` in formula 7 capping the exponent at 1 regardless of hsig—these are two independent mechanisms and the bundle presents them as if they were causally linked.

19. **Bundle section: Public contract — `tell` does not validate that the state's covariance is symmetric or positive definite**  
    The module passes the old covariance directly to `eigh`. If a caller constructed a non-symmetric matrix by hand, the result would depend on how `eigh` handles it (the linalg contract says "Of `matrix[i][j]` and `matrix[j][i]` the mean is used"). The bundle does not say whether `tell` should validate this precondition.

20. **Bundle section: Public contract — `_check_inputs` checks weights length but no other parameter consistency**  
    The module validates `len(parameters.weights) != parameters.mu`, which is an internal consistency check on the parameters dataclass that the bundle's provenance says "the class itself checks nothing." It is unclear whether this belongs in `tell`'s validation or should have been enforced at construction time by `strategy_parameters`.
