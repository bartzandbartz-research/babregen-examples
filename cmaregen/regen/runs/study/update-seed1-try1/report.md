# Ambiguities, silences and contradictions in the bundle

1. **Bundle section: Architecture — "open choice: private helpers and their names" / Convention — "import nothing outside depends_on"**  
   Problem: The module performs a function-local import of `ranked` from `cmaregen.recombination` inside the body of `tell`, rather than at the top level. The bundle does not say whether function-scoped imports are acceptable or whether all imports must be at the top of the file.  
   Module's choice: Uses a deferred (function-local) import for `ranked`.

2. **Bundle section: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates"**  
   Problem: The bundle leaves this open but does not say whether calling external helpers is allowed in some places and not others. The module uses hand-written nested loops for the covariance update and the `C**(-1/2) * y` product while delegating other vector operations to library functions (`minus`, `new_mean`).  
   Module's choice: Uses explicit nested `for` loops wherever a sum over coordinates is needed in the core algebraic formulas, rather than calling `dot` or similar.

3. **Bundle section: Architecture — "open choice: the names of local variables"**  
   Problem: The bundle leaves this open. Some variable names are close to the mathematical notation of the docstring (e.g., `p_cs`, `s`, `y`) while others diverge (`inv_sqrt_y` for z, `raw_mean` for the new mean).  
   Module's choice: Uses abbreviated and descriptive local names that sometimes mirror the formulas and sometimes add clarity over them.

4. **Bundle section: Intent UPD-2 — "A state cannot be changed, and its vectors and the rows of its matrix are tuples"**  
   Problem: The bundle says a frozen dataclass prevents attribute reassignment but does not address whether nested sequences must also be immutable (tuples vs. lists). A `@dataclass(frozen=True)` in Python freezes only the top-level fields; the inner containers can still be mutable if they are lists.  
   Module's choice: Converts every sequence field to a tuple (`tuple(...)`) so that all vectors and matrix rows are tuples, matching the intent literally.

5. **Bundle section: Intent UPD-4 — "A very long step sets hsig to 0"**  
   Problem: The bundle says `hsig` is set to 0 for a "very long step" but does not specify whether this is an independent branch in the code or falls out of the general inequality. In particular, when the path_sigma norm is exactly zero (the mean has not moved), the denominator `1 - (1-cs)^(2*evaluations/popsize)` can be very small, risking division by zero or a misleading threshold comparison.  
   Module's choice: Adds an explicit guard: if `sum(path_sigma**2) == 0.0`, set `hsig = 1.0` unconditionally, bypassing the inequality check entirely.

6. **Bundle section: Public contract — docstring formula for step 4 (hsig)**  
   Problem: The formula in the docstring says hsig is 1 if `sum(path_sigma**2) / N / (1 - (1-p.cs)**(2*evaluations/p.popsize))` is smaller than `2 + 4/(N+1)`. It does not say what happens when the denominator is zero or negative. On the very first call to `tell`, `state.evaluations` is 0, so the exponent `2 * 0 / popsize = 0`, and `(1-cs)^0 = 1`, making the denominator exactly 0.  
   Module's choice: The guard from item 5 prevents reaching the division in this case (the path_sigma is all zeros on the first step when starting from a zero mean, so `squared_sum == 0.0` and hsig is set to 1 without dividing). For later steps where evaluations > 0, the denominator is positive.

7. **Bundle section: Intent UPD-5 — "every field of the state equals the state of purecma within 1e-9"**  
   Problem: The bundle says the eigendecomposition method is an open choice (Jacobi vs. tridiagonal QL). Different methods produce different bases B for degenerate or near-degenerate eigenvalues, which could affect `C**(-1/2)` and hence the state. The tolerance of 1e-9 must be achievable regardless of the eigensolver used.  
   Module's choice: Delegates to whatever `cmaregen.linalg.eigh` provides (described as a cyclic Jacobi method in the provenance section) without adding any post-processing or symmetrisation step.

8. **Bundle section: Public contract — docstring formula for step 3 (path_sigma)**  
   Problem: The formula says `(1-p.cs)*path_sigma + sqrt(p.cs*(2-p.cs)*p.mueff)/s * z` where `z = C**(-1/2) * y`. It does not specify whether the division by sigma happens before or after multiplication with z, nor how to handle eigenvalues that are zero or very small.  
   Module's choice: Divides by `state.sigma` once (as a scalar factor `cs_factor`) and skips eigenvalues that are ≤ 0 in the sum for `C**(-1/2) * y`.

9. **Bundle section: Public contract — docstring formula for step 6 (covariance)**  
   Problem: The formula writes `(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + ...` but does not specify whether `path_c` here is the old or the new evolution path. Step 5 computes the new `path_c`, and step 6 uses it; however, in purecma the rank-one update sometimes uses the old path (before the hsig-gated update).  
   Module's choice: Uses the *new* `path_c` (computed in step 5 of the same tell call) for the rank-one term, which matches the docstring formula literally.

10. **Bundle section: Architecture — convention "a function returns new lists or tuples and changes no argument"**  
    Problem: The module converts input sequences to lists before passing them to `eigh` (`[list(row) for row in state.covariance]`). This is a defensive copy but the bundle does not specify whether such conversions are expected or whether the linalg functions should accept any sequence.  
    Module's choice: Makes explicit copies (to lists) of every input before passing it to library functions, ensuring no mutation of arguments can leak through.

11. **Bundle section: Intent UPD-6 — argument validation**  
    Problem: The bundle says that mismatched dimensions between `parameters` and `state`, or wrong counts/lengths in solutions/fitnesses, raise ValueError. It does not specify the order of checks or whether all checks must happen before any arithmetic.  
    Module's choice: Performs all validations (dimension match, popsize count, fitness count, solution length) before any computation begins, as stated in a code comment.

12. **Bundle section: Public contract — docstring for `tell`, step 7 (sigma)**  
    Problem: The formula is `s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2)/N - 1) / 2))`. It does not clarify whether the cap of 1 applies to the entire exponent or only to a sub-expression. In purecma the cap is on the product `cs/damps * (...)`, so `min(1, ...)` wraps that whole product before dividing by 2.  
    Module's choice: Applies `min(1.0, p_cs / parameters.damps * (squared_sum / n - 1) / 2)` — i.e., the min is over the entire expression including the `/2` division, which means the cap is effectively on half the raw value.

13. **Bundle section: Architecture — "convention: Google-style docstring with a live Examples block for every public name"**  
    Problem: The bundle requires an Examples block for every public name but does not say whether these examples must actually run and produce correct output, or merely be syntactically valid.  
    Module's choice: Includes `{python}` fenced code blocks in the docstrings of `State`, `initial_state` and `tell` that import from sibling modules and call functions; they are intended to be executable.

14. **Bundle section: Intent UPD-3 — "the mean is new_mean of the solutions"**  
    Problem: The bundle says the new mean equals `new_mean(solutions, fitnesses, parameters)`, which internally ranks by fitness and computes a weighted average. It does not say whether `tell` should also validate that the number of solutions matches popsize before calling `new_mean`, or whether it can rely on `new_mean` to do so.  
    Module's choice: Validates all counts and lengths explicitly in `tell` *before* calling `new_mean`, with a comment noting that `new_mean` re-checks but this keeps the contract local.

15. **Bundle section: Public contract — `tell` docstring, step 6**  
    Problem: The formula says `d_k is the solution of rank k minus m`. It does not specify whether "rank" means the index in the sorted order (0-based or 1-based) or some other notion. In particular, it must be clear that only the top μ solutions contribute and their weights are indexed from 0 to μ-1.  
    Module's choice: Uses `best = ranked(solutions, fitnesses)` which returns solutions sorted best-first, then iterates `for k in range(mu)` with `weights[k]`, matching the zero-based indexing convention of the bundle.

16. **Bundle section: Architecture — "allowed, what update may import: linalg, parameters, recombination"**  
    Problem: The module imports `dot` and `eigh` from `cmaregen.linalg` at the top level but never uses `dot`. It also imports `minus` which it does use. The bundle says these are allowed but does not require that all imported names be used.  
    Module's choice: Imports `dot`, `eigh`, `eye` and `minus` from linalg; only `eigh`, `eye` and `minus` are actually called in the code.

17. **Bundle section: Intent UPD-4 — "the step size grows by the factor e at most"**  
    Problem: The intent says the step size grows by a factor of *e* at most, implying the exponent is capped at 1 (since exp(1) = e). However, if `sum(path_sigma**2)/N - 1` is very negative (the path has shrunk), the formula can produce an arbitrarily small sigma. The bundle does not discuss a floor on the step size.  
    Module's choice: Applies no lower bound; sigma can shrink without limit when the exponent is very negative, matching purecma's behaviour.

18. **Bundle section: Architecture — "convention: numbers are Python floats"**  
    Problem: The bundle says all numbers should be floats but does not specify whether inputs (e.g., `start`, `solutions`) that arrive as integers must be converted to floats in the return value, or only in intermediate computations.  
    Module's choice: Converts every coordinate of `start` to float via `float(value)` in `initial_state`, and converts the raw mean from `new_mean`'s output (already a list of floats) directly into a tuple without further conversion.

19. **Bundle section: Public contract — docstring for hsig**  
    Problem: The formula uses `2 * evaluations / popsize` as an exponent on `(1 - p.cs)`. When this is 0 (first step, evaluations=0), the expression `(1-cs)^0 = 1`, making the denominator zero. The bundle does not address this edge case in the formula itself; it relies on the guard condition being met.  
    Module's choice: Relies on `squared_sum == 0.0` to short-circuit before division, which holds for the first step from a zero-mean state but would also need to hold for any state where all path_sigma values are zero (e.g., after many steps with hsig=0 and no mean movement).

20. **Bundle section: Architecture — "open choice: the method of the eigendecomposition"**  
    Problem: The bundle says this is an open choice but the module does not implement its own eigendecomposition; it delegates to `cmaregen.linalg.eigh`. The provenance section says eigh uses a cyclic Jacobi method. The module's correctness depends on this external implementation being correct, but the bundle provides no fallback or verification.  
    Module's choice: Trusts `eigh` completely and does not add any symmetrisation, eigenvalue clamping, or post-processing of its output.

21. **Bundle section: Public contract — docstring formula for covariance, step 6**  
    Problem: The formula writes `(1 - c1a - p.cmu) * C` but does not guarantee that this coefficient is non-negative. If `c1a + cmu > 1`, the old covariance contributes a negative multiple, which could break positive-definiteness. The bundle's evaluation UPD-5 checks for positive definiteness but the formula itself has no guard.  
    Module's choice: Applies the formula literally without clamping or adjusting the coefficient `(1 - c1a - cmu)`.

22. **Bundle section: Intent UPD-6 — "Parameters for another dimension than that of the state raise ValueError"**  
    Problem: The bundle says this raises ValueError but does not say whether `tell` should also check that `parameters.popsize == len(solutions)` and `len(fitnesses) == len(solutions)`, or only check dimensions. The docstring of `tell` mentions all three checks, but the intent item UPD-6 only explicitly names the dimension mismatch.  
    Module's choice: Checks all four conditions (dimension match, popsize count, fitness count, solution length) and raises ValueError for each independently with a distinct message.

23. **Bundle section: Architecture — "convention: one module per unit; the package __init__ re-exports the public names"**  
    Problem: The bundle says `__init__.py` re-exports three names but does not specify which three. From context (the consumers section and the public contract), these are `State`, `initial_state` and `tell`. However, `StrategyParameters` is also used in the signature of `tell` and might need to be exported too.  
    Module's choice: Exports only `State`, `initial_state` and `tell` from this module; `StrategyParameters` is imported from `cmaregen.parameters` by consumers as needed.

24. **Bundle section: Public contract — docstring formula for step 3**  
    Problem: The formula writes `C**(-1/2) * y` but does not specify the order of operations: is it `(B * diag(1/sqrt(d))) * (B^T * y)` or `B * (diag(1/sqrt(d)) * (B^T * y))`? These are mathematically equivalent but differ in floating-point rounding.  
    Module's choice: Computes the product as a single double loop that accumulates `basis[i][k] * y[k] / sqrt(eigenvalues[k])` for each k, which corresponds to the matrix product `B * diag(1/sqrt(d)) * B^T * y` applied element by element.

25. **Bundle section: Architecture — "convention: a vector is a sequence of numbers and a matrix a sequence of rows"**  
    Problem: The module stores state fields as tuples of floats (for vectors) and tuples-of-tuples (for the covariance matrix). However, intermediate computations use lists for efficiency. The bundle does not specify when to convert between representations.  
    Module's choice: Uses lists throughout all intermediate computation and converts to tuples only at the point of constructing the return `State`.

26. **Bundle section: Intent UPD-4 — "both paths are the move of the mean times their factor"**  
    Problem: The intent says both paths equal "the move of the mean times their factor" on the first step from the identity. This is only true if `hsig = 1` and the old paths are zero (which they are). However, the path_sigma formula involves `C**(-1/2) * y`, not just `y`. When C is the identity, `C**(-1/2)` is also the identity so it reduces to `y`, but this equivalence is implicit.  
    Module's choice: Computes `C**(-1/2) * y` through the full eigenvalue decomposition even on the first step, relying on the fact that for the identity matrix all eigenvalues are 1 and the basis is the identity, so the result equals `y`.

27. **Bundle section: Architecture — "open choice: the wording of error messages"**  
    Problem: The bundle leaves this open but does not specify whether error messages should be machine-parseable or follow any convention (e.g., starting with a capital letter, ending with a period).  
    Module's choice: Uses lowercase messages without trailing periods, formatted as f-strings that include the relevant numbers.

28. **Bundle section: Public contract — `tell` signature**  
    Problem: The bundle shows `parameters: StrategyParameters` in the signature but does not say whether `StrategyParameters` must be imported at the top level or can be a forward reference / string annotation.  
    Module's choice: Imports `StrategyParameters` from `cmaregen.parameters` at the top level and uses it directly as a type annotation.

29. **Bundle section: Intent UPD-5 — "The covariance matrix is symmetric"**  
    Problem: The bundle requires symmetry but does not specify whether this must be enforced by construction (e.g., computing only the upper triangle and mirroring) or whether it follows from the formulas alone. Floating-point errors in the rank-mu sum could break exact symmetry.  
    Module's choice: Computes all entries `(i, j)` independently using the same formula for both `(i,j)` and `(j,i)`, relying on the mathematical symmetry of the outer products `path_c[i]*path_c[j]` vs `path_c[j]*path_c[i]` (which are equal by commutativity of multiplication). No explicit symmetrisation step is added.

30. **Bundle section: Architecture — "convention: Python >= 3.13"**  
    Problem: The module uses `tuple[float, ...]` type annotations in the dataclass fields, which requires Python 3.9+ for runtime subscripting of built-in types. It also uses `from __future__` not at all, relying on PEP 604
