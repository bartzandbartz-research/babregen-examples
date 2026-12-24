# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Architecture / open choice — eigenvalue clamping in `_inverse_root_apply`**
   The bundle states that `C^{-1/2}` is computed via eigenvalues but never says what to do when an eigenvalue is zero or negative (which can arise from accumulated floating-point drift). The module silently substitutes `0.0` for any non-positive eigenvalue: `inv_sqrt_ev = 1.0 / math.sqrt(ev) if ev > 0 else 0.0`. This choice suppresses division-by-zero but also discards the corresponding component of the projected vector, which could cause information loss on a near-singular covariance matrix.

2. **Architecture / open choice — import location for `ranked`**
   The bundle lists `cmaregen.recombination` as an allowed dependency and shows its public API including `ranked`, but never states that `tell` should use it internally. The module imports `ranked` inside the function body (`from cmaregen.recombination import ranked as _ranked`) rather than at the top level alongside the other imports. The bundle does not say whether private/deferred imports are acceptable or whether all imports must be at the top of the file.

3. **Intent UPD-4 / docstring step 6 — "the old mean" in the rank-mu term**
   The `tell` docstring says ``d_k`` is "the solution of rank k minus ``m``", where ``m`` was defined as "the old mean". However, by the time the covariance update runs (step 6), the module has already computed a new mean in step 2 and stored it. The bundle does not make it perfectly clear whether `m` is the state's incoming mean or the freshly computed one. The module uses `old_mean = list(state.mean)` for all rank-mu computations, consistent with purecma.

4. **Intent UPD-4 / docstring step 7 — which `path_sigma` feeds into the sigma update**
   The formula reads ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))`` without specifying whether `path_sigma` is the old or new path. Step 4 explicitly says hsig "uses the new path and the new number of evaluations", but step 7 does not repeat this clarification. The module uses the **new** `path_sigma` (the one just computed in step 3), which matches purecma.

5. **Docstring / code — denominator guard in hsig**
   The docstring formula for hsig has no special case for a zero or negative denominator ``1 - (1 - p.cs)**(2 * evaluations / p.popsize)``. When `evaluations == 0` the exponent is 0, making the base raised to 0 equal to 1 and the denominator exactly 0. The module adds an explicit guard: if the denominator is ≤ 0 it sets `hsig = 1.0`. This guard appears nowhere in the bundle's prose or formulas.

6. **UPD-5 / Architecture — eigenvalue ordering convention**
   The `eigh` contract says "the eigenvalues come in increasing order", but neither the bundle nor purecma explicitly requires a particular ordering for correctness of `C^{-1/2}`. Any orthogonal basis works mathematically. The module relies on the documented ordering from `eigh` without imposing its own sort, trusting the dependency's contract.

7. **UPD-6 / argument-errors — validation order in `tell`**
   The bundle lists four checks (dimension mismatch, solution count, fitness count, per-solution length) but does not prescribe their order. If multiple conditions are violated simultaneously, only the first triggered check raises. The module checks: (a) state mean dimension vs parameters, (b) number of solutions vs popsize, (c) number of fitnesses vs popsize, (d) each solution's length vs dimension — in that sequence.

8. **Architecture / open choice — symmetric matrix fill**
   The bundle says "open choice: loops, comprehensions or helper functions for the sums over coordinates". The module computes only the upper triangle (`j >= i`) of the new covariance and mirrors it into the lower triangle. This is an implementation decision not mandated by any intent item; a different but equally valid approach would compute all N² entries independently.

9. **UPD-1 / argument-errors — NaN sigma**
   The bundle says "a step size that is not positive raises ValueError". A NaN value satisfies neither `> 0` nor `<= 0`; the expression `not (nan > 0)` evaluates to `True`, so `ValueError` is raised. This happens to be correct but relies on IEEE-754 semantics for NaN comparisons rather than an explicit check. The bundle's provenance says "the numbers inside a vector are not checked", but sigma is a scalar argument, and the bundle does not clarify whether it should receive special treatment beyond the positivity test.

10. **UPD-2 / convention — mutability of returned State fields**
    The bundle says "a state cannot be changed" and UPD-2 says "its vectors and the rows of its matrix are tuples." The `State` dataclass is frozen, preventing attribute reassignment. However, the module converts the mean with `tuple(float(v) for v in mean)` while converting paths and covariance without an explicit `float()` call on each element (they arrive as floats from the arithmetic). This inconsistency is invisible when all values are already float but could matter if integer-valued inputs propagate through a code path.

11. **UPD-4 — "the step size grows by the factor e at most"**
    The bundle's intent UPD-4 says "A very long step sets hsig to 0: … the step size grows by the factor `e` at most." This is a consequence of the formula in step 7 when `sum(path_sigma²)/N - 1 ≥ 2`, making the exponent reach its cap of 1. The bundle states this as an observable property but does not prescribe it as a separate check or guard; the module relies entirely on the formula and the `min(1, ...)` cap to produce this behaviour.

12. **Architecture / open choice — private helper name `_inverse_root_apply`**
    The bundle says "open choice: private helpers and their names". The module introduces a single private function `_inverse_root_apply`. No other private helpers are defined. The bundle does not indicate whether the eigenvalue-based inverse square root should be a standalone function, inlined into `tell`, or delegated to `cmaregen.linalg` (which has no such function).

13. **UPD-5 — "every field of the state equals the state of purecma within 1e-9"**
    The bundle says the tolerance is 1e-9 and the provenance shows differences of ~1.8e-15 for four to six steps. The module does not add any explicit tolerance checking; it simply implements the formulas. The tolerance applies only in the evaluation, but the bundle's silence on whether the implementation should include any numerical safeguards (e.g., clamping very small eigenvalues before division) leaves this open.

14. **Docstring / code — `hsig` type**
    The docstring says "``hsig`` is 1 if … and else 0", using integer literals. The module assigns `hsig = 1.0` or `hsig = 0.0` (floats). This affects the subsequent arithmetic in steps 5 and 6: `(1 - hsig)` with an int gives an int, while with a float it gives a float. In Python this makes no practical difference for downstream multiplication, but the type annotation of intermediate variables is not specified anywhere.

15. **UPD-3 / convention — "the objective is minimised"**
    The bundle states this convention globally and the `ranked` function sorts ascending. The module calls `_ranked(solutions, fitnesses)` to get solutions ordered best-first (smallest fitness first) for the rank-mu term. The bundle never explicitly says that `tell` must sort; it is implied by the covariance formula referring to "the p.mu best solutions." The module's choice to call `ranked` rather than implementing its own sorting is an implicit reliance on this convention propagating through the dependency contract.

16. **Architecture / open choice — `Matrix` type alias**
    The module defines `Matrix: TypeAlias = list[list[float]]` at the top level but never uses it in any public or private signature (it uses `tuple[tuple[float, ...], ...]` for State's covariance and `list[list[float]]` inline). The bundle does not mention this type alias; it appears to be a leftover from an earlier design where matrix parameters were typed with the alias.

17. **UPD-4 / docstring step 3 — division by sigma**
    The path_sigma formula divides by ``s`` (the old step size). The bundle's `initial_state` guarantees `sigma > 0`, and UPD-5 says "every step must leave a positive step size." But the module does not validate that `state.sigma > 0` in `tell`; it trusts the invariant. If a caller constructs a State with sigma ≤ 0 (bypassing `initial_state`), the division would produce inf or raise ZeroDivisionError. The bundle's argument-errors provenance says "the numbers inside a vector are not checked" but does not explicitly exempt scalar state fields from validation.

18. **UPD-6 — dimension check placement**
    The module checks `len(state.mean) != n` before checking the solutions and fitnesses. The test exercises this by passing parameters for dimension 3 with a state of dimension 2, but does not test whether the error message distinguishes which check failed first when multiple mismatches exist simultaneously.

19. **Architecture — import of `dot` from linalg**
    The module imports `dot` from `cmaregen.linalg` at the top level but never uses it anywhere in the code. This is dead code: the bundle's allowed-imports list permits the import, and the module includes it, presumably because the bundle's contract for `linalg` exposes `dot` and the generator included all relevant imports "just in case." The bundle does not say whether unused imports should be pruned.
