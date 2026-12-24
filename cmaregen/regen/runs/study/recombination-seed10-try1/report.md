# Ambiguity, silence, and contradiction audit of `recombination.py` against its bundle

---

1. **Bundle section: Architecture – "open choice: loops, comprehensions or helper functions for the sums over coordinates"**

   The bundle explicitly leaves open how to compute the weighted coordinate sum in `new_mean`. The module chooses an explicit nested loop (`for k … for i …`) with a mutable accumulator list `[0.0] * dim`, rather than a comprehension, `sum()` call, or helper function. This is the most straightforward approach but is O(μ × N) scalar multiplications done in Python; a vectorised alternative (e.g., using `zip` and `map`) was not taken.

2. **Bundle section: Architecture – "open choice: private helpers and their names"**

   The bundle allows private helper functions but does not require any. The module defines none, keeping all logic inline in the two public functions. This is a valid choice but means there is no place to factor out shared validation or weighting logic if more callers appear later.

3. **Bundle section: Architecture – "open choice: the names of local variables"**

   Entirely open; the module chooses `ordered`, `mu`, `dim`, `weights`, `mean`, `k`, `w`, `i`, `idx`. No ambiguity in behaviour, but noted for completeness.

4. **Bundle section: Architecture – "open choice: the wording of error messages"**

   The bundle says error message wording is open. The module chooses f-strings that include both offending lengths (e.g., `"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"`). This is more informative than a bare `ValueError` but the format is not mandated anywhere.

5. **Bundle section: Architecture – "open choice: the method of the eigendecomposition"**

   Irrelevant to this module (it belongs to `linalg`). Noted only because it appears in the same bundle and does not affect recombination choices.

6. **Bundle section: Public contract – import of `StrategyParameters`**

   The public contract shows `parameters: StrategyParameters` as a type annotation on `new_mean`, but the contract block does not include an explicit `from cmaregen.parameters import StrategyParameters` line at the top of the shown code (it only appears inside docstring examples). The module imports it unconditionally. This is correct per the Architecture section (`allowed: parameters`), but the public contract's presentation could be read as omitting the import, leaving it ambiguous whether `StrategyParameters` should be imported or forward-referenced via a string annotation.

7. **Bundle section: Public contract – unused import**

   The module imports `from collections.abc import Sequence`, which is used in the type annotations of both public functions. However, the bundle's Architecture section says "import nothing outside `depends_on`" and lists only `cmaregen.parameters`. Standard-library imports are presumably allowed (the convention says "standard library only"), but the rule could be read as prohibiting even stdlib imports beyond what `depends_on` names. The module uses it freely; this is almost certainly correct but is a literal reading tension.

8. **Bundle section: REC-1 – stable sort for ties**

   The bundle requires that "solutions of equal fitness keep their order." The module achieves this by relying on Python's `sorted()` being stable (Timsort). This works correctly, but the mechanism is implicit: if someone replaced `sorted` with a non-stable alternative or used `heapq`, the guarantee would break silently. The bundle does not say "use a stable sort" explicitly—it only states the invariant—so this is an implementation-level choice that could surprise a future maintainer.

9. **Bundle section: REC-2 – the worked example**

   The intent says weights 0.75 and 0.25 applied to best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`. Checking: `0.75×0 + 0.25×2 = 0.5`, `0.75×8 + 0.25×2 = 6.5`. This matches the module's logic. No contradiction found here; this is a consistency check that passes.

10. **Bundle section: REC-4 – scope of validation**

    The bundle says `ranked` raises `ValueError` when solutions and fitnesses differ in length, but does *not* say `ranked` should validate against `popsize` or `dimension`. The module correctly validates only the length mismatch in `ranked`, leaving the richer checks to `new_mean`. However, there is an asymmetry: if someone calls `ranked` with a population of the wrong size, no error is raised. This is correct per REC-4 but could be surprising given that `new_mean` does check.

11. **Bundle section: Public contract – `assert isinstance(solution, Sequence)` in `new_mean`**

    The module includes an assertion `assert isinstance(solution, Sequence)  # noqa: type narrowing hint`. This is not mentioned anywhere in the bundle—not as a requirement, not as a convention, not as an error-handling strategy. It appears to be added by the module author for static type-checker benefit. In production with assertions disabled (`python -O`), it has no effect; if assertions are enabled and somehow fail (e.g., a solution that is a generator rather than a sequence), it raises `AssertionError`, not `ValueError`. The bundle's error-handling convention ("argument-errors") prescribes only `ValueError` for bad inputs, so an `AssertionError` is inconsistent with the prescribed error type.

12. **Bundle section: REC-3 – "the mean lies between the best solutions"**

    The evaluation test asserts `min(column) < result[i] < max(column)` (strict inequalities). This holds only if the weights are strictly positive and there are at least two distinct values among the selected points. If all μ best solutions happen to be identical, the mean equals that value and the strict inequality fails—but the test uses a specific example where they differ. The module's code does not enforce this property; it relies on caller-supplied weights being positive. The bundle says weights "are positive" (in the `StrategyParameters` docstring) but does not say `new_mean` should validate that assumption. If someone passes zero or negative weights, the mean could fall outside the range of the best solutions without any error from this module.

13. **Bundle section: Architecture – "convention: a function returns new lists or tuples and changes no argument"**

    The module satisfies this for both functions. `ranked` returns a new list; `new_mean` builds a fresh `[0.0] * dim` accumulator. No mutation of arguments occurs. However, the elements returned by `ranked` are the *same objects* as those in the input (not copies). If a caller mutates a solution after calling `ranked`, both the original and the ranked list see the change. The bundle says "changes no argument" but is silent on whether sub-objects should be deep-copied.

14. **Bundle section: Architecture – "convention: numbers are Python floats"**

    The module initialises the mean accumulator as `[0.0] * dim` (floats), which is correct. However, if a caller passes integer solutions (as in some test examples like `[[4, 0], [0, 0], …]`), the multiplication `w * solution[i]` produces a float only because `w` is a float. If `weights[k]` were somehow an int, and solutions contained ints, the accumulator would still be float due to the `0.0` initialisation plus addition. This is safe in practice but relies on the invariant that weights are floats; no explicit coercion of solution values occurs.

15. **Bundle section: Durable evaluations – `test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions`**

    The test passes fitnesses `[1.0, 5.0, 5.0, 9.0]` with points `[[8.0], [4.0], [0.0], [2.0]]`. The two tied entries (fitness 5.0) are at positions 1 and 3 in the input. With μ=2, only the single best (fitness 1.0 → point `[8.0]`) enters the mean—wait, μ=2 so ranks 0 and 1 enter: the best is fitness 1.0 (`[8.0]`), then one of the tied entries at rank 1. The test expects result `[7.0]`, which is `0.75×8 + 0.25×4 = 6+1 = 7`. So position 1 (point `[4.0]`) enters as rank 1, not position 3 (point `[2.0]`). The module's stable sort puts position 1 first among ties, which is correct. In the second sub-test, points are `[[8.0], [0.0], [4.0], [2.0]]` with same fitnesses; now the tie at positions 1 and 2 means point `[0.0]` enters (position 1), giving `0.75×8 + 0.25×0 = 6`. The test expects `[6.0]`, which matches. No contradiction—the module's stable sort handles this correctly—but the bundle never explicitly states that Python's stable sort is the mechanism; it only states the invariant.

16. **Bundle section: Architecture – "convention: one module per unit; the package `__init__` re-exports the public names"**

    The module does not contain any `__all__` declaration. It is silent on whether `ranked` and `new_mean` are explicitly exported or implicitly available. This matters for `from cmaregen.recombination import *`. The bundle says "keep every public name" but does not say to define `__all__`.

17. **Bundle section: Public contract – return type of `ranked`**

    The signature says `-> list[Sequence[float]]`, and the module returns a `list` whose elements are whatever was in `solutions` (i.e., potentially lists, tuples, or other sequences). The type annotation constrains to `Sequence[float]`, but the test uses string-valued solutions (`["a"]`, etc.) which violate this. This is not a runtime error in Python (type annotations are not enforced), but it shows that the annotation is aspirational rather than checked. The bundle does not address whether runtime type checking of elements should occur.

18. **Bundle section: REC-4 – validation order**

    The module validates in this order: (a) `len(solutions) != len(fitnesses)`, (b) `len(solutions) != parameters.popsize`, (c) each solution's length vs `parameters.dimension`. If both (a) and (b) fail simultaneously, only the first error is raised. The bundle does not prescribe which check fires first when multiple are violated, but the order chosen here is logical (check consistency between paired inputs before checking against parameters).

19. **Bundle section: Architecture – "convention: the state and the parameters are frozen dataclasses"**

    This convention applies to `StrategyParameters` in the dependency module. The recombination module does not define any dataclass; it only reads from `parameters`. No ambiguity here for this module specifically.

20. **Bundle section: Public contract – docstring of `new_mean` says "the other solutions do not count"**

    This is a semantic statement about behaviour, not an API guarantee. The module implements exactly this by iterating `for k in range(mu)`. However, if `mu > len(weights)` or `mu > popsize`, the code would raise an `IndexError` when accessing `weights[k]` or `ordered[k]`. The bundle does not say whether `new_mean` should validate that `mu <= len(parameters.weights)` or `mu <= parameters.popsize`. It assumes these invariants hold by construction of `StrategyParameters`, but a hand-constructed instance (as the tests do via `made()`) could violate them.

21. **Bundle section: Durable evaluations – `test_the_mean_uses_the_weights_of_the_default_parameters`**

    The test constructs points with `float(k*k - 3*i)` and fitnesses `float((5*k) % 7)`, then computes the expected result by sorting indices with `(values[k], k)` as key. This assumes a stable sort that breaks ties by index order—which is exactly what Python's `sorted` does. The module relies on this same property. No contradiction, but it highlights that the test and implementation are coupled to CPython's sort stability guarantee (which is part of the language spec since Python 3.x, so not truly ambiguous).

22. **Bundle section: Architecture – "convention: Google-style docstring with a live `{python}` Examples block"**

    The module includes example blocks in both function docstrings that match the public contract verbatim. No deviation. However, the examples are not tested here; they rely on `cmaregen.parameters.strategy_parameters` existing and working correctly (a dependency assumption).

23. **Bundle section: REC-1 – "No argument is changed"**

    The module does not mutate either `solutions` or `fitnesses`. It creates a new list via list comprehension over the sorted zip. This satisfies the invariant. However, as noted in item 13, sub-objects (the individual solution sequences) are shared references, not copies.

24. **Bundle section: Architecture – "convention: Python >= 3.13"**

    The module uses `list[float]` type annotation syntax (lowercase generic), which requires Python ≥ 3.9. It does not use any 3.13-specific features. This is fine—the convention says ≥ 3.13, meaning "at least," so older syntax is acceptable. No contradiction.

25. **Bundle section: Public contract – the module-level docstring**

    The bundle shows `"""Selection and recombination: the best points of a step form the new mean."""` as the module docstring. The module reproduces this exactly. No ambiguity.

---

**Summary of most significant findings:**

| # | Severity | Issue |
|---|----------|-------|
| 11 | Medium | `assert isinstance(…)` raises `AssertionError`, not `ValueError`; contradicts the error-handling convention and is absent from the bundle |
| 8/15 | Low | Stable sort relied upon implicitly; the invariant is stated but the mechanism (Timsort stability) is an implementation detail |
| 6 | Low | Import of `StrategyParameters` not shown in the contract code block, only in docstring examples |
| 7 | Low | `collections.abc.Sequence` import may violate a strict reading of "import nothing outside depends_on" |
| 12/20 | Low | No validation that weights are positive or that μ is consistent with popsize; the module trusts its inputs |
| 13 | Low | Sub-objects in `ranked`'s output are shared references, not copies |
