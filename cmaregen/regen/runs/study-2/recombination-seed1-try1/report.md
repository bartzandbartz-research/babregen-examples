# Ambiguity, silence and contradiction log for `recombination.py`

---

1. **Bundle section: Public contract — import of `StrategyParameters`; Architecture — "import nothing outside `depends_on`"**

   The bundle says "import nothing outside `depends_on`", and `depends_on` lists only `cmaregen.parameters`. Yet the public contract signature for `new_mean` uses `StrategyParameters` as a type annotation, which requires it to be importable. The module imports it from `cmaregen.parameters`, but strictly speaking `from cmaregen.parameters import StrategyParameters` is an additional imported name beyond what the architecture section explicitly enumerates as allowed ("parameters" as a unit).

   **Module's choice:** Imports both `StrategyParameters` and (implicitly, for no purpose) nothing else from `cmaregen.parameters`. Treats the class as part of the same dependency.

2. **Bundle section: Public contract — unused import**

   The module has `from collections.abc import Sequence`, which is used in the type annotations. This is a standard-library import. The bundle's architecture says "standard library only" and "[project].dependencies stays empty", so this is consistent, but the bundle never explicitly lists `collections.abc` as an allowed import—it falls under the general convention rather than a named dependency.

   **Module's choice:** Imports it because the type hints require it; standard-library imports are implicitly allowed by the conventions section.

3. **Bundle section: Convention — "a function returns new lists or tuples and changes no argument"**

   The convention says functions return "new lists or tuples." Both public functions in the contract return `list`. The convention leaves open whether a tuple would also be acceptable for the return type, but the contract pins it to `list[Sequence[float]]` and `list[float]`. No real ambiguity here; the module follows the contract exactly.

   **Module's choice:** Returns `list` as specified in the contract signatures.

4. **Bundle section: Convention — "numbers are Python floats"**

   The convention says "numbers are Python floats," but REC-5 specifically tests that integer inputs produce float outputs, implying that inputs may be ints. The bundle is silent on whether functions should coerce input numbers to floats or merely ensure the output is float. For `ranked`, no arithmetic is performed—the solutions are returned as-is—so if a solution contains ints, they remain ints in the returned list. Only `new_mean` performs arithmetic and must produce floats.

   **Module's choice:** Does not coerce inputs; relies on arithmetic (`float(solution[i])`) to produce float outputs from `new_mean`. For `ranked`, solutions are passed through without type conversion, so integer solutions remain integers in the output. The bundle does not say whether `ranked` should convert; the module leaves them as-is.

5. **Bundle section: REC-1 — "The fitness values are compared with `<` and nothing else"**

   This statement appears only in the docstring of the public contract, not in the intent items themselves. The intent says "the smallest value is first" and "solutions of equal fitness keep their order." The phrase "compared with `<` and nothing else" raises a question: what about `NaN`? Python's `<` always returns `False` for NaN, so NaN values would not sort to any particular position. The bundle is silent on NaN handling (the argument-errors provenance section says "no rule for NaN and infinity that the algorithm does not have").

   **Module's choice:** Uses a stable sort via `(pair[1], pair[0])` as the key, which relies on Python's `<` for floats. NaN behavior is undefined by the bundle; the module inherits whatever Python does (NaN would compare as equal to everything, and tie-breaking by index would apply).

6. **Bundle section: REC-2 — example "With the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`"**

   This example implies exactly two solutions participate in the mean (mu=2), but it does not specify what happens to the other solutions in the population. The intent is clear that only `mu` best count, so this is consistent. However, the example shows integer inputs `[0, 8]` and `[2, 2]` producing float output `[0.5, 6.5]`, which connects to REC-5 but is not called out as a type test here.

   **Module's choice:** Follows the formula exactly: weighted sum of `mu` best solutions' coordinates. The `float()` cast ensures float output even for integer inputs.

7. **Bundle section: Convention — "the state and the parameters are frozen dataclasses; a function that advances them returns a new object"**

   This convention says functions that advance state return a new object. But neither `ranked` nor `new_mean` advances any state—they are pure selection/aggregation functions. The convention is stated globally but does not apply here. No ambiguity for this module specifically, though the convention's presence in the bundle could mislead someone into thinking these functions modify or advance something.

   **Module's choice:** Treats both functions as pure; no mutation, no state advancement.

8. **Bundle section: Convention — "open choice: loops, comprehensions or helper functions for the sums over coordinates"**

   The bundle explicitly leaves this open. The module uses a nested loop (for k in range(mu), for i in range(dimension)) to accumulate the mean. A comprehension-based approach would also work. No constraint violated.

   **Module's choice:** Uses explicit loops with an accumulator list `mean = [0.0] * dimension`. This is straightforward and avoids any ambiguity about whether a helper function is needed.

9. **Bundle section: Convention — "open choice: private helpers and their names"**

   The bundle says this is open, but the module defines no private helpers. Both functions are self-contained. `new_mean` calls `ranked`, which is public—this creates an implicit dependency between the two public functions that could matter if one were to be overridden or mocked.

   **Module's choice:** No private helpers; `new_mean` delegates sorting entirely to `ranked`. This means any change to `ranked`'s tie-breaking behavior propagates to `new_mean`. The bundle does not say whether this delegation is intended vs. re-implementing the sort inline.

10. **Bundle section: REC-4 — "Solutions and fitness values of different number raise ValueError in both functions"**

    The intent says "different number," which means different lengths of `solutions` and `fitnesses`. The module checks this with `len(solutions) != len(fitnesses)`. However, the bundle does not specify whether a length check should happen before or after other validations. In `new_mean`, three checks are performed in sequence: (1) solutions vs fitnesses length mismatch, (2) popsize mismatch, (3) dimension mismatch per solution. The order of these checks could matter if multiple errors exist simultaneously—the first one to trigger wins.

    **Module's choice:** Checks in the order listed above (lengths match → popsize matches → each solution has correct dimension). This is a natural top-down order but not mandated by the bundle.

11. **Bundle section: Convention — "every public function has type hints for its arguments and for its result"**

    The convention requires type hints, which are present. However, `ranked`'s return type in the contract is `list[Sequence[float]]`, but the tests pass solutions containing strings (`["a"]`, `["b"]`). The type hint says `float` but the function works with any comparable value since it only sorts by fitness and reorders solutions without inspecting their contents. The bundle's convention says "numbers are Python floats" but the test deliberately uses non-float values to verify that no type coercion or validation happens inside `ranked`.

    **Module's choice:** Accepts whatever the caller provides; does not validate element types within solutions. Type hints describe the expected use, not a runtime constraint.

12. **Bundle section: Durable evaluations — `test_solutions_of_equal_fitness_keep_their_order`**

    The test uses string values as "solutions" (`["a"]`, `["b"]`, etc.) to verify that `ranked` does not inspect solution contents—only fitness values matter for ordering. This implicitly tests that the function is type-agnostic with respect to solutions. The bundle's conventions say "numbers are Python floats" but this test contradicts that by using strings.

    **Module's choice:** Does not validate or coerce solution element types; treats solutions as opaque sequences. This matches the test expectations and the contract signature (`Sequence[Sequence[float]]` is a type hint, not enforced at runtime).

13. **Bundle section: Convention — "the objective is minimised: the smallest value is the best"**

    This convention is clear and unambiguous for this module. Both `ranked` (sorts ascending) and `new_mean` (takes the first `mu` after sorting) follow it. The intent REC-1 explicitly warns against a generator that "sorts the largest value first." No ambiguity here—the bundle is emphatic.

    **Module's choice:** Sorts smallest-first via `(pair[1], pair[0])` key where `pair[1]` is the fitness. Python's default sort order is ascending, which matches minimization.

14. **Bundle section: REC-2 — "The weights belong to the ranks and not to the positions in the argument"**

    This is a critical disambiguation: weights are indexed by rank (position after sorting), not by position in the input array. The module correctly implements this by first calling `ranked()` to sort, then indexing into the sorted list with `k` from 0 to `mu-1`. However, the bundle does not specify whether `weights[k]` for k >= mu should ever be accessed or cause an error if weights has fewer than mu elements. The `StrategyParameters` contract says `weights` is a tuple of length `mu`, so this is guaranteed by construction—but the module does not check it.

    **Module's choice:** Trusts that `parameters.weights` has at least `mu` entries (as guaranteed by `strategy_parameters`). Does not validate weight count independently; would raise an `IndexError` if weights were too short, not a `ValueError`. The bundle is silent on whether this should be a checked error.

15. **Bundle section: Convention — "a vector is a sequence of numbers and a matrix a sequence of rows"**

    This convention defines terminology but does not impose runtime checks. Solutions are treated as sequences of numbers (vectors), and the collection of solutions as a matrix. The module uses `len(solution)` to check dimension, which works for any sized sequence but would fail on generators (which have no `len`). The bundle's type hints say `Sequence`, which in Python has `__len__`—so this is safe per the contract.

    **Module's choice:** Uses `len()` on solutions and individual solution vectors, relying on the `Sequence` protocol guaranteeing `__len__`. Does not handle generators or other non-sized iterables despite them technically being valid `Iterable`s.

16. **Bundle section: REC-5 — "The coordinates of `new_mean` are floats also when every solution holds ints"**

    The module initializes `mean = [0.0] * parameters.dimension`, which guarantees float type for the accumulator. It then casts each coordinate with `float(solution[i])`. However, if a weight is an integer (e.g., `weights = (1,)` as in one test case `[1.0]`), the multiplication `w * float(solution[i])` still produces a float because `w` is cast to `float` first (`w = float(parameters.weights[k])`). The bundle's provenance section "floats-with-tolerance" says exact binary arithmetic for small integers and halves/quarters should use `==`, but this module doesn't control how tests compare—only that the output type is float.

    **Module's choice:** Explicitly casts both weights and solution coordinates to `float` before arithmetic, ensuring all outputs are floats regardless of input types.

17. **Bundle section: Convention — "open choice: the wording of error messages"**

    The bundle explicitly leaves error message wording open. The module provides descriptive f-string messages that include the actual values (e.g., lengths, indices). No constraint is violated, but different wording could matter if tests match on message content—the durable evaluations use `pytest.raises(ValueError)` without checking the message string, so this is safe.

    **Module's choice:** Provides detailed error messages with actual values for debugging. This exceeds what is required but does not conflict with anything.

18. **Bundle section: Public contract — docstring says "The arguments are not changed" for `ranked`**

    The module does not mutate its arguments: it creates a new list via the sort-and-index pattern. However, the returned list contains references to the same solution objects from the input (not copies). If a caller mutates a solution in the returned list, it would also affect the original. The bundle says "changes no argument" but does not specify whether deep copying is required.

    **Module's choice:** Returns references, not copies, of the solutions. This matches the test `test_ranked_returns_a_new_list_and_changes_no_argument`, which checks that the input list object is unchanged (identity and content), but does not test deep independence of elements.

19. **Bundle section: Convention — "Python >= 3.13"**

    The bundle specifies Python >= 3.13, which supports modern syntax like `type[X]` in annotations without quoting, pattern matching, etc. The module uses standard typing that works across versions but doesn't leverage any 3.13-specific features. No ambiguity—just a floor constraint that is easily met.

    **Module's choice:** Uses type hints compatible with Python 3.9+ (`from collections.abc import Sequence`), which are forward-compatible with 3.13. Does not use any 3.13-only syntax.

20. **Bundle section: Convention — "one module per unit; the package `__init__` re-exports the public names"**

    This convention describes packaging, not this module's content. The module itself doesn't need to do anything special for this—it just needs to define the public names at module level. Both functions are defined at top level and would be importable from `cmaregen.recombination`. No action needed in this file beyond defining them.

    **Module's choice:** Defines both public functions at module level, making them available for re-export by `__init__.py`.
