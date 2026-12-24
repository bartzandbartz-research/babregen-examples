# Ambiguities, silences and contradictions in the bundle

---

### 1. Eigendecomposition method — silent but consequential for numerical precision

**Bundle section:** Architecture → "open choice: the method of the eigendecomposition (Jacobi rotations, tridiagonal form and QL)"; Provenance follows-purecma decision (3).

**Problem:** The bundle explicitly leaves this open. The module imports `eigh` from `cmaregen.linalg`, so it does not choose the algorithm itself but depends on whatever that function implements. However, the choice propagates into every downstream computation in `tell`: eigenvalues and eigenvectors feed into the inverse square root of C used for `z` in step 3, which feeds into `path_sigma`, `hsig`, `path_c`, the covariance update and finally `sigma`. Different eigendecomposition methods produce slightly different eigenvalues/vectors, so the final state differs at floating-point level. The bundle says the tolerance is 1e-9 relative (UPD-5), but does not say whether the module must match a particular method's output or only stay within tolerance of pycma.

**Module's choice:** Delegates entirely to `cmaregen.linalg.eigh`. No independent check that eigenvalues are positive before dividing by their square roots in the inverse-root computation (item 10 below).

---

### 2. Stability of sorting for tied fitness values — silent

**Bundle section:** Public contract → `tell` docstring step 6 ("the sum runs over the p.mu best solutions"); Dependency contract → `cmaregen.recombination.ranked` ("Solutions with equal fitness keep the order that they have in `solutions`").

**Problem:** The bundle documents that `ranked` is stable (equal-fitness solutions retain their original order). But `tell` needs to identify the μ best solutions for the rank-μ covariance update, and it does so independently of `ranked`. Python's `sorted()` is guaranteed stable, but the module uses its own sort rather than calling `ranked`, relying on an unstated assumption about stability.

**Module's choice:** Uses `sorted(zip(solutions, fitnesses), key=lambda pair: pair[1])[:mu]`. This inherits Python's documented sort stability (stable since 3.x), so tied fitness values preserve their original order. The module does not call `ranked` to avoid an extra function call but silently assumes the same tie-breaking semantics.

---

### 3. Whether to validate individual solution lengths — silent, and inconsistent with the provenance decision

**Bundle section:** Provenance argument-errors decision (2): "A function that combines sequences raises ValueError when their lengths do not fit: … a solution and the dimension." Public contract → `tell` Raises clause: "the length of a solution does not fit `parameters`." UPD-6.

**Problem:** The provenance decision explicitly says that combining a vector with a matrix or two vectors should raise `ValueError`. The public contract's Raises clause also mentions solution-length mismatches. But the module never checks whether individual solutions have the right number of coordinates. It relies on downstream functions (`new_mean`, which calls `ranked` → validates lengths) to catch this. If `tell` were called with wrong-length solutions but correct counts, the error would surface inside `new_mean` rather than at the top of `tell`.

**Module's choice:** Checks only that `len(solutions)` equals `popsize`, `len(fitnesses)` equals `popsize`, and `parameters.dimension` matches the state. Individual solution lengths are not checked in `tell`; they are validated transitively by `new_mean`. This is a reasonable engineering trade-off (avoiding redundant checks) but contradicts the provenance decision's stated policy of checking at every combination point.

---

### 4. Whether to validate that the covariance matrix is symmetric — silent

**Bundle section:** Public contract → State docstring: "It is symmetric." UPD-5 invariant: "The covariance matrix is symmetric and positive definite."

**Problem:** The bundle states symmetry as an invariant of `State` but provides no mechanism for checking it. If a caller constructs a non-symmetric covariance matrix (e.g., by hand in a test), the module silently uses it. The eigendecomposition contract says "Of `matrix[i][j]` and `matrix[j][i]` the mean is used," so `eigh` symmetrizes internally, but the rest of `tell` reads `state.covariance[i][j]` directly for the `(1 - c1a - cmu) * C` term without ensuring symmetry.

**Module's choice:** Trusts that the covariance matrix is symmetric. Reads `state.covariance[i][j]` in the rank-μ and rank-one updates without symmetrizing. The final "symmetry enforcement" loop (item 6 below) forces the output to be symmetric but does not validate the input.

---

### 5. Whether to check that eigenvalues are positive — silent

**Bundle section:** UPD-5 invariant: "positive definite." Dependency contract → `eigh`: returns eigenvalues in increasing order, raises ValueError only for empty or non-square matrices.

**Problem:** The inverse square root of C requires dividing by √(eigenvalue). If the covariance matrix has a zero or negative eigenvalue (due to numerical drift over many steps, or a deliberately degenerate input), this produces `ZeroDivisionError`, `ValueError` from `math.sqrt`, or silently wrong results. Neither the bundle nor the module guards against this.

**Module's choice:** Divides by `sqrt(eigenvalue)` without checking that eigenvalues are positive. A zero eigenvalue causes a `ZeroDivisionError`; a negative one causes a `ValueError` from `math.sqrt`. The error type is incidental rather than intentional.

---

### 6. Symmetry enforcement loop — ambiguous formula, surprising implementation

**Bundle section:** Architecture → "open choice: loops, comprehensions or helper functions for the sums over coordinates." Convention: "a function returns new lists or tuples and changes no argument." UPD-2: "tell returns a new State and changes neither the old one nor the solutions."

**Problem:** The covariance update in `tell` computes only the upper triangle (j ≥ i) of the rank-one and rank-μ terms, then runs a post-hoc loop to enforce symmetry. This loop has two purposes: (a) fill the lower triangle from the upper, and (b) correct any asymmetry introduced by computing only one triangle. The formula for purpose (b) is:

```python
value = factor_c1 * pc_i * moved_i + (row_i[j] - covariance[j][i]) * symmetry_factor
```

This mixes a rank-one term (`factor_c1 * pc_i * moved_i`) with an asymmetry correction. The `symmetry_factor` is 0.5 when hsig=1 and 1.0 otherwise, which seems arbitrary — the bundle says nothing about why or whether this factor should exist. The loop also mutates local list objects in place, relying on the fact that they are fresh copies (not views into `state.covariance`).

**Module's choice:** Implements the symmetry enforcement as described above with a conditional factor. This is an implementation detail not specified by the bundle; it works because the rank-one term was computed only for j > i in the preceding loop, and the lower triangle needs to be filled. The formula appears to be derived from working backwards from the correct mathematical result rather than from a specification.

---

### 7. Rank-one update fills only the upper triangle — silent implementation choice

**Bundle section:** Architecture → "open choice: loops, comprehensions or helper functions." Tell docstring step 6 gives the mathematical formula `p.c1 * path_c * path_c^T`.

**Problem:** The module computes the rank-one outer product `c1 * path_c * path_c^T` only for j > i (strictly upper triangle), skipping the diagonal. This is a performance optimization that assumes symmetry will be enforced later, but it means the intermediate covariance matrix before the symmetry loop is not symmetric. The bundle does not specify whether the module should compute the full outer product or exploit symmetry.

**Module's choice:** Computes only j > i for the rank-one term, relying on the subsequent symmetry enforcement loop to fill in the diagonal and lower triangle correctly. This is a valid optimization but introduces an intermediate state that violates the invariant stated in the `State` docstring ("It is symmetric").

---

### 8. Rank-μ update uses `continue` for zero differences — silent performance choice

**Bundle section:** Architecture → "open choice: loops, comprehensions or helper functions." Convention: "a vector is a sequence of numbers and a matrix a sequence of rows."

**Problem:** The rank-μ outer product accumulation skips entire rows when `difference[i] == 0.0`:
```python
if moved_i == 0.0:
    continue
```
This is correct for the diagonal (j starts at i, so j=i contributes `scale * difference[i] = coefficient * 0 * 0 = 0`) but also skips off-diagonal entries in row i where `difference[i]` happens to be zero. The mathematical result is the same because `coefficient * moved_i * difference[j] = 0` regardless of j, so skipping is correct. But the bundle does not specify this optimization.

**Module's choice:** Uses `continue` as a performance optimization. Correct but an implementation detail invisible in the specification.

---

### 9. Whether to use `plus` from linalg — silent import decision

**Bundle section:** Architecture → "allowed, what update may import: linalg." The module imports `dot, eigh, eye, minus` from linalg but not `plus`.

**Problem:** The bundle allows importing `plus`, and the covariance computation conceptually involves adding multiple matrices. The module does all matrix additions with inline loops rather than using `plus` for vector addition or any higher-level abstraction. This is a valid choice (the loop-based approach avoids creating intermediate lists) but is not discussed in the bundle.

**Module's choice:** Imports only `dot, eigh, eye, minus`. Performs all additions with nested Python loops. Does not use `plus`.

---

### 10. Whether to import `ranked` from recombination — silent and potentially wasteful

**Bundle section:** Architecture → "allowed: … recombination." The module imports only `new_mean` from recombination.

**Problem:** The module needs the μ best solutions for the rank-μ covariance update. It sorts independently with `sorted(zip(solutions, fitnesses), key=...)[:mu]`, duplicating work that `ranked` already does inside `new_mean`. Calling `ranked` would avoid this duplication but would add an import and a function call. The bundle does not specify whether to share the ranking between `new_mean` and the covariance update.

**Module's choice:** Sorts independently, accepting O(λ log λ) redundant work. Does not import `ranked`. This is simpler (one fewer import) but less efficient for large populations.

---

### 11. Whether to check that weights are positive — silent

**Bundle section:** Dependency contract → StrategyParameters: "weights … are positive and sum to 1." UPD-6 only mentions dimension/count mismatches.

**Problem:** The module uses `parameters.weights` in the rank-μ update without verifying positivity. If negative weights were somehow present (e.g., from a hand-crafted `StrategyParameters`), the covariance update would produce incorrect results silently. The bundle's provenance decision says "the numbers inside a vector are not checked," but this applies to coordinate values, not necessarily to algorithmic parameters.

**Module's choice:** Trusts that weights are positive. Does not validate them in `tell`. Relies on `strategy_parameters` (which the bundle says produces positive weights) to be the only source of valid parameter objects.

---

### 12. Whether `hsig` should be an int or float — silent type choice

**Bundle section:** Tell docstring step 4: "hsig is 1 if … and else 0." The mathematical convention would use integers {0, 1}.

**Problem:** The module uses `1.0` and `0.0` (floats) for hsig rather than `1` and `0` (ints). This affects the type of intermediate computations but not their values in IEEE 754 arithmetic. However, if downstream code checks `type(hsig)` or relies on integer semantics, this could matter. The bundle's docstring says "1" and "0" without specifying types.

**Module's choice:** Uses floats (`1.0`, `0.0`) for hsig. This is consistent with the convention that "numbers are Python floats" but differs from the mathematical notation in the docstring.

---

### 13. Whether the covariance update should use the old mean or the new mean for rank-μ differences — ambiguous formula

**Bundle section:** Tell docstring step 6: "d_k is the solution of rank k minus m." Step 2 defines y = mean - m where "m" is the old mean and "mean" is the new mean. But in step 6, "m" could refer to either the old or new mean depending on reading order.

**Problem:** The formula `d_k * d_k^T` in step 6 uses "the solution of rank k minus m." If "m" means the old mean (consistent with step 2's definition), then `d_k = solution_k - state.mean`. If it means the new mean, then `d_k = solution_k - new_mean`. The two give different results because the new mean is a weighted combination of the best solutions.

**Module's choice:** Uses the old mean (`state.mean`) for the rank-μ differences:
```python
difference = minus(list(solution), list(old_mean))
```
This matches purecma (per follows-purecma) and is consistent with step 2's definition of "m" as the old mean. But the docstring formula is ambiguous about this point, and a reader could interpret it differently.

---

### 14. Whether to check that `sigma` in the state is positive — silent

**Bundle section:** Public contract → State docstring: "sigma: The step size, a positive float." UPD-1 checks sigma > 0 for initial_state but not for tell's input.

**Problem:** If a caller passes a state with sigma ≤ 0 to `tell`, the module divides by `state.sigma` (in cs_factor and cc_factor) without checking. This would produce incorrect results or raise an incidental error, rather than a clear ValueError. The bundle does not specify whether `tell` should validate its input state.

**Module's choice:** Does not check that `state.sigma > 0`. Trusts that the state was produced by `initial_state` or a previous call to `tell`, both of which ensure positive sigma (the latter transitively, through the exponential formula).

---

### 15. Whether the module should produce symmetric covariance output — ambiguous given the symmetry enforcement loop

**Bundle section:** Convention: "a function returns new lists or tuples and changes no argument." UPD-2: "A state cannot be changed, and its vectors and the rows of its matrix are tuples." State docstring: "It is symmetric."

**Problem:** The module's covariance computation produces an intermediate list-of-lists that may not be perfectly symmetric before the enforcement loop runs. The enforcement loop forces symmetry by averaging or copying entries, but the exact formula used (item 6 above) involves a `symmetry_factor` whose value depends on hsig. This is not obviously correct in all cases and seems like an ad-hoc fix rather than a principled approach.

**Module's choice:** Produces symmetric output through the enforcement loop with its conditional factor. The correctness of this approach depends on the specific structure of the preceding computations; it works for the tested dimensions but may not be robust to edge cases (e.g., dimension 1, where the loop `for i in range(1, dimension)` doesn't execute at all).

---

### 16. Dimension-1 edge case — silent

**Bundle section:** UPD-5 tests dimensions 2, 3, 5. The contract says dimension ≥ 1 (via strategy_parameters). initial_state accepts any non-empty start.

**Problem:** Several loops in `tell` are written for general dimension but have degenerate behavior at N=1:
- The symmetry enforcement loop (`for i in range(1, dimension)`) doesn't execute, so no symmetry correction happens. For N=1 the matrix is trivially symmetric (a 1×1 matrix), so this is correct by accident.
- The rank-one outer product loop (`for j in range(i + 1, dimension)`) also doesn't execute for i=0 with dimension=1, meaning no off-diagonal entries are computed. Again correct for N=1 but the code structure assumes there are off-diagonal entries to fill.

**Module's choice:** The code handles N=1 correctly by accident (the loops produce empty ranges). No special case is written or documented.

---

### 17. Whether `tell` should validate that solutions are sequences of the right type — silent

**Bundle section:** Convention: "numbers are Python floats." Provenance argument-errors decision (4): "The numbers inside a vector are not checked. An int is as good as a float, and a value that is not a number fails in the arithmetic."

**Problem:** The module does not check whether solutions contain valid numeric types. If a solution contains `None` or a string, the error surfaces deep in the arithmetic (inside `new_mean`, `minus`, etc.) rather than at the top of `tell`. This is consistent with provenance decision (4) but means the Raises clause of `tell`'s docstring overpromises validation.

**Module's choice:** Does not validate element types. Relies on Python's arithmetic to raise TypeError for non-numeric values, which will have a traceback pointing into linalg or recombination rather than into tell.

---

### 18. Whether the `tell` formula in the docstring is normative — ambiguous

**Bundle section:** Public contract → `tell` docstring steps 1–7; Provenance follows-purecma: "cmaregen implements the CMA-ES with positive recombination weights as purecma does."

**Problem:** The docstring provides a precise mathematical specification of the update. It is unclear whether this formula is normative (must be followed exactly) or descriptive (a summary that may differ in implementation details). For example, step 3 says `C**(-1/2)` is computed via eigendecomposition, but doesn't specify what happens if eigenvalues are zero or negative. Step 6 gives the covariance update formula without specifying whether the rank-one term should be computed as a full outer product or exploiting symmetry.

**Module's choice:** Follows the docstring formula closely where it is unambiguous, and makes implementation choices (
