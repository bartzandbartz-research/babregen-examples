# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Architecture conventions — "returns new lists or tuples"**  
   The convention says a function returns "new lists or tuples." Both public functions could return either type. The module chooses `list` for both return values (`ranked` → `list[Sequence[float]]`, `new_mean` → `list[float]`).

2. **Architecture conventions — open choice: loops vs comprehensions**  
   The bundle marks the method of summing over coordinates as an open choice. The module uses a triple-nested loop (over ranks, dimensions) for `new_mean`'s weighted sum and a list comprehension in `ranked`. No helper functions are introduced.

3. **Architecture conventions — open choice: private helpers**  
   The bundle allows private helpers but does not require any. The module defines none; all logic lives inside the two public functions.

4. **REC-1 / REC-2 tie-breaking interaction (silent)**  
   REC-1 says equal-fitness solutions keep their input order, and REC-3 says "a tie at the edge is decided by the order of the solutions." The bundle never explicitly states that `ranked`'s stable sort is what makes the tie-at-the-edge test pass for `new_mean`. The module relies on Python's guaranteed-stable `sorted()` inside `ranked`, and calls `ranked` from `new_mean`, so ties are broken by input position. This works but is never stated as a cross-function contract in the bundle; it is an emergent property of two separate intent items.

5. **REC-4 — "Counts are checked where they enter, lengths where they are combined" vs double-checking**  
   The provenance decision says "a check in every function would triple the code." Yet `new_mean` re-validates that `len(solutions) == len(fitnesses)` before also checking `popsize`. This is a redundant check (the same condition REC-4 requires for both functions), but it costs nothing and satisfies the literal wording of REC-4 ("Solutions and fitness values of different number raise ValueError in **both** functions"). The module keeps both checks.

6. **Public contract — type annotations on `ranked`'s return vs tests with non-float data**  
   The signature says `Sequence[Sequence[float]]` for solutions, yet the durable evaluation `test_solutions_of_equal_fitness_keep_their_order` passes `[["a"], ["b"], …]` (strings) to `ranked`. The module does not enforce element types at runtime; it relies on Python's duck-typing. This is consistent with the provenance decision "the numbers inside a vector are not checked," but the bundle never says non-float sequences must be accepted.

7. **Public contract — type annotation on `new_mean`'s `parameters`**  
   The signature in the public contract uses bare `StrategyParameters`, while the module imports it from `cmaregen.parameters`. The import is allowed by `depends_on`, but the bundle does not say whether the class or only a protocol/duck-type is expected. The module imports the concrete class, which couples it to the exact type.

8. **`new_mean` — no check that `len(solutions) >= mu`**  
   REC-4 requires ValueError when "the number of solutions is not popsize." Since `popsize ≥ 2` and `mu = popsize // 2`, this implicitly guarantees enough solutions for the top-mu selection. But if a caller constructs `StrategyParameters` by hand with an inconsistent `mu > popsize`, `new_mean` will raise an unguarded `IndexError` when indexing `ordered[k]`. The bundle never addresses this defensive check; the module does not add one.

9. **`new_mean` — no check that `len(weights) >= mu`**  
   The function reads `parameters.weights[k]` for `k in range(mu)` but never verifies that the weights tuple is long enough. If a hand-built `StrategyParameters` has fewer weights than `mu`, an `IndexError` escapes. The bundle's contract says only that `weights` is "a tuple of mu floats," treating this as a precondition guaranteed by `strategy_parameters`.

10. **`new_mean` — order of validation checks**  
    When both the length mismatch and the popsize mismatch are true (e.g., 3 solutions, 4 fitness values, popsize=4), the module raises on the first check it encounters: length mismatch before popsize mismatch. The bundle does not prescribe which error fires first when multiple conditions hold simultaneously.

11. **Architecture conventions — "numbers are Python floats"**  
    The convention says numbers are floats, but `new_mean` accumulates into `[0.0] * dimension`, forcing float arithmetic even if the input solutions contain integers (as in the docstring example: `[[4, 0], [0, 0], …]`). The module does not convert inputs to float; it relies on Python's numeric tower and the initialisation of the accumulator as floats. The bundle is silent on whether integer-valued sequences are valid inputs at runtime.

12. **Architecture conventions — "a function that advances them returns a new object" (frozen dataclasses)**  
    This convention is stated for state and parameters, but `new_mean` does not advance anything; it reads from `StrategyParameters`. The bundle never explicitly says `new_mean` must not mutate `parameters`, though the test `test_new_mean_changes_no_argument` only checks that the solutions and fitness lists are unchanged. Since `StrategyParameters` is frozen, mutation would fail at runtime anyway, but no test covers this for parameters specifically.

13. **REC-2 example — "weights 0.75 and 0.25 give [0.5, 6.5]"**  
    The intent item gives a concrete numerical example that assumes the best two points are `[0, 8]` (fitness 1) and `[2, 2]` (fitness 2). This is correct for the test data but is stated as an invariant without specifying which solutions are "best." A reader could misread it as saying those particular vectors are always the input. The module simply implements the general formula; this is not a code-level ambiguity but a documentation-level one in the bundle.

14. **`ranked` — empty inputs**  
    The evaluation `test_the_smallest_fitness_comes_first` tests `ranked([], [])`, expecting `[]`. The bundle's intent items (REC-1) and error conditions (REC-4) never explicitly discuss empty sequences. The module handles this correctly because `len([]) == len([])` passes the check and `sorted(zip(…))` returns an empty list, but the bundle is silent on whether empty input is valid or should raise.

15. **Architecture conventions — "the package __init__ re-exports the public names"**  
    The module file itself does not define `__all__`. The convention says the `__init__.py` handles re-exporting, but the bundle never specifies which names are "public" in a machine-readable way (no `__all__`). The module relies entirely on the absence of leading underscores as the public/private signal.

16. **Public contract — `ranked` returns `list[Sequence[float]]`, not copies**  
    The convention says functions return "new lists or tuples," but for `ranked` this means a new list whose elements are the *same* sequence objects from the input, not copies of them. The test `test_ranked_returns_a_new_list_and_changes_no_argument` checks that the outer list is new and the arguments are unchanged, which passes. But if a caller mutated an inner solution after calling `ranked`, it would see the change in the returned list too. The bundle never clarifies whether "new" means shallow or deep copy of the solutions themselves.

17. **`new_mean` — accumulation order and floating-point determinism**  
    The module accumulates coordinate-wise as `result[i] += w * sol[i]`, iterating over ranks in the outer loop and coordinates in the inner loop. The evaluation `test_the_mean_uses_the_weights_of_the_default_parameters` computes the expected value with a generator expression that iterates differently (coordinates outer, ranks inner). For most inputs these produce identical results due to commutativity of float addition for the same set of terms, but for edge cases with many terms the order could matter. The bundle's `floats-with-tolerance` provenance acknowledges this risk and uses tolerances; no ambiguity in practice, but the accumulation order is an implementation choice not prescribed by the bundle.

18. **Architecture conventions — "the objective is minimised"**  
    This convention is stated once globally. Both functions respect it: `ranked` sorts ascending (smallest first), and `new_mean` takes the best (lowest-fitness) solutions. The bundle never states what happens if someone wants maximisation; this would require a different module or parameter. Not an ambiguity in the code, but a scope limitation that is only implicit.

19. **Public contract — docstring says "list" for `ranked` return type**  
    The public contract's docstring for `ranked` says `Returns: list:` without specifying element types beyond what the signature provides. The module reproduces this verbatim. This is not an ambiguity but a documentation gap inherited from the bundle.

20. **Architecture conventions — "open choice: the names of local variables"**  
    Multiple open choices about naming are listed. The module chooses `paired`, `ordered`, `idx`, `sol`, `w`, `k`, `i` as local variable names. None of these conflict with anything in the bundle, but the bundle provides no guidance on preferred conventions (e.g., Hungarian notation vs descriptive), leaving this entirely to the generator's discretion.
