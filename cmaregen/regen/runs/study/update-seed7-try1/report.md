# Ambiguities, silences and contradictions in the bundle

---

**1. Bundle section: Architecture — "allowed" vs. actual imports.**
*Problem:* The `depends_on` list permits importing `cmaregen.linalg`, `cmaregen.parameters` and `cmaregen.recombination`. The module adds a fourth import (`from math import exp, sqrt`) that is not covered by any of these three entries. The convention "standard library only" could be read as permitting standard-library imports in general or as restricting them to those already used elsewhere in the project.
*Module's choice:* Imports `exp` and `sqrt` from `math`.

---

**2. Bundle section: Architecture — unused import.**
*Problem:* The module imports `dot` from `cmaregen.linalg` at the top level but never uses it; every matrix–vector product is written as an explicit list comprehension instead. Whether this is a style error or whether `dot` was intended to be used (and its absence would signal a missed abstraction) is unclear.
*Module's choice:* Imports `dot` and leaves it unused.

---

**3. Bundle section: Architecture — "open choice: the method of the eigendecomposition".**
*Problem:* The bundle lists this as an open choice but does not say which methods are acceptable, nor whether any particular one is preferred for numerical accuracy or reproducibility against purecma (whose tridiagonal QL method may produce a different basis ordering than Jacobi).
*Module's choice:* Delegates entirely to `eigh` from `cmaregen.linalg`, making no assumption about the internal algorithm.

---

**4. Bundle section: Public contract — covariance formula in the docstring.**
*Problem:* The rank-one term is written as `p.c1 * path_c * path_c^T`, using "path\_c" without qualification. It is not stated whether this refers to the old or the new evolution path of the covariance matrix. Similarly, step 7 writes `sum(path_sigma**2)` for the sigma update without specifying old or new.
*Module's choice:* Uses the **new** `path_c` (computed earlier in the same call) and the **new** `path_sigma`. This is consistent with purecma and with UPD-4 ("A very long step sets hsig to 0: …the rank-one term is corrected"), which only makes sense if the new path enters the covariance formula.

---

**5. Bundle section: Public contract — docstring item 6, "d\_k is the solution of rank k minus m".**
*Problem:* The symbol `m` is defined at the top of the docstring as "the old mean". Yet the module subtracts the **new** mean (i.e., the value returned by `new_mean`). If the docstring literally means the old mean, every rank-μ outer product would differ from what purecma computes.
*Module's choice:* Subtracts the new mean (`d = minus(sol, new_mean_vec)`), following purecma. The docstring symbol `m` is treated as ambiguous and resolved in favour of the reference implementation.

---

**6. Bundle section: Public contract — covariance formula, division by s².**
*Problem:* The expression reads `p.cmu * sum(p.weights[k] * d_k * d_k^T) / s**2`. It is unclear whether `/s**2` divides only the rank-μ sum or the entire right-hand side. A literal reading of operator precedence would divide only the last term, but a reader could also interpret it as dividing everything.
*Module's choice:* Divides only the rank-μ contribution by `s²`, consistent with purecma and with UPD-4 ("the covariance matrix is the sum of its three terms").

---

**7. Bundle section: Public contract — docstring item 4, hsig denominator.**
*Problem:* The formula for hsig uses `1 - (1 - p.cs)**(2 * evaluations / p.popsize)` in the denominator. When this expression equals zero (which can happen when the exponent is a multiple of some critical value), division by zero occurs. The bundle does not specify how to handle this edge case.
*Module's choice:* Guards with `if denominator > 0 else float("inf")`, so hsig becomes 1 when the denominator is non-positive (the ratio is infinite, exceeding any threshold).

---

**8. Bundle section: Public contract — docstring item 4, hsig uses "evaluations".**
*Problem:* The formula says `2 * evaluations / p.popsize`. It is ambiguous whether `evaluations` here refers to the old count (before this step) or the new count (after adding popsize). The module must pick one.
*Module's choice:* Uses the **new** evaluation count (`state.evaluations + p.popsize`). This matches purecma, where the counter is incremented before the hsig check.

---

**9. Bundle section: Public contract — `StrategyParameters` field name.**
*Problem:* The dataclass declares a field called `cmu`, but the docstring formula in item 6 and elsewhere refers to `p.cmu`. These are different names. A reader could be confused about which is correct, or whether one is an alias of the other.
*Module's choice:* Uses `p.cmu` (matching the field name on `StrategyParameters`).

---

**10. Bundle section: Architecture — "the objective is minimised".**
*Problem:* The convention states minimisation but does not say what happens when two solutions have equal fitness. The `ranked` function contract says ties are broken by original order, but the bundle does not confirm that this tie-breaking propagates correctly through the rank-μ term of the covariance update.
*Module's choice:* Relies on `ranked` to provide a stable sort; no additional tie-breaking logic is added.

---

**11. Bundle section: Architecture — "open choice: loops, comprehensions or helper functions".**
*Problem:* The bundle explicitly leaves this open but provides no guidance on whether performance matters for the target dimensions (up to ~10 coordinates). The module uses a mix of list comprehensions and explicit nested `for` loops without justification.
*Module's choice:* Uses list comprehensions where natural (e.g., building vectors) and explicit triple-nested loops for the rank-μ outer-product accumulation, favouring readability over uniformity.

---

**12. Bundle section: Public contract — `tell` raises ValueError.**
*Problem:* The Raises section says "the length of a solution does not fit parameters" should raise ValueError. The module checks this indirectly: if a solution has the wrong length, the call to `minus(sol, new_mean_vec)` (from linalg) will raise ValueError. But the bundle does not say whether `tell` should check individual solution lengths itself or rely on downstream functions.
*Module's choice:* Does not explicitly check each solution's length; relies on `new_mean` and `ranked` to raise if a solution is too short or too long.

---

**13. Bundle section: Architecture — "a function returns new lists or tuples and changes no argument".**
*Problem:* The convention says functions return "new lists or tuples". It does not say when a function should return a list versus a tuple. `initial_state` and `tell` both produce `State` objects whose fields are tuples, but intermediate computations use lists freely. The boundary between internal (list) and external (tuple) representation is left to the implementer.
*Module's choice:* All State fields are tuples; all intermediate variables are lists.

---

**14. Bundle section: Architecture — "open choice: private helpers and their names".**
*Problem:* No guidance on whether extracting helper functions would improve testability or clarity, nor what naming convention to use for them. The module introduces no private helpers.
*Module's choice:* All logic is inlined into `tell` with comments as section separators; no private helpers are defined.

---

**15. Bundle section: Public contract — `State` dataclass field types.**
*Problem:* The type annotations say `tuple[float, ...]` for vectors and `tuple[tuple[float, ...], ...]` for the covariance matrix. Python's runtime does not enforce these; a caller could pass lists instead. The bundle says "the state cannot be changed" but relies solely on `frozen=True` for immutability of the dataclass itself, not of its contents (a tuple is immutable, but if someone constructed a State with list fields it would silently accept them).
*Module's choice:* Constructs tuples explicitly in both `initial_state` and `tell`, trusting that callers who construct `State` directly will also use tuples. No runtime type-checking is added.

---

**16. Bundle section: Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public name".**
*Problem:* The convention requires an example for every public name, but the bundle only provides examples in the contract stubs. The module must decide whether to add additional examples beyond those given (e.g., for `tell` showing multiple steps).
*Module's choice:* Replicates exactly the docstring and examples from the public contract; adds no new examples.

---

**17. Bundle section: Public contract — `tell` docstring, step 3 formula.**
*Problem:* The formula for `path_sigma` uses `C**(-1/2)` which requires computing an eigendecomposition every step. The bundle acknowledges this in UPD-5 ("the update needs its inverse root") but does not discuss what happens when eigenvalues are zero or negative (which would make `sqrt(d)` undefined). No guard is specified.
*Module's choice:* Computes `1/sqrt(eigenvalue)` without checking for non-positive values; relies on the covariance matrix remaining positive definite by construction.

---

**18. Bundle section: Architecture — "open choice: the wording of error messages".**
*Problem:* The bundle leaves error message wording open but does not say whether tests check exact strings or just the exception type. If tests use `pytest.raises(ValueError, match=...)`, the wording matters; if they only check the type, it does not.
*Module's choice:* Writes descriptive f-string messages that include the offending values (e.g., `"expected {parameters.popsize} solutions, got {len(solutions)}"`).

---

**19. Bundle section: Public contract — `tell` docstring, step 6 c1a formula.**
*Problem:* The formula for `c1a` is given as `p.c1 * (1 - (1 - hsig) * p.cc * (2 - p.cc))`. When `hsig = 0`, this becomes `p.c1 * (1 - p.cc * (2 - p.cc))`. The test `test_a_very_long_step_stalls_the_path_of_the_covariance_matrix` checks exactly this. But the bundle does not explain *why* hsig=0 should reduce the decay of C — it is a design choice from purecma that the module must replicate without understanding its theoretical justification from the bundle alone.
*Module's choice:* Implements the formula as given; trusts the provenance decision "follows-purecma".

---

**20. Bundle section: Public contract — `tell` signature.**
*Problem:* The parameter is named `parameters` in the public contract but the module uses `p = parameters` as a local alias. This is fine, but the bundle does not specify whether the function should accept keyword arguments or enforce positional-only ordering. A caller using keywords (e.g., `tell(state=..., solutions=...)`) would work differently depending on whether the signature were made positional-only.
*Module's choice:* Uses the default Python calling convention (no positional-only markers), matching the public contract exactly.
