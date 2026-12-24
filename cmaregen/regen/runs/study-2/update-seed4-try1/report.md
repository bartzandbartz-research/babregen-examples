# Ambiguities, silences and contradictions in the bundle

1. **Bundle section: Architecture / open choice — "the method of the eigendecomposition"**  
   Problem: The bundle says the eigendecomposition method is an open choice (Jacobi rotations, tridiagonal form and QL), but `cmaregen.linalg.eigh` is a fixed dependency whose implementation is not shown.  
   Module’s choice: It delegates to `eigh([list(row) for row in state.covariance])` and assumes the returned eigenvalues/basis satisfy the contract that `C = B diag(eigenvalues) B^T`.

2. **Bundle section: Architecture / open choice — "loops, comprehensions or helper functions"**  
   Problem: The bundle explicitly leaves implementation style open, but does not specify whether vector/matrix sums should be written as loops, comprehensions or helpers.  
   Module’s choice: It uses explicit loops for rank-one and rank-mu updates and small private helpers for tuple conversion and basis application.

3. **Bundle section: Architecture / open choice — "private helpers and their names"**  
   Problem: The bundle does not prescribe private helper names, but the module introduces several.  
   Module’s choice: It chooses `_identity`, `_eye_list`, `_rows_to_tuples`, `_to_float_tuple`, `_apply_basis` and `_check_fit`.

4. **Bundle section: Architecture / open choice — "the wording of error messages"**  
   Problem: The bundle requires `ValueError`s but not their exact text.  
   Module’s choice: It invents concrete messages such as `"start must have at least one coordinate"` and messages about incompatible solution lengths/dimensions.

5. **Bundle section: Public contract / Architecture — imports**  
   Problem: The architecture says the module may import only `linalg`, `parameters` and `recombination`; it also mentions standard-library-only conventions, but does not explicitly enumerate allowed third-party or standard imports in this module.  
   Module’s choice: It imports only standard-library names (`math`, `dataclasses`, `typing`) plus the three permitted project modules.

6. **Bundle section: UPD-1 / Public contract — empty start validation**  
   Problem: The bundle says an empty `start` raises `ValueError`; it does not say whether non-float inputs should be rejected or converted.  
   Module’s choice: It rejects only empty starts and converts all coordinates with `float(...)`.

7. **Bundle section: UPD-1 / Public contract — invalid sigma**  
   Problem: The bundle says a step size that is not positive raises `ValueError`, but does not say how NaN should behave beyond the comparison result.  
   Module’s choice: It uses `if not (sigma > 0)`, so NaN also raises `ValueError`.

8. **Bundle section: Architecture / convention — numbers are Python floats**  
   Problem: The bundle says numbers are Python floats, but inputs may be integers or other numeric types.  
   Module’s choice: It converts mean coordinates and sigma to `float` in `initial_state`, and returns new state fields as tuples/floats.

9. **Bundle section: UPD-2 / Public contract — State immutability**  
   Problem: The bundle says the state cannot be changed, but Python dataclasses need explicit frozen behaviour.  
   Module’s choice: It declares `@dataclass(frozen=True)` and stores vectors/matrix as tuples.

10. **Bundle section: UPD-2 / Public contract — covariance representation**  
    Problem: The bundle says the covariance matrix is a tuple of rows that are tuples, but does not say whether symmetry must be enforced by averaging or copying only one triangle.  
    Module’s choice: It stores whatever symmetric matrix results from its update and assumes the input covariance is symmetric.

11. **Bundle section: UPD-3 / Public contract — evaluation count**  
    Problem: The bundle says evaluations grows by `popsize`, but does not say whether it should also validate that the caller used exactly that number of points.  
    Module’s choice: It adds `parameters.popsize` and separately checks that `solutions` has length `parameters.popsize`.

12. **Bundle section: UPD-3 / Public contract — mean update**  
    Problem: The bundle says the new mean is `new_mean(solutions, fitnesses, p)`, but does not specify whether this function sorts internally or expects sorted input.  
    Module’s choice: It calls `new_mean` directly and assumes it implements ranking/weighted averaging according to its contract.

13. **Bundle section: UPD-4 / Public contract — rank-mu term ordering**  
    Problem: The bundle says the covariance sum runs over the `p.mu` best solutions, but does not say whether `tell` must sort the supplied points before applying weights.  
    Module’s choice: It takes the first `mu` entries of `solutions` in their original order for the rank-mu term and explicitly comments that this follows purecma behaviour rather than re-sorting.

14. **Bundle section: UPD-4 / Public contract — origin of rank-mu steps**  
    Problem: The bundle says each `d_k` is "the solution of rank k minus m", but does not say whether `m` means the old mean or the new mean in that formula.  
    Module’s choice: It subtracts the old mean, `state.mean`, from each selected solution.

15. **Bundle section: UPD-4 / Public contract — use of sigma**  
    Problem: The bundle gives formulas with `/ s` and `/ s**2`, but does not explicitly say whether those are old or new step sizes.  
    Module’s choice: It uses the old `state.sigma` in path updates, covariance scaling and rank-mu division.

16. **Bundle section: UPD-4 / Public contract — hsig denominator**  
    Problem: The bundle specifies the hsig condition but not what should happen if the denominator is zero or non-positive.  
    Module’s choice: It sets `hsig = 0.0` whenever `denominator <= 0`.

17. **Bundle section: UPD-4 / Public contract — very long step and covariance path**  
    Problem: The bundle says a very long step can set hsig to zero, but does not say whether the rank-one term should then be omitted entirely or replaced by a corrected formula.  
    Module’s choice: It still includes `p.c1 * new_path_c * new_path_c^T`; when `hsig == 0`, the new path remains zero in that test scenario, so the rank-one contribution is zero.

18. **Bundle section: UPD-4 / Public contract — step-size cap**  
    Problem: The bundle says the step size grows by factor `e` at most for a very long step, but does not say whether negative exponents should also be capped below.  
    Module’s choice: It applies `min(1.0, exponent_argument)` exactly as written, so only large positive exponents are capped; small/negative exponents pass through.

19. **Bundle section: UPD-5 / Public contract — reference equality**  
    Problem: The bundle says the state should match purecma within `1e-9`, but does not specify absolute versus relative tolerance or how covariance symmetry should be compared.  
    Module’s choice: It relies on the module producing values that tests can compare with their chosen tolerances; it does not itself implement tolerance logic.

20. **Bundle section: UPD-5 / Public contract — positive definite covariance**  
    Problem: The bundle requires every step to leave a symmetric covariance matrix with strictly positive eigenvalues, but the update formulas alone cannot guarantee that for arbitrary inputs.  
    Module’s choice: It performs no positivity repair or projection; it assumes parameters and states are valid enough for the arithmetic to preserve meaningfulness.

21. **Bundle section: UPD-6 / Public contract — validation scope**  
    Problem: The bundle requires errors when solutions, fitness values or solution lengths do not fit parameters, but does not say whether every coordinate value must be numeric.  
    Module’s choice: It checks only counts and dimension compatibility; invalid non-numeric coordinates are left to fail later in arithmetic.

22. **Bundle section: UPD-6 / Public contract — state versus parameters dimension**  
    Problem: The bundle says mismatched `parameters.dimension` should raise `ValueError`, but does not say whether the covariance/path lengths also need checking against that dimension.  
    Module’s choice: It checks only `len(state.mean)` against `parameters.dimension`; malformed covariance or paths are not validated there.

23. **Bundle section: Public contract — docstring formula for path_sigma**  
    Problem: The public-contract docstring writes the step-size path update using `/ s`, while the implementation computes a factor with `/ state.sigma`. This is consistent, but the bundle does not define whether `s` in prose means old or new sigma.  
    Module’s choice: It interprets `s` as the old step size throughout.

24. **Bundle section: Public contract — covariance formula**  
    Problem: The public-contract docstring says covariance is `(1 - c1a - p.cmu) * C + ...`, but does not state whether `c1a` should be computed from new or old hsig in edge cases.  
    Module’s choice: It computes `hsig` once for the current step and uses it both for `path_c` and `c1a`.

25. **Bundle section: Public contract — return type of matrix rows**  
    Problem: The bundle says vectors/matrix rows are tuples, but dependencies often use lists internally.  
    Module’s choice: It converts matrices to nested tuples only when constructing the returned `State`, while using mutable local lists during computation.

26. **Bundle section: Consumers — package re-exports**  
    Problem: The bundle says `src/cmaregen/__init__.py` re-exports three public names, but does not show that file or specify exact import style.  
    Module’s choice: It defines the names at module level so they can be imported/re-exported by whatever `__init__.py` exists.

27. **Bundle section: Durable evaluations — reference state**  
    Problem: The tests contain hard-coded purecma reference values, but the bundle does not expose a runtime requirement that this module match those literals exactly beyond tolerance-based tests.  
    Module’s choice: It follows the formulas and purecma-oriented comments rather than embedding reference constants.

28. **Bundle section: Durable evaluations — deterministic points**  
    Problem: The test helper generates points deterministically from sine values, but the bundle does not say whether `tell` may assume any ordering or distribution of solutions.  
    Module’s choice: It treats input order as caller-provided and only uses first-`mu` ordering for the rank-mu term.

29. **Bundle section: Durable evaluations — fitness semantics**  
    Problem: The bundle says minimisation, but `tell` does not itself compare fitness values except by passing them to `new_mean`.  
    Module’s choice: It relies on `new_mean`/ranking to interpret smaller fitness as better.

30. **Bundle section: Public contract — examples and docstrings**  
    Problem: The bundle requires live example blocks for public names, but does not say whether private helpers need documentation or type hints.  
    Module’s choice: It documents public names thoroughly and gives concise docstrings to most private helpers as well.

31. **Bundle section: Architecture — standard library only**  
    Problem: The bundle says dependencies stay empty and examples use the standard library, but does not explicitly forbid `from __future__ import annotations` or typing constructs.  
    Module’s choice: It uses `from __future__ import annotations`, dataclasses and typing imports from the standard library.

32. **Bundle section: Public contract — Sequence versus tuple/list**  
    Problem: The bundle accepts sequences for vectors/matrices but stores tuples in state; it does not specify whether returned means should be lists or tuples.  
    Module’s choice: It returns tuples in `State` and uses local lists for arithmetic.

33. **Bundle section: Public contract — `dot` semantics**  
    Problem: The bundle depends on a matrix-vector product whose exact transpose convention is documented but not implemented here; the module must interpret that convention correctly.  
    Module’s choice: It calls `dot(..., transpose=True)` for `B^T y` and `transpose=False` for `B y`.

34. **Bundle section: Public contract — eigenvalue ordering**  
    Problem: The bundle says `eigh` returns increasing eigenvalues, but does not say whether zero or negative eigenvalues are rejected before forming `1 / sqrt(d)`.  
    Module’s choice: It assumes all eigenvalues are positive and computes reciprocals of square roots without checking.

35. **Bundle section: UPD-2 — mutation of solutions**  
    Problem: The bundle says `tell` changes neither old state nor solutions, but does not say whether it may mutate intermediate copies derived from them.  
    Module’s choice: It creates new lists/tuples for computations and never writes into input sequences except reading elements.

36. **Bundle section: UPD-4 — first step formula test**  
    Problem: The bundle says the first step from identity follows explicit formulas, but does not say whether `hsig` should be computed using the updated evaluations count before or after returning state.  
    Module’s choice: It computes the new evaluation count first and uses it in hsig exactly as required by the docstring.

37. **Bundle section: Public contract — covariance symmetry**  
    Problem: The bundle says C is symmetric but does not say whether asymmetric input should be symmetrised before eigen decomposition or update.  
    Module’s choice: It relies on `eigh` to use `(matrix[i][j] + matrix[j][i]) / 2` if that dependency implements the documented convention; otherwise it assumes valid symmetric C.

38. **Bundle section: Public contract — parameter validation**  
    Problem: The bundle says parameters are frozen and computed elsewhere, but does not say whether `tell` should validate internal parameter consistency such as `weights` length or positivity.  
    Module’s choice: It validates only population size, fitness count and dimension fit; it trusts the parameter object otherwise.

39. **Bundle section: Public contract — step-size exponent argument**  
    Problem: The bundle gives `min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2)` but does not specify floating-point grouping.  
    Module’s choice: It computes the expression in that mathematical order using Python floats.

40. **Bundle section: Public contract — path updates use vector lengths**  
    Problem: The bundle assumes `path_sigma`, covariance and mean have compatible dimension, but does not say which mismatch should raise first.  
    Module’s choice: It checks parameter/state/solution dimensions before arithmetic; other mismatches fail through sequence operations or dot product validation.
