# Ambiguities, silences and contradictions in the bundle

1. **Bundle: Architecture conventions — "numbers are Python floats" vs. tests using non-float types.**  
   The convention says numbers are Python floats, yet `test_solutions_of_equal_fitness_keep_their_order` passes string lists (`["a"]`, …) as solutions and `test_ranked_returns_a_new_list_and_changes_no_argument` passes tuples. The bundle never states whether `ranked` must enforce the float convention or accept any comparable/sequence type transparently.  
   **Module's choice:** accepts whatever the caller supplies; no runtime type check on solution elements beyond what Python's `<` and `len` allow.

2. **Bundle: REC-1 — "compared with ``<`` and nothing else" vs. implementation using `list.sort`.**  
   The docstring in the public contract says fitness values are compared with `<` only (i.e., a stable sort keyed on that relation). Python's built-in `sort` uses `<` internally for its Timsort, but the bundle never spells out that relying on CPython's sort stability is the intended mechanism versus writing an explicit stable merge-sort.  
   **Module's choice:** relies on Python's built-in stable sort (`list.sort`) with a key function; does not implement a custom stable sort.

3. **Bundle: REC-4 / argument-errors — which checks happen in `ranked` vs. only in `new_mean`.**  
   The bundle says "solutions and fitness values of different number raise ValueError in both functions" but is silent on whether `ranked` should also check that each solution has the right dimension or that the count matches `popsize`. The tests only exercise the length-mismatch case for `ranked`, never a dimension check.  
   **Module's choice:** `ranked` checks only the length mismatch between `solutions` and `fitnesses`; it does not inspect individual solution dimensions or popsize.

4. **Bundle: REC-4 / argument-errors — order of error checking in `new_mean`.**  
   The bundle lists three possible errors (length mismatch, wrong popsize, wrong dimension) but never states which is checked first when more than one applies. If both the lengths differ *and* a solution has the wrong length, should the caller see which message? The tests trigger them independently, so no test pins the order.  
   **Module's choice:** checks `len(solutions) != len(fitnesses)` first, then popsize, then per-solution dimension.

5. **Bundle: REC-4 / argument-errors — dimension check on *all* solutions vs. only the best μ.**  
   The inline comment in the module (`# BUNDLE-CONFLICT`) explicitly notes that a previous version checked only ranks below μ and that this let a short solution beyond rank μ escape detection. The bundle's test `test_numbers_that_do_not_fit_raise_value_error` includes cases where the *last* solution (worst fitness) has the wrong length, but does not state whether checking all solutions or only the first μ is required by any intent item.  
   **Module's choice:** checks every solution in ranked order (all of them), not just the first μ.

6. **Bundle: Public contract — import of `Sequence` from `collections.abc`.**  
   The bundle says "import nothing outside `depends_on`" and lists only `cmaregen.parameters`. Yet both public functions use `Sequence` in their type hints, which must come from somewhere (`collections.abc` or `typing`). The bundle never names the import source for `Sequence`; it is not part of `depends_on`.  
   **Module's choice:** imports `Sequence` from `collections.abc` (standard library), treating it as covered by the "Python >= 3.13, standard library only" convention rather than as a dependency violation.

7. **Bundle: Public contract — import of `StrategyParameters`.**  
   The type hint for `new_mean`'s third parameter uses `StrategyParameters`, which lives in `cmaregen.parameters`. This is listed under `depends_on`, so it is allowed, but the bundle never states whether the name should be imported at module level or only referenced via a string annotation.  
   **Module's choice:** imports `StrategyParameters` directly from `cmaregen.parameters` at the top of the file.

8. **Bundle: REC-2 / REC-5 — "the result is a list of floats" vs. integer inputs.**  
   The bundle says coordinates are Python floats and that even with integer solutions the result must hold floats (REC-5). But it never specifies *how* to ensure this: should each coordinate be cast to `float` before multiplication, or is relying on `weights[k]` already being a float sufficient? If weights were integers (the bundle says they are floats but does not enforce it at runtime), the product of an int weight and int coordinates would yield an int.  
   **Module's choice:** explicitly casts both the weight (`float(weights[k])`) and each solution coordinate (`float(solution[i])`) to float before arithmetic, guaranteeing a float result regardless of input types.

9. **Bundle: Public contract — return type annotation `list[Sequence[float]]` vs. actual runtime content.**  
   The signature says `ranked` returns `list[Sequence[float]]`, but the tests pass solutions that are lists of strings or tuples, and the function must return them unchanged (same object references). The bundle never states whether a copy of each solution sequence is made or whether identity is preserved.  
   **Module's choice:** preserves object identity — the returned list contains the *same* sub-objects as were passed in, not copies.

10. **Bundle: REC-3 — "the mean lies between the best solutions" (strict inequality).**  
    The test `test_the_mean_lies_between_the_best_solutions` asserts `min(column) < result[i] < max(column)` with strict inequalities. This is only guaranteed when there are at least two distinct values among the μ best and the weights are strictly positive. The bundle never states what happens if all μ best have the same coordinate value (the mean equals that value, so min == max == result). The test uses `strategy_parameters(2, 6)` with points whose coordinates vary, so it passes, but the invariant as stated is false in general.  
    **Module's choice:** implements no guard against this; relies on callers providing varied data if they expect strict betweenness.

11. **Bundle: Architecture — "the state and the parameters are frozen dataclasses" vs. `StrategyParameters` used only as a reader.**  
    The convention says functions that advance state return a new object, but `new_mean` reads from `parameters` without modifying it. The bundle never explicitly states that `new_mean` must not mutate `parameters`; it relies on the frozen-dataclass guarantee from `cmaregen.parameters`. If someone passed a non-frozen stand-in (as the test helper `made()` does — which *is* frozen), no runtime check would catch mutation.  
    **Module's choice:** treats `parameters` as read-only; performs no defensive copy or type-check on it.

12. **Bundle: Architecture — "a function returns new lists or tuples and changes no argument" vs. `ranked` returning references to the same sub-lists.**  
    The convention says a function returns *new* lists, but does not clarify whether that means every returned container is freshly allocated (including nested sequences) or only the outer list. `ranked` allocates a new outer list but reuses the inner sequence objects by reference.  
    **Module's choice:** only the outer list is new; inner solution objects are shared references, consistent with "changes no argument" (the arguments themselves are not mutated).

13. **Bundle: Public contract docstring — "The fitness values are compared with ``<`` and nothing else."**  
    This sentence appears in the docstring but the bundle never explains its normative force. Does it mean that a caller must be able to rely on *only* `<` being defined (no `__eq__`, no `__gt__`)? Or is it merely describing what the implementation does? If taken normatively, it would forbid implementations using `sorted(..., reverse=True)` or any comparison other than ascending `<`.  
    **Module's choice:** uses Python's default ascending sort (which relies on `<`), satisfying both a descriptive and a normative reading.

14. **Bundle: REC-2 — worked example "weights 0.75 and 0.25 … give [0.5, 6.5]" vs. test that also uses `[0.5, 0.25, 0.25]`.**  
    The intent item gives one concrete example with two weights; the tests exercise three-weight cases too. The bundle never states whether `weights` must have exactly `mu` entries or whether the module should validate `len(weights) == mu`. A caller could pass a `StrategyParameters` where `len(weights) != mu`.  
    **Module's choice:** trusts that `parameters.weights` has at least `mu` elements; does not check `len(weights) == parameters.mu` at runtime.

15. **Bundle: Architecture — "convention: one module per unit" vs. the module-level docstring.**  
    The bundle specifies a module docstring ("Selection and recombination: …") but never states whether it is required verbatim or merely illustrative.  
    **Module's choice:** reproduces the exact docstring from the public contract section.

16. **Bundle: Durable evaluations — `test_the_mean_uses_the_weights_of_the_default_parameters` builds expected values using `sorted(range(len(values)), key=lambda k: (values[k], k))`.**  
    This test assumes a stable sort with ties broken by original index. The bundle never states that the tie-breaking rule for equal fitness must be "original position in the argument" — it only says "solutions of equal fitness keep their order." If two solutions have equal fitness *and* are at positions where Python's sort could differ from the test's expectation (e.g., if the sort were unstable), the test would fail.  
    **Module's choice:** relies on Python's stable sort to preserve original order among ties, matching what the test expects.

17. **Bundle: Public contract — `new_mean` return type is `list[float]`, but no mention of rounding or precision guarantees.**  
    The bundle says floats-with-tolerance for comparisons but never states whether `new_mean` must produce a result that is bit-exact with any particular summation order, or merely within tolerance. Different summation orders in floating point can give different last bits.  
    **Module's choice:** accumulates coordinates by iterating over ranks 0..μ-1 in order; no attempt at Kahan summation or any other precision enhancement.

18. **Bundle: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates."**  
    The bundle explicitly marks this as an open choice but never constrains it (e.g., performance requirements). The module uses a nested loop (`for k … for i …`).  
    **Module's choice:** explicit nested `for` loops; no comprehension or vectorised approach.

19. **Bundle: REC-4 / argument-errors — "a function that combines sequences raises ValueError when their lengths do not fit."**  
    The provenance section says this is the rule, but it does not specify whether `ranked` should also check individual solution dimensions against any expected value (it has no access to `parameters`). The bundle is silent on whether `ranked` can validate solution lengths at all.  
    **Module's choice:** `ranked` performs no dimension validation; only the length-mismatch between the two argument sequences is checked.

20. **Bundle: Public contract — `new_mean` docstring says "if a solution does not have ``parameters.dimension`` coordinates" but does not specify *which* solutions (all or only the μ best).**  
    The error message in the module refers to "solution at index k", implying all are checked, but the bundle's intent text never makes this explicit. A caller might assume only the relevant (best μ) solutions need correct dimensions.  
    **Module's choice:** checks all solutions for dimension correctness (as noted in item 5 above).
