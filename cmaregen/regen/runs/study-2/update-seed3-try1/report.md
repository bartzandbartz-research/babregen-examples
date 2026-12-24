# Ambiguities, silences and contradictions in the bundle

---

**1. Rank-mu term: "measured from the mean before the step" vs. "minus *m*" where *m* is defined as the new mean.**

- **Bundle section:** UPD-4 says *"the weighted sum over the mu best points of the step measured from the mean before the step"*; the `tell` docstring (Public contract) defines *m* as the old mean and states in item 6 that *d_k* is "the solution of rank k minus **m**."
- **Problem:** UPD-4 appears to say the rank-mu differences should use the *old* mean, while the formula and its symbol definition both unambiguously use the *new* mean. The two statements contradict each other.
- **Module's choice:** Follows the formula: `diff = minus(solution, mean)` where `mean` is the new mean returned by `new_mean`. This matches purecma and passes the reference tests; UPD-4's "before" is disregarded as a wording error.

---

**2. Whether the rank-one outer product is added when hsig == 0.**

- **Bundle section:** The `tell` docstring formula (item 6) adds `p.c1 * path_c * path_c^T` unconditionally; UPD-4 says "the rank-one term is corrected."
- **Problem:** When hsig = 0 the module sets the factor to zero, so path\_c stays at its old value. If the old path\_c was non-zero (from a previous step), the unconditional formula would still add `c1 * path_c * path_c^T`, which UPD-4 may intend to suppress entirely. The bundle never states whether "corrected" means "zeroed out for this step only" or "the outer product is omitted."
- **Module's choice:** Adds the rank-one term unconditionally (`covariance[i][j] += p.c1 * path_c[i] * path_c[j]`). This matches purecma; UPD-4's description of a separate correction branch for hsig = 0 has no effect beyond what the formula already implies.

---

**3. Eigenvalue clamping in C^{-1/2}: threshold, and whether to clamp at all.**

- **Bundle section:** The `tell` docstring says C^{-1/2} is B diag(1/√d) B^T without mentioning any safeguard; UPD-5 requires strictly positive eigenvalues but does not prescribe a clamping method or threshold.
- **Problem:** Numerically, an eigendecomposition can return a very small negative or near-zero eigenvalue. Without clamping, `math.sqrt` would raise or produce garbage. The bundle is silent on whether to clamp and at what value.
- **Module's choice:** Clamps each eigenvalue to ≥ 1e-20 before taking its square root (`max(eigenvalue, 1e-20)`). This threshold appears nowhere in the bundle; it was chosen as a safe floor that does not distort well-conditioned matrices but prevents division by zero.

---

**4. `hsig` type: integer or boolean.**

- **Bundle section:** The docstring says hsig is 1 or 0 (integer); UPD-2 and the formula use it in arithmetic.
- **Problem:** In Python, `True` and `1` are interchangeable in multiplication but not in equality comparisons with tuples. If an evaluation compared `state.path_c == (0.0, 0.0)` after a step where hsig = 0, using boolean True/False internally could propagate into tuple fields if not cast carefully.
- **Module's choice:** Stores hsig as `int` (`hsig = int(...)`) and uses it in arithmetic where the distinction does not matter. The module never stores hsig directly in a State field; it only affects intermediate computations, so the type is invisible to callers.

---

**5. Division-by-zero guard for the denominator in `_h_significant`.**

- **Bundle section:** The docstring formula divides by `1 - (1-cs)^{2*evaluations/popsize}` but does not discuss what happens when this equals zero.
- **Problem:** On the very first call to `tell`, evaluations is `popsize` and the denominator is a small positive number, so it never reaches exactly zero in practice. But the bundle is silent about whether a guard is needed or what value hsig should take if the denominator is zero (or negative due to floating-point error).
- **Module's choice:** Returns False when the denominator equals 0.0. This is conservative (hsig = 0 means no rank-one update), but it was never tested and may never trigger in practice.

---

**6. Whether `initial_state` should import and use `linalg.eye`.**

- **Bundle section:** The Architecture lists linalg as an allowed dependency; the contract for `eye` exists; UPD-1 says "the identity as covariance matrix."
- **Problem:** The bundle does not require that `initial_state` call `linalg.eye`; it only requires the result to be the identity. A private helper or inline comprehension is equally valid.
- **Module's choice:** Defines a private `_eye` function rather than importing `eye`. This duplicates logic but avoids coupling `update.py` to linalg for one trivial use.

---

**7. Whether `tell` should call `linalg.dot` for matrix-vector products.**

- **Bundle section:** The Architecture lists linalg as an allowed dependency; the contract for `dot(matrix, vector, transpose)` exists.
- **Problem:** Computing C^{-1/2} y requires B^T y and then B(B^T y). Both are matrix-vector products that `dot` can perform. The bundle does not require their use.
- **Module's choice:** Implements the products as inline loops in `_inverse_sqrt`. This is correct but duplicates what `dot` provides, adding code without using the declared dependency for this purpose.

---

**8. Whether to import `linalg.dot` at all.**

- **Bundle section:** The Architecture lists linalg as an allowed dependency; the module imports it.
- **Problem:** The module imports `dot` from `cmaregen.linalg` but never uses it anywhere in the code. This is a dead import.
- **Module's choice:** Imports `dot` unconditionally. It is unused, which violates no bundle rule (the Architecture says "allowed," not "must use every name"), but it is misleading and would fail a lint check for unused imports.

---

**9. The type alias `Matrix`.**

- **Bundle section:** The Public contract does not define or mention a `Matrix` type; the linalg contract uses `Matrix` in its signature for `dot` without defining where it comes from.
- **Problem:** The bundle is silent on whether each module should define its own `Matrix` alias, import it, or use raw types. If `linalg.py` also defines `Matrix`, there are two independent definitions of the same name.
- **Module's choice:** Defines `Matrix: TypeAlias = list[list[float]]` locally in `update.py`. This is self-contained but may diverge from whatever alias linalg uses.

---

**10. The dead code path for zero-valued coordinates in `_inverse_sqrt`.**

- **Bundle section:** No bundle item discusses the branch structure of C^{-1/2}.
- **Problem:** The module has a branch `if value != 0.0: ... else: bd.append(0.0)` inside `_inverse_sqrt`. When `value` is exactly zero, it appends 0.0 without clamping or dividing. But when value is non-zero and the eigenvalue is very small, it clamps to 1e-20. The distinction between "zero coordinate" and "non-zero coordinate with a near-zero eigenvalue" has no basis in the bundle's formulas (which say C^{-1/2} = B diag(1/√d) B^T uniformly).
- **Module's choice:** Keeps the branch, treating zero coordinates as 0.0 without clamping. This is mathematically unnecessary (the clamp would produce a finite result even for zero coordinates) and adds complexity not called for by any bundle item.

---

**11. Whether `hsig` affects the path_sigma update.**

- **Bundle section:** The docstring formula (item 3) updates path\_sigma without hsig; UPD-4 says "A very long step sets hsig to 0: the path of the covariance matrix stays zero."
- **Problem:** The phrase "stays zero" in UPD-4 is ambiguous. It could mean that path\_c becomes zero, or that its contribution to the covariance is zero, or that both evolution paths are affected. In fact, when hsig = 0 the factor for path\_c is set to 0 but the old path\_c value is still decayed by `(1-cc)`, so it does not become zero unless it was already zero.
- **Module's choice:** Sets only the *increment* of path\_c to zero when hsig = 0 (the factor becomes 0), while still applying the exponential decay `(1 - cc)` to the old value. This matches purecma but contradicts UPD-4's literal statement that "the path stays zero."

---

**12. The formula for `scale_old` in the covariance update when hsig = 0.**

- **Bundle section:** The docstring defines `c1a = p.c1 * (1 - (1-hsig)*p.cc*(2-p.cc))`. When hsig = 0, c1a is non-zero.
- **Problem:** UPD-4 says "the rank-one term is corrected" when hsig = 0 but does not specify how the scalar coefficient `scale_old = 1 - c1a - cmu` should change. The formula already adjusts c1a for hsig = 0, so scale\_old changes implicitly. Whether this implicit adjustment is what "corrected" means is unstated.
- **Module's choice:** Uses the formula as written: `scale_old = 1 - c1a - p.cmu` with the adjusted c1a. The rank-one term is still added (see item 2), so both scale\_old and the outer product contribute even when hsig = 0.

---

**13. Whether `_path_c` should use `y` or a transformed version of `y`.**

- **Bundle section:** The docstring formula (item 5) says path\_c is updated with *y*, not C^{-1/2} y.
- **Problem:** In some CMA-ES formulations, the covariance evolution path uses a scaled or transformed step direction. The bundle's formula is clear that it uses raw *y* (= new mean minus old mean), but UPD-4 says "both paths are the same move of the mean times their own factor," which could be misread as saying both use C^{-1/2} y.
- **Module's choice:** Uses raw `y` for path\_c, following the formula literally. The path\_sigma update correctly uses C^{-1/2} y (= z).

---

**14. Whether `tell` validates that solutions have consistent lengths before calling `new_mean`.**

- **Bundle section:** UPD-6 says "solutions or fitness values whose number or length does not fit the parameters" raise ValueError; the argument-errors provenance item says a function that combines sequences raises ValueError when their lengths do not fit.
- **Problem:** The bundle is silent on whether `tell` should validate each solution's dimension *before* calling `new_mean`, or rely on `new_mean` to do so. Double validation (in both `_check_parameters` and `new_mean`) is redundant but safe; missing it in one place could cause a confusing error from the other.
- **Module's choice:** Validates all dimensions in `_check_parameters` before any computation, then calls `new_mean` which may validate again internally. The redundancy is harmless.

---

**15. The type of `ranked_solutions` passed to `_covariance`.**

- **Bundle section:** The recombination contract says `ranked` returns `list[Sequence[float]]`; the module slices it with `[:p.mu]`.
- **Problem:** The bundle does not specify whether `tell` should trust that `ranked` already sorts correctly and return exactly the right number of solutions, or whether it should verify. Also, slicing a list of Sequences produces a new list; the bundle is silent on whether this copy matters for immutability.
- **Module's choice:** Slices with `[:p.mu]` without additional checks, trusting `ranked` and `_check_parameters`.

---

**16. Whether `initial_state` should accept arbitrary numeric types for `start` and convert them.**

- **Bundle section:** UPD-1 says "with floats in tuples"; the argument-errors provenance item says "An int is as good as a float."
- **Problem:** The bundle does not specify whether non-float numeric types (int, Decimal, Fraction) should be accepted. The test passes `[3, 4, 5]` (ints), so they must work, but the conversion strategy (call `float()` on each element vs. rely on Python's implicit promotion in arithmetic) is unstated.
- **Module's choice:** Explicitly converts every coordinate with `float(value)` in a generator expression: `tuple(float(value) for value in start)`. This ensures the State contains floats even when ints are passed, satisfying UPD-1's "with floats in tuples."

---

**17. The unused guard `if n > 0` in `_covariance`.**

- **Bundle section:** The parameters contract says dimension is at least 1; no bundle item contemplates a zero-dimensional space.
- **Problem:** The module has `pc_factor = p.c1 * float(path_c_vec[0]) if n > 0 else 0.0` but then never uses `pc_factor`. The variable is dead code, and the guard suggests the author considered n = 0 despite the contract forbidding it.
- **Module's choice:** Leaves the dead code in place. It has no effect on correctness or performance for valid inputs.

---

**18. Whether the module should re-export `StrategyParameters` or any other name.**

- **Bundle section:** The Consumers list says `__init__.py` re-exports "the three names" (State, initial_state, tell); the Architecture convention says "the package \_\_init\_\_ re-exports the public names."
- **Problem:** It is unclear whether `StrategyParameters`, which appears in `tell`'s signature, counts as a "public name" of this module or belongs exclusively to `parameters.py`. If `__init__.py` tries to import it from `update.py`, the re-export would fail.
- **Module's choice:** Does not re-export StrategyParameters; imports it for use in type annotations only. The three names State, initial_state and tell are the public API of this module.

---

**19. Whether the covariance matrix should be symmetrised after the update.**

- **Bundle section:** UPD-5 requires "a covariance matrix that is symmetric with strictly positive eigenvalues"; the test checks symmetry to 1e-12 relative tolerance.
- **Problem:** The formula `(1 - c1a - cmu) * C + c1 * p_c * p_c^T + cmu/s² * Σ w_k d_k d_k^T` is mathematically symmetric if C is symmetric, because every added term is an outer product or a scalar multiple of one. However, floating-point asymmetry in C could propagate. The bundle does not say whether to enforce symmetry explicitly (e.g., `(M[i][j] + M[j][i]) / 2`).
- **Module's choice:** Does not symmetrise. Trusts that the arithmetic preserves symmetry because every operation is applied identically to `[i][j]` and `[j][i]`. This works for the test tolerances but could accumulate drift over many steps.

---

**20. Whether `sigma` in State should be validated as positive after the update.**

- **Bundle section:** UPD-5 says "every step must leave a positive step size"; the formula guarantees this because `exp(min(1, ...))` is always positive and `s` (the old sigma) is positive by induction.
- **Problem:** The bundle does not say whether `tell` should assert that the new sigma is positive or trust the formula. If numerical error somehow made it non-positive, no guard would catch it.
- **Module's choice:** Does not validate the new sigma. Trusts the mathematical guarantee that a positive number times a positive exponential remains positive.
