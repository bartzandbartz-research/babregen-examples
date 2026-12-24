# Ambiguities, silences and contradictions in the regeneration bundle for `recombination.py`

---

1. **Bundle section: Public contract — type annotations vs. actual test data**
   The public-contract signature declares `solutions: Sequence[Sequence[float]]`, but several durable evaluations pass non-float elements (e.g., `[["a"], ["b"], ...]` in `test_solutions_of_equal_fitness_keep_their_order`) and plain ints (`[[4, 0], ...]` in `test_the_mean_of_integer_points_holds_floats`). The module adopts the contract's annotation verbatim, trusting it as a documentation-level hint rather than an enforced constraint.

2. **Bundle section: Public contract — import of `Sequence`**
   The public-contract code block uses `Sequence[Sequence[float]]` in the signature but contains no corresponding import statement. The module must infer that `from collections.abc import Sequence` is needed. It imports it from there (the standard-library location for Python ≥ 3.9).

3. **Bundle section: Architecture — "import nothing outside `depends_on`" vs. the actual import**
   The architecture states the only allowed external dependency is `cmaregen.parameters`, yet the module must also import `collections.abc.Sequence` from the standard library. The bundle's convention says "standard library only," which presumably covers this, but the "import nothing outside `depends_on`" rule reads as if *every* import must be listed there. The module imports both and treats the standard library as implicitly allowed by the language convention line.

4. **Bundle section: REC-2 — worked example omits the third point**
   The invariant says "with the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`," listing only two points even though `mu = popsize // 2` for any valid popsize ≥ 2 yields mu ≥ 1 (and usually mu ≥ 2). The example appears to assume a scenario with exactly two points and mu = 2, but the bundle never states how many of the four test points enter the mean. The module follows the formula literally: it takes the `mu` best after ranking, whatever mu happens to be.

5. **Bundle section: Architecture — "numbers are Python floats" vs. tests with ints and strings**
   The convention says numbers are Python floats, but the durable evaluations pass integer-valued solutions (`[[4, 0], ...]`) and even string-valued ones (in `ranked`). The module does not coerce inputs to float; it relies on Python's arithmetic to handle mixed types. Only in `new_mean` does it explicitly call `float(solution[i])`, which satisfies REC-5 for numeric inputs but would fail for strings — a case the tests exercise only through `ranked`, never through `new_mean`.

6. **Bundle section: Architecture — "a function returns new lists or tuples" vs. element sharing**
   The convention says functions return "new lists or tuples and change no argument." Both `ranked` and `new_mean` return a new top-level list, but the inner elements (the individual solution sequences) are shared references from the input. If a caller mutates an inner sequence of the returned list, it also mutates the original. The module treats "no argument is changed" as applying to the top-level container only, which is what every test checks.

7. **Bundle section: REC-4 — `ranked` length-check scope**
   REC-4 says "`new_mean` *also* raises it when the number of solutions is not `popsize` or a solution does not have `dimension` coordinates," implying `ranked` should only check that the two argument lengths match. The module checks exactly this: `ranked` validates `len(solutions) == len(fitnesses)` and nothing else; `new_mean` additionally checks popsize and per-solution dimension.

8. **Bundle section: Architecture — "the state and the parameters are frozen dataclasses"**
   This convention implies every data type in the package is a frozen dataclass, but both public functions take plain sequences (lists of lists) as input. The module accepts any `Sequence` without enforcing immutability or converting to a specific container type.

9. **Bundle section: Public contract — `ranked` example block**
   The contract's docstring for `ranked` shows an example that calls the function but does not show its output (the code block ends after the call). The module's docstring adds the expected output as a comment (`# [[1, 1], [2, 2], [0, 0]]`). This is arguably an improvement over the contract, but it means the module deviates from the verbatim public-contract text.

10. **Bundle section: Public contract — `new_mean` example block**
    Similarly, the `new_mean` example in the contract shows the call but no expected output. The module's docstring likewise omits the printed result (matching the contract exactly here). Whether this is a documentation deficiency or intentional silence on the exact weights for `strategy_parameters(2)` is unclear; the module does not fill it in.

11. **Bundle section: REC-5 — "weights such as 1"**
    The reason says "a mean that is built with integer arithmetic for integer points would return ints for weights such as 1." This implies a weight of exactly `1` (and thus mu = 1) is possible, but the bundle never states when or why mu could be 1. With `mu = popsize // 2` and `popsize ≥ 2`, mu = 1 only when `popsize ∈ {2, 3}`. The test `test_the_mean_of_integer_points_holds_floats` uses weights `[0.75, 0.25]` (not 1), so the REC-5 rationale example is not exercised by any durable evaluation. The module's use of `[0.0] * dimension` initialization and `float()` coercion handles all cases uniformly.

12. **Bundle section: Architecture — "loops, comprehensions or helper functions for the sums over coordinates"**
    This open choice leaves the implementation strategy for the weighted sum in `new_mean` entirely to the generator. The module uses a triple-nested loop (over rank k, coordinate i, with accumulation). An alternative would be a list comprehension or `sum()` with zip. The choice has no observable effect but illustrates that the bundle provides no guidance on code style beyond what is explicitly stated.

13. **Bundle section: Architecture — "the names of local variables"**
    Declared as an open choice. The module chooses descriptive names (`paired`, `ordered`, `result`, `w`) without any constraint from the bundle. Different generators would produce different names; this has no functional consequence but is noted for completeness.

14. **Bundle section: Architecture — "the wording of error messages"**
    Declared as an open choice. The module writes its own `ValueError` messages (e.g., `"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"`). Tests only check the exception type, not the message text, so any wording passes.

15. **Bundle section: Architecture — "private helpers and their names"**
    Declared as an open choice. The module defines no private helpers; it inlines all logic. A different implementation might extract a helper for the weighted sum or for validation.

16. **Bundle section: Provenance `argument-errors` — "(4) The numbers inside a vector are not checked"**
    This says values within a solution vector are never validated (e.g., no check that they are numeric). Yet REC-5 requires float outputs, and the module calls `float(solution[i])`, which will raise `TypeError` or `ValueError` for non-numeric elements. The provenance decision says such failures should "fail in the arithmetic" — but calling `float()` is not arithmetic; it is an explicit conversion. If a solution contained `"abc"`, the module would raise during the `float()` call, not during `+` or `*`. The bundle does not clarify whether this early failure is acceptable or whether the module should defer to the arithmetic stage.

17. **Bundle section: REC-2 — "the weights belong to the ranks and not to the positions in the argument"**
    This emphasizes that weights must be applied after sorting, but it says nothing about what happens when `mu < len(solutions)` and ties exist at the mu-th position. The test `test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions` exercises this: two solutions tie for the last slot in the top-mu. Python's stable sort preserves input order, so the first tied solution in the argument wins. The module relies on this stability; the bundle states it as an invariant (REC-1 "solutions of equal fitness keep their order") but never explicitly connects it to the edge-of-selection problem.

18. **Bundle section: Public contract — `new_mean` signature**
    The contract shows `parameters: StrategyParameters`, which requires importing `StrategyParameters`. The module imports it from `cmaregen.parameters`. The bundle's architecture says this is allowed (`depends_on: cmaregen.parameters`), so there is no contradiction, but the import of a *type* (used only in the annotation) vs. a *function* (`strategy_parameters`, used only in examples) raises the question of whether both are needed at runtime. The module imports `StrategyParameters` because it appears in the function signature; Python evaluates annotations at definition time by default, so the import is required.

19. **Bundle section: Architecture — "the package `__init__` re-exports the public names"**
    This convention implies both `ranked` and `new_mean` must be re-exported from `cmaregen/__init__.py`. The module under review does not control this; it is a separate file. If `__init__.py` imports them, they must be importable from `cmaregen.recombination`. No issue arises here, but the bundle's silence on whether `ranked` itself is re-exported (vs. only `new_mean`) means both are assumed public.

20. **Bundle section: Architecture — "Python >= 3.13"**
    The convention states Python ≥ 3.13, which supports all syntax used in the module (type hints with `Sequence`, f-strings, list comprehensions). However, no feature specific to 3.13 is used. If the bundle intended to leverage any 3.13-only capability (e.g., new stdlib features), it does not say so. The module targets broad compatibility within the stated floor.

21. **Bundle section: Durable evaluations — `test_the_mean_uses_the_weights_of_the_default_parameters`**
    This test computes expected values using a manual sort with `(values[k], k)` as the key, which mirrors Python's stable-sort behavior. The module uses `list.sort(key=lambda pair: pair[1])`, which is also stable. If Python's sort were not stable (it always is), this would break. The bundle relies on an implementation detail of CPython's Timsort without stating it as a requirement.

22. **Bundle section: REC-3 — "the mean lies between the best solutions"**
    This invariant holds only when weights are positive and sum to 1 (which `strategy_parameters` guarantees). The module does not verify this precondition; if someone constructed `StrategyParameters` with negative or non-normalized weights, the invariant would fail. The bundle assumes the parameters object is correctly formed but never states that `new_mean` should validate its inputs beyond lengths.

23. **Bundle section: Architecture — "a vector is a sequence of numbers and a matrix a sequence of rows"**
    This convention defines terminology but does not constrain how solutions are represented. The module treats each solution as whatever the caller provides (any `Sequence`). The tests pass lists, tuples, and even mixed-type sequences; the module imposes no additional structure.

24. **Bundle section: Public contract — return type of `ranked`**
    The signature says `-> list[Sequence[float]]`, meaning a new list whose elements are sequences (the same objects from the input). The module returns `[solution for solution, _ in paired]`, which produces a new list with references to the original solution objects. This satisfies "returns a new list" at the top level but shares inner objects — consistent with item 6 above.

25. **Bundle section: REC-1 reason — "A generator that knows evolutionary algorithms from texts on fitness sorts the largest value first"**
    This is a warning about a common misconception, not an ambiguity per se, but it reveals that the bundle's authors anticipated confusion about minimization vs. maximization. The module sorts ascending (smallest first), matching the stated convention "the objective is minimised." No contradiction; this item documents that the bundle was aware of the risk and addressed it explicitly.
