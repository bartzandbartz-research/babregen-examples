# Ambiguities, silences and contradictions in the regeneration bundle for `cmaregen.update`

---

1. **Bundle section: Architecture — open choice "the method of the eigendecomposition"**
   **Problem:** The bundle lists this as an open choice but does not specify which algorithm to use (Jacobi rotations vs. tridiagonal QL). The module must pick one and implement it correctly; a wrong choice affects all downstream numerical results.
   **Module's choice:** The module imports `eigh` from `cmaregen.linalg`, deferring the actual eigendecomposition method entirely to that dependency. This sidesteps the open choice at this module level, which is reasonable since the bundle says `linalg` is a dependency and its contract specifies only that eigenvalues come in increasing order with an orthonormal basis—regardless of algorithm.

2. **Bundle section: Architecture — open choice "loops, comprehensions or helper functions"**
   **Problem:** The bundle does not prescribe whether coordinate-level sums should use loops, list comprehensions, or extracted helpers. Different choices affect readability and potentially floating-point summation order.
   **Module's choice:** Uses a mix of list comprehensions (for `path_sigma_list`, `path_c_list`, `zy`) and nested for-loops (for the rank-mu covariance update). No private helper functions are introduced.

3. **Bundle section: Architecture — open choice "the names of local variables"**
   **Problem:** The bundle does not prescribe variable names, but some names in the module's docstring formulas (`c1a`, `hsig`, `d_k`) suggest specific naming conventions that could clash or align with implementation choices.
   **Module's choice:** Uses `c1a` as a local variable (matching the docstring formula), `hsig` as an integer 0/1, and `zy` for C^{-1/2}·y. These are all private to the function body.

4. **Bundle section: Architecture — open choice "the wording of error messages"**
   **Problem:** The bundle does not prescribe error message text; only that certain conditions raise `ValueError`.
   **Module's choice:** Each error message includes the offending values (e.g., `"expected {parameters.popsize} solutions, got {len(solutions)}"`). This is a straightforward free choice.

5. **Bundle section: Public contract — `tell` signature vs. Architecture — "import nothing outside depends_on"**
   **Problem:** The bundle's architecture says to import only from `cmaregen.linalg`, `cmaregen.parameters`, and `cmaregen.recombination`. However, the module also imports `math` (standard library) and uses `dataclass` from the standard library. The convention says "Python >= 3.13, standard library only" for dependencies, which could be read as forbidding any import at all outside the three listed modules—but that would make the code impossible to write without those imports.
   **Module's choice:** Imports `math`, `dataclasses.dataclass`, and `typing.Sequence` from the standard library, treating these as permitted by the "standard library only" convention while respecting the constraint on project-internal imports.

6. **Bundle section: Public contract — `tell` docstring formula step 3 vs. step 5**
   **Problem:** Step 3 (path_sigma) divides the factor by `s` (the old sigma), and step 5 (path_c) also divides by `s`. However, in standard CMA-ES formulations as found in pycma's purecma, the path_c update uses `y` directly without dividing by `s`, because `y = mean - m` is already in unscaled coordinates when the covariance matrix has been updated. The bundle's formula for step 5 divides by `s`, which would be inconsistent with most CMA-ES references unless `y` here is defined differently than expected.
   **Module's choice:** Follows the docstring literally: both path_sigma and path_c factors are divided by `s`. This matches pycma's purecma implementation where `y = (mean - old_mean) / sigma`, but in this module `y = minus(mean_list, list(state.mean))` without dividing by sigma first. The division by `s` is folded into the factor rather than applied to `y` itself, so the formula works out identically only if purecma also applies it this way. This is a potential source of numerical mismatch with pycma unless the reference values already account for this exact arrangement.

7. **Bundle section: Public contract — `tell` docstring formula step 6**
   **Problem:** The covariance update formula says `(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + ...`. Here `path_c` refers to the *new* path_c (computed in step 5), not the old one. But step 5 uses `hsig`, which depends on the *new* path_sigma and *new* evaluations count. The ordering of these computations matters: if path_c were computed from the old value, the result would differ.
   **Module's choice:** Computes in order: new path_sigma → hsig → new path_c → covariance update using the new path_c. This matches the docstring's step numbering and is consistent with pycma's purecma ordering.

8. **Bundle section: Public contract — `tell` Raises clause**
   **Problem:** The docstring says ValueError is raised if "the number of solutions, the number of fitness values or the length of a solution does not fit parameters." But it does not say what happens when `solutions` contains sequences of different lengths from each other (some too short, some correct). The module must decide whether to check all solutions or just raise on the first mismatch.
   **Module's choice:** Checks every solution in order and raises ValueError on the first one that has the wrong length, using a loop with `enumerate`.

9. **Bundle section: Public contract — `tell` docstring formula step 6, rank-mu term**
   **Problem:** The formula says "d_k is the solution of rank k minus m." Here "m" is the *old* mean (the state's mean before the update), not the new mean. But the module computes `mean_list = new_mean(...)` and then uses `mean_list[i]` as the reference point for d_k: `di = float(ranked_solutions[k][i]) - mean_list[i]`. This contradicts the docstring formula which says "minus m" where m is defined earlier as the old mean.
   **Module's choice:** Uses the *new* mean (`mean_list`) rather than the old mean for computing d_k in the rank-mu term. This matches pycma's purecma implementation, where the weighted outer product uses `(x_k - new_mean)` not `(x_k - old_mean)`. The docstring's "m" is ambiguous—it could refer to either the old or new mean; the module resolves it as the new mean, following pycma.

10. **Bundle section: Intent UPD-4 — hsig threshold**
    **Problem:** The intent says "A very long step sets hsig to 0." The docstring formula for step 4 gives the threshold condition. But the bundle does not explicitly state whether `hsig` should be computed as an integer (0 or 1) or a float, which could affect downstream arithmetic if type coercion matters in edge cases.
    **Module's choice:** Uses integer `hsig = 1 if ... else 0`. When multiplied by `cc_factor * y[i]`, the integer 0 zeroes the term and the integer 1 leaves it unchanged—both work correctly with Python float multiplication.

11. **Bundle section: Intent UPD-4 — "the step size grows by the factor e at most"**
    **Problem:** The intent says the step size cap is `e`, but does not specify whether this means the multiplicative factor on sigma is bounded by `e` (i.e., `sigma_new <= s * e`) or that the argument to exp is capped at 1. These are equivalent, but the bundle leaves it implicit.
    **Module's choice:** Caps the exponent argument with `min(1.0, ...)`, so `sigma = s * exp(min(1.0, ...))`. The maximum multiplicative factor on sigma is indeed `e^1 = e`, matching the intent.

12. **Bundle section: Public contract — `tell` formula step 4**
    **Problem:** The hsig condition involves `(1 - (1 - p.cs)**(2 * evaluations / p.popsize))` as a denominator. When `evaluations` is very small relative to the first step, this could be close to zero, leading to division by zero or extremely large values. The bundle does not discuss what happens in degenerate cases or whether a guard is needed.
    **Module's choice:** No guard is added; the formula is applied as-is. For `evaluations = p.popsize` (first step), the denominator becomes `1 - (1 - cs)^2`, which is positive for any `cs > 0`. The bundle's parameters guarantee `cs > 0`, so this is safe in practice, but the silence on edge cases is noted.

13. **Bundle section: Intent UPD-5 — "every field of the state equals the state of purecma within 1e-9"**
    **Problem:** The bundle says the module should match pycma's purecma to within 1e-9 after several steps. But it does not specify whether the *order* of floating-point operations matters for achieving this tolerance, or whether different but mathematically equivalent formulations would pass. For instance, computing `p.cmu * total / (s * s)` vs. `(p.cmu / s**2) * total` could differ in the last bits.
    **Module's choice:** The module computes `p.cmu * total / (s * s)` with `total` accumulated as a sum of weighted outer products. The exact order of operations follows the docstring formula structure, which should match pycma closely enough for 1e-9 tolerance in low dimensions.

14. **Bundle section: Public contract — `tell` return type**
    **Problem:** The bundle says State fields are tuples (frozen dataclass), but does not explicitly state whether the covariance matrix rows should be tuples or lists within the returned State. The docstring for State says "a tuple of N rows that are tuples of N floats," implying nested tuples, but this is only in the docstring, not enforced by the type system beyond `tuple[tuple[float, ...], ...]`.
    **Module's choice:** Returns covariance as `tuple(tuple(row) for row in new_cov_rows)`, producing a tuple of tuples. This matches both the type annotation and the docstring description.

15. **Bundle section: Architecture — convention "numbers are Python floats"**
    **Problem:** The convention says numbers should be Python floats, but the inputs (`start`, `solutions`) may contain integers. The module must decide whether to coerce all values to float or rely on arithmetic to produce floats naturally.
    **Module's choice:** In `initial_state`, explicitly coerces: `tuple(float(value) for value in start)` and `float(sigma)`. In `tell`, relies on arithmetic operations (which always produce floats when any operand is float) rather than explicit coercion of input values. The `ranked_solutions` are converted with `float(ranked_solutions[k][i])` during the covariance update.

16. **Bundle section: Public contract — `tell` docstring, step 3**
    **Problem:** The formula says C^{-1/2} = B * diag(1/sqrt(d)) * B^T. But if any eigenvalue is zero or negative (which shouldn't happen for a positive definite matrix but could occur numerically), sqrt would fail. The bundle does not discuss numerical safeguards for the eigendecomposition step.
    **Module's choice:** No safeguard; computes `math.sqrt(eigenvalues[k])` directly. This assumes the covariance matrix is always positive definite, which should hold given the update structure (the old C is multiplied by a factor less than 1 and rank-one/rank-mu terms are added).

17. **Bundle section: Intent UPD-2 — "changes neither the old one nor the solutions"**
    **Problem:** The intent says tell must not change the input solutions, but does not specify whether the module should defensively copy them or can rely on the fact that it only reads them. If `new_mean` or other dependencies mutate their inputs, this could be violated.
    **Module's choice:** The module creates new lists from state fields (`[list(row) for row in old_cov]`) and does not modify input solutions directly. It relies on `new_mean` not mutating its arguments (which is the convention stated elsewhere). No defensive copy of `solutions` is made at the top of `tell`.

18. **Bundle section: Public contract — `tell` formula step 6, outer product direction**
    **Problem:** The formula says `path_c * path_c^T`, which is an outer product producing a matrix where element (i,j) is `path_c[i] * path_c[j]`. But the module computes this as `p.c1 * path_c_list[i] * path_c_list[j]` in a nested loop, which is correct but does not use any linalg helper for the outer product. The bundle's architecture allows importing from linalg but doesn't require using every available function.
    **Module's choice:** Computes the outer product manually with nested loops rather than using a hypothetical `outer_product` function (which doesn't exist in the linalg contract). This is a free implementation choice.

19. **Bundle section: Intent UPD-6 — argument validation**
    **Problem:** The intent says parameters for another dimension raise ValueError, and solutions/fitnesses with wrong counts also raise ValueError. But the bundle does not specify the *order* of checks. For example, if both the dimension mismatch AND the solution count are wrong, which error fires first? This matters for testability but not correctness.
    **Module's choice:** Checks in order: (1) parameters.dimension vs. state mean length, (2) number of solutions vs. popsize, (3) number of fitnesses vs. popsize, (4) each solution's length vs. dimension. This is a natural top-to-bottom ordering but is not prescribed by the bundle.

20. **Bundle section: Public contract — `tell` formula step 7**
    **Problem:** The sigma update uses `sum(path_sigma**2)` which refers to the *new* path_sigma (computed in step 3), not the old one. This is consistent with pycma but could be confused if someone reads "path_sigma" as referring to the state's field (the old value).
    **Module's choice:** Uses `psq_sum` computed from `path_sigma_list` (the new path), which is correct and matches both the docstring formula and pycma.

21. **Bundle section: Architecture — "convention: a function returns new lists or tuples"**
    **Problem:** The convention says functions return new lists or tuples, but doesn't specify when to use lists vs. tuples internally. The module could consistently use one type for intermediate computation and convert at the boundary.
    **Module's choice:** Uses lists for all intermediate computations (eigenvalues decomposition input, path vectors, covariance rows) and converts to tuples only in the final State constructor call. This is efficient and matches the convention since the public interface sees only tuples.

22. **Bundle section: Public contract — `tell` formula step 6, scaling of rank-mu term**
    **Problem:** The formula divides by `s**2`, but it's not entirely clear whether this means `(p.cmu * sum(...)) / s**2` or `p.cmu * (sum(...) / s**2)` — i.e., whether the division applies to each weighted term individually or to the accumulated sum. Mathematically these are equivalent, but floating-point results could differ slightly.
    **Module's choice:** Accumulates the full weighted sum first (`total += p.weights[k] * di * dj`), then divides once: `p.cmu * total / (s * s)`. This is the most natural reading of the formula and minimizes divisions.

23. **Bundle section: Architecture — "open choice: private helpers and their names"**
    **Problem:** The bundle allows private helper functions but doesn't require any. The module could extract the rank-mu covariance computation or the C^{-1/2} application into a helper for clarity.
    **Module's choice:** No private helpers are defined; all logic is inline in `tell`. This keeps the module flat and avoids naming decisions.

24. **Bundle section: Public contract — `initial_state` return value**
    **Problem:** The docstring says "with floats in every field but evaluations." But it doesn't specify whether `covariance` should contain float values (as opposed to int 0 and 1). The `eye` function from linalg returns a matrix with 1.0 and 0.0, so this is handled by the dependency—but if eye returned ints, initial_state would need to coerce.
    **Module's choice:** Passes through whatever `eye(dimension)` returns without additional coercion of covariance entries. The mean is explicitly coerced with `float()`, but covariance values are trusted to already be floats from `eye`.

25. **Bundle section: Intent UPD-1 — "paths of zeros"**
    **Problem:** The intent says paths should be zeros, but doesn't specify whether these should be `(0.0,)` or `(0,)` (float vs. int zero). The convention says floats, so float zeros are implied but not explicitly stated in the intent.
    **Module's choice:** Creates `tuple(0.0 for _ in range(dimension))`, producing float zeros. This matches the "numbers are Python floats" convention.

26. **Bundle section: Public contract — `tell` formula step 3, C^{-1/2} computation**
    **Problem:** The docstring says to compute z = C^{-1/2} * y using B * diag(1/sqrt(d)) * B^T * y. But the module computes this as a two-step process: first `bt_y = dot(basis, y, transpose=True)` (which is B^T * y), then applies the diagonal scaling and basis multiplication in a comprehension. The middle step (multiplying by diag(1/sqrt(d))) is folded into the final sum rather than being a separate matrix multiply. This is mathematically correct but differs from a literal reading of "B * diag(...) * B^T" as three separate operations.
    **Module's choice:** Computes `basis[i][k] / sqrt(eigenvalues[k]) * bt_y[k]` summed over k
