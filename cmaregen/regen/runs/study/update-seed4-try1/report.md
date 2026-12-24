# Ambiguities, silences and contradictions in the bundle

---

1. **Unused import: `dot` from `cmaregen.linalg`**
   - *Bundle section:* Public contract imports / Architecture (`allowed`).
   - *Problem:* The module imports `dot`, but never uses it; the author wrote private helpers `_matvec` and `_matvec_transpose` instead. Either `dot` was intended for those operations or its import is gratuitous.
   - *Module's choice:* Imports `dot` (matching the contract) but ignores it, writing its own matrix-vector helpers.

2. **Unused import: `e` from `math`**
   - *Bundle section:* Public contract imports.
   - *Problem:* The bundle lists `from math import e, exp, sqrt`. The constant `e` is never used in the module body; only `exp` and `sqrt` are called.
   - *Module's choice:* Imports `e` (matching the contract) but never references it.

3. **Unused import: `Sequence` from `typing`**
   - *Bundle section:* Public contract imports / Architecture (`allowed`).
   - *Problem:* The module imports `Sequence` from `typing`, but with `from __future__ import annotations` every annotation is a string and never evaluated at runtime, so the name serves no purpose. Moreover, Python 3.13 provides `collections.abc.Sequence`; importing it from `typing` is redundant.
   - *Module's choice:* Imports `Sequence` from `typing` (matching the contract) but relies on it only in string annotations that are never resolved at runtime.

4. **Unused import: `minus` and `plus` from `cmaregen.linalg`**
   - *Bundle section:* Architecture (`allowed`).
   - *Problem:* The module imports `dot`, `eigh`, `eye`, `minus`, `plus`. While all five are used (see items 10–12 for `dot`), the bundle does not state which subset of the allowed linalg functions the implementation should actually call. It is ambiguous whether calling private helpers instead of `dot` violates a "use what you import" expectation or merely wastes an import.
   - *Module's choice:* Imports all five; uses `minus`, `plus`, `eigh`, and `eye`; does not use `dot`.

5. **Private helper `_ranked` duplicates the public `cmaregen.recombination.ranked`**
   - *Bundle section:* Architecture (`depends_on`: cmaregen.recombination) / Public contract of recombination.
   - *Problem:* The bundle lists `cmaregen.recombination` as a dependency and its contract exposes `ranked(solutions, fitnesses)` which sorts by ascending fitness with stable tie-breaking. The module does not import or call this function; instead it defines `_ranked`, a private helper that performs the same sort. This is wasteful duplication and potentially divergent if the two implementations differ in edge cases (e.g., NaN handling).
   - *Module's choice:* Defines its own `_ranked` with identical semantics (ascending fitness, stable via `(fitness, index)` key) but does not import `cmaregen.recombination.ranked`.

6. **Rank-μ term: ambiguity about which mean is subtracted**
   - *Bundle section:* Intent UPD-5 ("a fault in … the old mean of the rank-mu term"), Public contract formula step 6.
   - *Problem:* The formula says `d_k` is "the solution of rank k minus m", and "m" was defined as "the old mean". However, by the time step 6 runs, a new mean has already been computed in step 2. The bundle never states explicitly whether the rank-μ term should subtract the *old* mean (from `state.mean`) or the *newly computed* mean. UPD-5 calls this out as a potential fault but does not resolve it.
   - *Module's choice:* Subtracts the **old** mean (`state.mean`), matching the formula's definition of `m`.

7. **hsig threshold: strict vs. non-strict inequality**
   - *Bundle section:* Public contract formula step 4 ("is smaller than").
   - *Problem:* The docstring says hsig is 1 if the ratio "is smaller than" a threshold, implying a strict `<`. The bundle does not discuss whether equality should also trigger hsig = 1. In floating-point code this distinction rarely matters but could in principle affect reproducibility with pycma.
   - *Module's choice:* Uses strict `<`, matching the docstring wording.

8. **hsig type: int vs. float**
   - *Bundle section:* Public contract formula step 4 ("1 if … and else 0").
   - *Problem:* The bundle does not specify whether hsig should be an `int` (0 or 1) or a `float` (0.0 or 1.0). Since hsig is used in arithmetic with floats, either works, but consistency matters for type-checking and equality tests.
   - *Module's choice:* Uses `float` (`hsig = 1.0` / `hsig = 0.0`).

9. **Division-by-zero guard for the decay factor in hsig**
   - *Bundle section:* Public contract formula step 4; Intent UPD-3 ("A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else").
   - *Problem:* The decay factor `1 - (1 - cs)^(2*evaluations/popsize)` can be zero or negligibly small for very large `cs` approaching 1, causing a division by zero. The bundle does not address this edge case.
   - *Module's choice:* Adds a guard: the hsig condition only fires when `decay_factor > 0`, defaulting to `hsig = 0.0` otherwise.

10. **Unused import of `eigh`: actually used**
    - *Bundle section:* Architecture (`depends_on`).
    - *Problem:* (Not a problem per se — listed here because the module imports it and uses it correctly; included for completeness of the audit.)
    - *Module's choice:* Calls `eigh(list(state.covariance))` to get eigenvalues and basis, then computes C^(-1/2) via B diag(1/√d) B^T as specified.

11. **Unused import of `eye`: actually used**
    - *Bundle section:* Architecture (`depends_on`).
    - *Module's choice:* Calls `eye(dimension)` in `initial_state` to build the identity covariance matrix, then converts rows to tuples.

12. **Conversion of State fields from lists to tuples at return time**
    - *Bundle section:* Intent UPD-2 ("its vectors and the rows of its matrix are tuples"), Convention ("a function returns new lists or tuples").
    - *Problem:* The convention says "returns new lists **or** tuples", leaving it ambiguous whether `State` fields should be tuples. UPD-2 is explicit that they must be tuples, but intermediate computations (e.g., `plus`, `minus`) return lists. The bundle does not specify where the list-to-tuple conversion should happen.
    - *Module's choice:* Converts to tuples in the `State(...)` constructor call at the end of `tell`.

13. **`_matvec_transpose`: reimplements what `dot(matrix, vector, transpose=True)` provides**
    - *Bundle section:* Contracts of dependencies (linalg.dot).
    - *Problem:* The bundle's linalg contract exposes `dot(matrix, vector, transpose: bool=False)` which can compute B^T y. The module imports `dot` but does not use it; instead it defines `_matvec_transpose`. It is unclear whether this was intentional (to avoid a dependency on the exact semantics of `dot`) or an oversight.
    - *Module's choice:* Writes its own `_matvec_transpose` and ignores the imported `dot`.

14. **Validation order: which error fires first**
    - *Bundle section:* Intent UPD-6, Provenance (argument-errors).
    - *Problem:* The bundle says parameters whose dimension differs from the state raise ValueError, and solutions/fitnesses that don't fit also raise ValueError. It does not specify whether the dimension check should precede or follow the length checks. If both are wrong simultaneously, which error message appears?
    - *Module's choice:* Checks `parameters.dimension` against `len(state.mean)` first, then checks fitness count, then solution lengths.

15. **The bundle says "the update is the method tell of purecma" but also says to write from formulas**
    - *Bundle section:* Purpose ("The update is the method `tell` of the module purecma"), Provenance follows-purecma decision (2) ("written anew from the formulas").
    - *Problem:* These two statements pull in opposite directions: one says "follow purecma exactly", the other says "write it fresh". If a formula in the docstring differs from what purecma actually does, which takes precedence? The bundle never resolves this.
    - *Module's choice:* Follows the formulas as stated in the public contract docstring of `tell`, treating them as the authoritative specification.

16. **No check that `len(solutions) == popsize`**
    - *Bundle section:* Intent UPD-6 ("solutions … whose number or length does not fit"), Provenance argument-errors (2).
    - *Problem:* The module validates `len(fitnesses)` against `popsize` and each solution's length against `dimension`, but never checks that the total number of solutions equals `popsize`. If fewer solutions are passed, `_ranked` silently produces a shorter list and the rank-μ loop runs over indices up to `mu - 1`, which may exceed the actual count.
    - *Module's choice:* Does **not** check `len(solutions) == popsize`; relies on downstream code (e.g., `new_mean`) or on index errors to catch this case.
