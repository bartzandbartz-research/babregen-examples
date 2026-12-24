# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture / open choice — eigendecomposition method.**  
   The bundle declares "the method of the eigendecomposition (Jacobi rotations, tridiagonal form and QL)" as an open choice but does not mandate which one to use inside `update.py`. The module delegates entirely to `cmaregen.linalg.eigh`, so this choice is made for it. However, the provenance decision (3) says "The eigendecomposition is the cyclic Jacobi method in place of the tridiagonal method of purecma," which constrains the *linalg* unit but not how `update.py` consumes its output. The module assumes eigenvalues come back in ascending order and that `basis[i][k]` is coordinate `i` of eigenvector `k`, matching the documented contract of `eigh`.

2. **Bundle section: Public contract — covariance formula, item 6.**  
   The docstring writes the rank-mu term as `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. Read literally this could mean `(sum(...)) / s²` or `sum(... / s²)`; they are equivalent, but the placement of `/s**2` outside the sum invites a different reading where only one term is divided. The module divides each individual contribution by `s*s`, which is mathematically identical but makes the intent explicit per-term.

3. **Bundle section: Public contract — covariance formula, item 6; silence on symmetry.**  
   The formula writes `path_c * path_c^T` and `d_k * d_k^T` as outer products of vectors, producing symmetric matrices. The bundle never says whether the implementation should compute only the upper triangle or both halves. The module computes only the upper triangle (`j >= i`) in a double loop, then mirrors it to the lower triangle afterwards, ensuring exact symmetry by construction rather than relying on floating-point commutativity.

4. **Bundle section: Intent UPD-6 — validation order.**  
   The bundle says "Parameters for another dimension … raise ValueError, and so do solutions or fitness values whose number or length does not fit." It lists four error conditions but never prescribes the order in which they are checked. The module checks `parameters.dimension` first, then the count of solutions, then the count of fitnesses, then each solution's length. A different order would also satisfy the bundle; the test (`test_parameters_or_points_that_do_not_fit_the_state_raise_value_error`) only requires that a `ValueError` is raised, not which one fires first when multiple conditions are violated simultaneously.

5. **Bundle section: Public contract — hsig denominator.**  
   The docstring formula for hsig uses the expression `1 - (1 - p.cs)**(2 * evaluations / p.popsize)`. When this equals zero (which can happen in edge cases, e.g., if `evaluations` is 0 or `p.cs` is exactly 1), division by zero would occur. The bundle does not specify what to do. The module guards with an `if denominator > 0` check and falls back to `float('inf')`, which forces `hsig = 0`.

6. **Bundle section: Public contract — clamping eigenvalues for C^{-1/2}.**  
   The formula says `C^{-1/2} = B * diag(1/sqrt(d)) * B^T`. If a numerical eigendecomposition produces a tiny negative eigenvalue, `sqrt` raises a domain error. The bundle's contract of `eigh` does not promise non-negative eigenvalues for an arbitrary symmetric matrix; it only says the basis is orthonormal and rebuilds the matrix. The module clamps negative eigenvalues to 0.0 before taking the square root: `[max(ev, 0.0) for ev in eigenvalues]`. This choice is silent in the bundle — no provenance decision mentions it — but a zero eigenvalue then causes division by zero (`1/sqrt(0)` → `inf`). The module does not guard against that; it relies on C remaining positive definite after updates.

7. **Bundle section: Architecture / open choice — private helpers.**  
   "Private helpers and their names" is an open choice. The module introduces `_ranked_for_update`, which duplicates the ranking logic available from `cmaregen.recombination.ranked`. The bundle's dependency list allows importing `recombination`, but the public contract of `tell` only uses `new_mean` from it. The private helper exists because `update.py` needs the ranked solutions individually (for the rank-mu covariance term), while `ranked()` in recombination returns them too — so `_ranked_for_update` is arguably redundant, reimplementing a function that could have been imported.

8. **Bundle section: Intent UPD-1 / argument-errors provenance — sigma validation.**  
   The provenance says "A start without coordinates and a step size that is not positive raise ValueError in initial_state." It does not say whether `sigma` should be checked before or after `start`. The module checks `len(start) == 0` first, then `sigma > 0`. Either order satisfies the bundle.

9. **Bundle section: Public contract — `initial_state` argument types.**  
   The signature says `start: Sequence[float]` and `sigma: float`, but the examples pass `[3, 4]` (ints) and `2` (int). The module converts every coordinate to `float` explicitly (`tuple(float(value) for value in start)`) and casts sigma with `float(sigma)`. The bundle never says whether int inputs should be accepted or rejected; the argument-errors provenance says "An int is as good as a float," confirming acceptance.

10. **Bundle section: Public contract — covariance formula, item 6; definition of d_k.**  
    The docstring says `d_k` is "the solution of rank k minus m." Here `m` could mean the old mean or the new mean. The purecma reference subtracts the *new* mean (after recombination). The module uses `new_mean_val[i]`, i.e., the new mean. This is consistent with follows-purecma but the docstring's "minus m" is ambiguous because `m` was defined earlier as the old mean in the surrounding text ("``m`` for the old mean").

11. **Bundle section: Public contract — sigma update formula, item 7.**  
    The formula uses `sum(path_sigma**2)`, which could refer to the new path or the old path. The docstring is silent on whether this is the same `path_sigma` as computed in step 3 (the new one). The module uses the *new* `path_sigma` via `sum_ps2`, consistent with purecma and with UPD-4 which says "it uses the new path."

12. **Bundle section: Public contract — hsig formula, item 4.**  
    Similarly, the docstring for hsig says it "uses the new path and the new number of evaluations," but the formula itself writes `path_sigma` without qualification. The module correctly uses the newly computed `new_path_sigma_list`.

13. **Bundle section: Architecture — imports from linalg.**  
    The bundle lists `cmaregen.linalg` as a dependency, and the contract shows `dot`, `eigh`, `eye`, `minus`, plus `plus`. The module imports `dot`, `eigh`, `eye`, and `minus` but not `plus`. It never needs vector addition beyond what is done inline. This is fine but worth noting: the bundle's Architecture section says "what update may import" includes linalg broadly, leaving it to the implementer which functions to use.

14. **Bundle section: Public contract — State dataclass field types.**  
    The `State` class declares `covariance: tuple[tuple[float, ...], ...]`. The module constructs this as `tuple(tuple(row) for row in new_covariance_list)` where `new_covariance_list` is a `list[list[float]]`. This matches the declared type. However, during construction the intermediate representation is lists; the conversion to tuples happens only at the end. If an exception occurred mid-computation, no partial State would be returned anyway (the function either completes or raises), so this is not a bug but a design choice about when immutability is enforced.

15. **Bundle section: Intent UPD-4 — "A very long step sets hsig to 0."**  
    The bundle says that for a sufficiently large first step, `hsig` should be 0. The test `test_a_very_long_step_stalls_the_path_of_the_covariance_matrix` verifies this with `far=100`. The module's implementation computes the threshold correctly: `sum_ps2 / n / denominator < threshold`. For a very large step, `sum_ps2` is huge and exceeds the threshold, so `hsig = 0`. This works as expected; no ambiguity here beyond the general question of whether the comparison should be `<` or `<=`, which the docstring resolves with "smaller than."

16. **Bundle section: Public contract — covariance formula item 6; the decay factor.**  
    The formula writes `(1 - c1a - p.cmu) * C`. If this quantity is negative (which can happen for certain parameter combinations), the old covariance would be subtracted, potentially making C indefinite. The bundle does not discuss whether clamping or a floor should be applied. The module uses the formula as written without any guard.

17. **Bundle section: Public contract — `tell` return type; evaluation count.**  
    The docstring says evaluations grows by `p.popsize`. The module computes `evaluations = state.evaluations + parameters.popsize`. This is unambiguous but worth noting that it trusts `parameters.popsize` to equal the actual number of solutions passed in. If they differ, a ValueError is raised earlier, so the count is correct.

18. **Bundle section: Architecture — open choice on loops vs comprehensions.**  
    The covariance matrix construction uses nested for-loops with manual symmetry filling. A comprehension-based approach could compute both triangles simultaneously. The bundle leaves this as an open choice; the module's imperative style with explicit upper-triangle computation and post-hoc mirroring is one valid option among several.

19. **Bundle section: Public contract — `tell` docstring formula for path_sigma.**  
    The formula writes `(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s * z`. Here `path_sigma` on the right-hand side refers to the old state's path. The module correctly uses `state.path_sigma[i]`. No ambiguity, but worth confirming: the formula is self-referential in name only; it always means "old" for the RHS and produces a new value.

20. **Bundle section: Intent UPD-5 — tolerance.**  
    The intent says "every field of the state equals the state of purecma within 1e-9." The test uses `isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)`. The bundle's floats-with-tolerance provenance says "1e-9 for the state after several steps and for an eigendecomposition," matching. No contradiction, but the module must produce results accurate to this tolerance relative to pycma 4.6.0's purecma, which depends on the eigendecomposition method chosen in `linalg`.

21. **Bundle section: Public contract — `tell` Raises section.**  
    The docstring says ValueError is raised if "the number of solutions, the number of fitness values or the length of a solution does not fit parameters." It does not mention what happens if individual solution entries are not numeric (e.g., strings). The argument-errors provenance says "a value that is not a number fails in the arithmetic," implying no explicit check. The module performs no such check; non-numeric values would cause a TypeError or similar during arithmetic, which is consistent with the provenance decision but produces an error type not documented in the Raises section.

22. **Bundle section: Public contract — `tell` covariance formula; `p.mu` vs ranked solutions.**  
    The formula says "the sum runs over the p.mu best solutions." The module's `_ranked_for_update` returns exactly `parameters.mu` solutions sorted by ascending fitness (best first). However, the public contract of `cmaregen.recombination.ranked` already provides this sorting. The module reimplements it privately rather than importing `ranked`, presumably to avoid an extra dependency on that specific function or because it wanted a different tie-breaking behaviour. The bundle does not specify tie-breaking for equal fitness values; the private helper uses `(fitness, index)` as sort key (stable by original position), which matches `ranked`'s documented "Solutions with equal fitness keep the order that they have in solutions."

23. **Bundle section: Public contract — `tell` covariance formula; division by s².**  
    The docstring writes `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. In the module, this is implemented as `w = parameters.weights[k] / (s * s)` applied per-term. An alternative reading could put `s**2` in the denominator of the entire rank-mu contribution including `p.cmu`, but since both `p.cmu` and the sum are multiplied together before dividing by `s²`, and division distributes over addition, the result is the same regardless of grouping.

24. **Bundle section: Architecture — "the state and the parameters are frozen dataclasses; a function that advances them returns a new object."**  
    This convention implies that `tell` must not mutate any argument. The module constructs entirely new lists and tuples throughout, never modifying `state`, `solutions`, or `fitnesses`. The test verifies this with equality checks on the inputs after the call. No ambiguity; the convention is clear.

25. **Bundle section: Public contract — `tell` formula for hsig comparison.**  
    The docstring says hsig is 1 if a certain expression "is smaller than" `2 + 4/(N+1)`. This means strict `<`, not `<=`. The module uses `<`. If the expression equals the threshold exactly, hsig would be 0. In practice with floating-point arithmetic this edge case is extremely unlikely but the choice matters for correctness in principle.

26. **Bundle section: Intent UPD-3 — "The correction of the first steps in the update reads the number of evaluations."**  
    This refers to the hsig formula which uses `evaluations` (the new count) and `p.popsize`. The exponent is `2 * evaluations / p.popsize`, which equals `2 * (old_evaluations + popsize) / popsize = 2 * old_steps + 2` after the first step. The module computes this correctly as `2.0 * evaluations / parameters.popsize`. No ambiguity in the formula itself, but the bundle could have been clearer that "evaluations" in the hsig formula means the *new* count (which it does state: "it uses the new path and the new number of evaluations").

27. **Bundle section: Public contract — `tell` docstring; what is `m` in item 6.**  
    As noted in item 10, the docstring defines `m` as the old mean at the top ("``m`` for the old mean"), then uses it in item 6's formula for `d_k`. But purecma subtracts the *new* mean. This is a contradiction within the public contract: either the docstring's definition of `m` is wrong (it should be the new mean), or the formula is wrong. The module follows purecma and uses the new mean, trusting the "follows-purecma" provenance over the local variable naming in the docstring.

28. **Bundle section: Architecture — convention "a function returns new lists or tuples."**  
    This says functions return *new* collections. The module's `tell` returns a `State` whose fields are all tuples (immutable). But internally it uses mutable lists for computation, converting to tuples only at the end. The `initial_state` function similarly builds with `eye(n)` which returns lists, then converts to tuples. This is consistent with the convention as stated ("returns new … tuples"), though one could argue that intermediate lists are wasteful.

29. **Bundle section: Public contract — `tell`; what happens if `parameters.mu` equals 0.**  
    The bundle says mu = popsize // 2, and strategy_parameters requires popsize >= 2, so mu >= 1 always. No ambiguity in practice, but the formula's sum "over the p.mu best solutions" would be empty (zero matrix contribution) if mu were 0. The module loops `for k in range(parameters.mu)` which handles this correctly by producing a zero matrix.

30. **Bundle section: Public contract — covariance symmetry guarantee.**  
    The State docstring says "It is symmetric." The test checks symmetry with `isclose`. The module enforces exact symmetry by mirroring the upper triangle to the lower triangle after computation. This guarantees `C[i][j] == C[j][i]` exactly (bit-for-bit), which is stronger than what the test requires but eliminates any possibility of asymmetry from floating-point addition order differences.
