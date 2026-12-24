# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Architecture / Convention — "changes no argument" vs. mutable inner objects**

   *Bundle section:* Architecture conventions ("a function returns new lists or tuples and changes no argument").

   *Problem:* The convention says arguments are not changed but does not clarify whether that means a deep copy of the contained solution sequences or only that the top-level container is not mutated in place. `ranked` could return copies of the inner lists; it could also share them.

   *Module's choice:* The module returns the same inner sequence objects (by reference). It creates a new outer list but never copies an individual solution. This satisfies every evaluation, which only checks that the top-level argument containers are unchanged and compares returned solutions with `==`.

2. **Architecture / Convention — "numbers are Python floats" vs. tests passing strings**

   *Bundle section:* Architecture conventions ("numbers are Python floats") and durable evaluations (`test_solutions_of_equal_fitness_keep_their_order` passes `[["a"], ["b"], …]`).

   *Problem:* The convention says numbers are floats, yet the evaluation deliberately uses string "solutions" to test that `ranked` never inspects coordinate values. If a reader took the type annotation literally they might add an isinstance check on every coordinate; if they followed the tests they would know no such check is needed.

   *Module's choice:* No type or value check on coordinates is performed. The annotation `Sequence[float]` is treated as advisory only, consistent with the provenance decision that "the numbers inside a vector are not checked."

3. **Intent REC-4 vs. Provenance — where and how many times length checks appear**

   *Bundle section:* Intent REC-4 ("Solutions and fitness values of different number raise ValueError in both functions") and Provenance argument-errors decision (2) ("A function that combines sequences raises ValueError when their lengths do not fit").

   *Problem:* `new_mean` calls `ranked`, which also checks the length match. The bundle does not say whether this is a redundant check or whether `new_mean` should skip it and let `ranked` raise. It also does not specify the order of validation (length-match before popsize, or after).

   *Module's choice:* Both functions independently check `len(solutions) != len(fitnesses)` at entry. In `new_mean` this check runs first, then the popsize check, then per-solution dimension checks, and only then does it call `ranked` (which repeats the length-match check harmlessly). The order is: length-match → popsize → dimension of each solution.

4. **Public contract — type annotation for `StrategyParameters` in `new_mean`**

   *Bundle section:* Public contract signature (`parameters: StrategyParameters`) and Architecture allowed imports (`allowed, what recombination may import: parameters`).

   *Problem:* The bundle says the module may import from `cmaregen.parameters`, but does not specify whether that means importing only the type for annotation purposes or also calling functions like `strategy_parameters`. If only the type is needed at runtime (for isinstance checks) versus only for annotations, the import style differs.

   *Module's choice:* The module imports `StrategyParameters` from `cmaregen.parameters` and uses it solely as a type annotation. No other name from that module is imported or called.

5. **Public contract — missing example output in docstrings**

   *Bundle section:* Public contract (both function docstrings show `print(…)` calls without showing the expected output).

   *Problem:* The convention says "a live `{python}` Examples block for every public name." A "live" example normally shows both input and expected output so a reader can verify correctness. The bundle's examples print results but never state what is printed, leaving the reader to compute it mentally.

   *Module's choice:* The module adds inline comments showing the expected output (e.g., `# [[1, 1], [2, 2], [0, 0]]`) for the `ranked` example. For `new_mean`, no such comment is added; the docstring ends at the `print()` call exactly as in the contract.

6. **Intent REC-2 — worked example implies integer weights but contract says floats**

   *Bundle section:* Intent REC-2 ("With the weights 0.75 and 0.25 …") and Architecture conventions ("numbers are Python floats").

   *Problem:* The invariant describes a concrete calculation with two weights (0.75, 0.25) but does not say whether these come from `StrategyParameters.weights` or could be arbitrary. It is ambiguous whether the function should validate that weights sum to 1 or have length equal to `mu`.

   *Module's choice:* No validation of weight values is performed; the module trusts that `parameters.weights[k]` exists for every `k < mu` and simply multiplies. The docstring says "weights are read" without asserting any property about them.

7. **Architecture / Convention — "the state and the parameters are frozen dataclasses"**

   *Bundle section:* Architecture conventions ("the state and the parameters are frozen dataclasses; a function that advances them returns a new object").

   *Problem:* The convention speaks of functions that advance state, but neither `ranked` nor `new_mean` advances anything. It is unclear whether this convention imposes any obligation on this module (e.g., should it return a new `StrategyParameters`?) or simply describes the dependency.

   *Module's choice:* No obligation is imposed; both functions are pure and stateless. The frozen-dataclass convention is noted but has no effect here.

8. **Durable evaluations — exact float equality in tests vs. floats-with-tolerance provenance**

   *Bundle section:* Provenance floats-with-tolerance decision (1) ("A value that is exact in binary arithmetic for every order of the operations is compared with ==") and several evaluation assertions using `==` on lists of floats (e.g., `assert new_mean(…) == [0.5, 6.5]`).

   *Problem:* The provenance says small-integer-derived values are exact; it does not enumerate which specific test comparisons qualify as "exact." A module author might wonder whether the implementation is free to accumulate sums in any order or must follow a particular order to guarantee bit-exact results.

   *Module's choice:* The accumulation proceeds coordinate-by-coordinate, adding `w * sol[i]` for k = 0 … mu-1 in rank order. This matches the formula in REC-2 literally and produces exact results for the test values because each partial sum is an exact binary float (multiples of 0.25).

9. **Intent REC-3 — "the mean lies between the best solutions"**

   *Bundle section:* Intent REC-3 ("the mean lies between the best solutions").

   *Problem:* This invariant could be read as a geometric claim about each coordinate independently (min ≤ result[i] ≤ max for i in 0..N-1) or as a statement about vector norms. The evaluation tests it per-coordinate with strict inequalities (`min < result < max`), but the intent does not specify strict vs. non-strict, nor whether "best solutions" means exactly the mu ranked ones or all of them.

   *Module's choice:* The module makes no special provision for this property; it falls out naturally from positive weights that sum to 1 when applied to only the best `mu` points. No code enforces it.

10. **Architecture — "open choice: loops, comprehensions or helper functions"**

    *Bundle section:* Architecture open choices ("loops, comprehensions or helper functions for the sums over coordinates").

    *Problem:* The bundle leaves this open but does not indicate whether any particular style is preferred by downstream consumers or performance benchmarks. A reader might wonder if a helper function should be extracted for testability.

    *Module's choice:* Nested `for` loops are used (no comprehension, no private helper). This keeps the code flat and avoids introducing a name that would need to appear in the public contract.

11. **Architecture — "open choice: private helpers and their names"**

    *Bundle section:* Architecture open choices ("private helpers and their names").

    *Problem:* The bundle permits private helpers but does not say whether they should be underscore-prefixed module-level functions, nested functions, or lambdas. It also does not specify whether such helpers are tested directly.

    *Module's choice:* No private helper is introduced; the two public functions contain all logic inline.

12. **Public contract — `ranked` return type annotation says `list[Sequence[float]]`**

    *Bundle section:* Public contract signature for `ranked`.

    *Problem:* The return type is `list[Sequence[float]]`, but the function merely reorders references to elements of the input `solutions`. If the input contains tuples, the returned list will contain tuples, not lists. The annotation claims float sequences, which is technically correct (a tuple of floats is a sequence), but could mislead someone into expecting freshly constructed lists.

    *Module's choice:* The function returns references to whatever was in `solutions`, without coercion. The type annotation is kept as specified.

13. **Intent REC-4 — "new_mean also raises it when the number of solutions is not popsize"**

    *Bundle section:* Intent REC-4 and Provenance argument-errors decision (2).

    *Problem:* The bundle says `new_mean` should raise ValueError when the number of solutions ≠ popsize, but does not say whether this check should happen before or after the length-match check. If `solutions` has 3 elements, `fitnesses` has 4, and `popsize` is 5, there are three mismatches; only one error can be raised first.

    *Module's choice:* The length-match between solutions and fitnesses is checked first (as REC-4 lists it for both functions), then the popsize check. This means if both conditions fail simultaneously, the length-mismatch message is what surfaces.
