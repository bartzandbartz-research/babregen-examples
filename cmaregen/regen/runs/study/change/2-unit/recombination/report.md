## Ambiguity, silence and contradiction register for `recombination.py`

1. **Convention "state and parameters are frozen dataclasses; a function that advances them returns a new object" vs. REC-4 / argument-errors (2)**
   *Bundle section:* Architecture conventions vs. Provenance "argument-errors".
   *Problem:* The convention says functions on state/parameters return a new object, implying the function validates its inputs and raises. Yet REC-4 explicitly places `ValueError` raising inside `ranked` and `new_mean`, not in `strategy_parameters`. The two readings of where validation lives are in tension: one could argue that `new_mean` should trust `parameters` (already validated by `strategy_parameters`) and only check sequence lengths, or conversely that the convention's "advances them returns a new object" language implies no raising at all.
   *Module choice:* The module raises `ValueError` for every mismatched length inside both public functions, following REC-4 literally and ignoring the convention's implication that parameters are pre-validated.

2. **Convention "a vector is a sequence of numbers … a function returns new lists or tuples" vs. type annotations using only `list`**
   *Bundle section:* Architecture conventions vs. Public contract signatures.
   *Problem:* The convention says functions return "new lists or tuples", leaving open whether the return could be a tuple. Both public signatures annotate `-> list[...]`, but a reader could wonder whether the inner sequences of `ranked`'s result are copies (new lists) or references to the original inner sequences.
   *Module choice:* The module returns a new outer `list`; the inner solution objects are the same objects from the argument (not copied). This is consistent with "changes no argument" at the top level but means mutating an inner list after calling `ranked` would be visible in both the original and returned data.

3. **Convention "numbers are Python floats" vs. REC-5 / tests accepting integers**
   *Bundle section:* Architecture conventions vs. REC-5, `test_the_mean_of_integer_points_holds_floats`.
   *Problem:* The convention says numbers are floats, but the test feeds integer points and expects float output. This creates ambiguity about whether the function should coerce inputs to float before arithmetic or rely on Python's automatic promotion during weighted summation. If weights happen to be integers (e.g., `[1]`), `float(w * int_coord)` vs. `w * int_coord` could yield different types in edge cases.
   *Module choice:* The module initialises the accumulator as `[0.0] * dim` and casts each weight with `float()` and each coordinate with `float()`, guaranteeing float output regardless of input type. This satisfies REC-5 but adds explicit coercion not mentioned in any convention beyond "numbers are Python floats."

4. **Open choice: "loops, comprehensions or helper functions for the sums over coordinates"**
   *Bundle section:* Architecture open choices.
   *Problem:* The bundle explicitly leaves this open, so no single correct form exists. However, the nested-loop structure in `new_mean` (outer loop over ranks `k`, inner loop over dimensions `i`) is a performance-relevant choice: swapping to a comprehension like `[sum(w*sol[i] for w,sol in …) for i in range(dim)]` changes iteration order and could affect floating-point rounding.
   *Module choice:* The module uses explicit nested `for` loops, iterating rank-major (outer over `k`, inner over `i`). This matches the formula's summation order as written in REC-2 ("sum over k from 0 to mu−1") but means the accumulation for each coordinate is done sequentially rather than in a single comprehension pass.

5. **Open choice: "private helpers and their names"**
   *Bundle section:* Architecture open choices.
   *Problem:* The bundle permits private helpers but does not require any. `new_mean` could delegate its ranking to `ranked`, or it could sort inline. There is no guidance on whether extracting a helper would be preferred for testability or readability.
   *Module choice:* No private helpers are defined. `new_mean` calls the public `ranked` function directly, coupling the two public names but avoiding any additional indirection.

6. **Open choice: "the wording of error messages"**
   *Bundle section:* Architecture open choices.
   *Problem:* The tests use `pytest.raises(ValueError)` without matching message content, so any wording passes. But the bundle gives no canonical phrasing, and downstream consumers (e.g., `update.py`) might want to inspect messages programmatically.
   *Module choice:* The module uses f-string messages that state both actual and expected values (e.g., `"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"`). This is informative but not mandated by any evaluation or convention.

7. **`ranked` return type for inner sequences**
   *Bundle section:* Public contract signature (`-> list[Sequence[float]]`) vs. test `test_ranked_returns_a_new_list_and_changes_no_argument`.
   *Problem:* The signature says the result is a `list[Sequence[float]]`, but the test checks `type(result) is list` (outer only) and then verifies the original `points` is unchanged. It does not check whether inner sequences are new objects or references. If a caller mutates an inner sequence of the returned list, would the mutation be visible in the argument? The bundle is silent on this.
   *Module choice:* Inner sequences are the same objects from the input (no copying). This is the simplest implementation and passes all tests, but means `ranked` provides no deep-copy guarantee.

8. **Stability of sort for equal fitness values**
   *Bundle section:* REC-1 ("Solutions with equal fitness keep the order that they have in solutions"), test `test_solutions_of_equal_fitness_keep_their_order`.
   *Problem:* The bundle requires stable sorting but does not say which sorting mechanism to use. Python's `sorted` is guaranteed stable, but a reader might implement an unstable sort or use `heapq`, breaking the tie-breaking contract. The module must choose a stable approach without being told explicitly that stability is a hard requirement of the algorithm (not just of the tests).
   *Module choice:* The module uses Python's built-in `sorted`, which is guaranteed stable. Ties preserve input order as required by REC-1 and the test.

9. **Sort key: fitness value only vs. `(fitness, index)` tuple**
   *Bundle section:* REC-1, `ranked` implementation in the module.
   *Problem:* The module sorts with `key=lambda pair: pair[0]` (fitness only), relying on Python's stable sort to break ties by insertion order. An alternative would be `key=lambda pair: (pair[0], original_index)`, which is explicitly stable but adds overhead. The bundle does not specify which approach is intended; both satisfy the tests.
   *Module choice:* Fitness-only key, relying on Python's stability guarantee. This is simpler and correct for CPython ≥ 3.13 but would break if a future Python changed `sorted`'s stability (extremely unlikely).

10. **Validation order in `new_mean`: which check fires first?**
    *Bundle section:* REC-4, test `test_numbers_that_do_not_fit_raise_value_error`.
    *Problem:* The bundle lists three validation conditions for `new_mean` (length mismatch between solutions/fitnesses, wrong popsize, wrong dimension per solution) but does not specify the order in which they should be checked. If both the length mismatch and the popsize mismatch are true simultaneously, only one `ValueError` is raised. The tests do not distinguish this because each test triggers exactly one condition at a time.
    *Module choice:* The module checks solutions-vs-fitnesses length first, then popsize, then per-solution dimension. This order follows the listing in REC-4 and ensures the most fundamental error (two sequences of different length) is reported before derived errors (wrong popsize).

11. **`new_mean` calls `ranked`, which re-validates lengths**
    *Bundle section:* Architecture ("one module per unit"), Provenance "argument-errors" decision (2).
    *Problem:* The argument-errors provenance says "A check in every function would triple the code." Yet the module validates lengths in both `ranked` and `new_mean`, and `new_mean` then calls `ranked` which checks again. This is redundant: the length-equality check runs twice for every call to `new_mean`. The bundle's provenance warns against this pattern but does not forbid it, and the tests require both functions to raise independently (so `ranked` must be callable on its own with bad inputs).
    *Module choice:* Both functions validate independently. `new_mean` performs its three checks, then calls `ranked`, which performs its one check again. The redundancy is accepted as the cost of making each public function self-validating.

12. **Convention "the objective is minimised" vs. sort direction**
    *Bundle section:* Architecture conventions, REC-1 reason.
    *Problem:* The convention states minimisation, and REC-1 warns that a generator might sort largest-first by habit. This is not an ambiguity in the bundle (it clearly says smallest first) but rather a trap the bundle explicitly calls out. The module must nonetheless confirm it sorts ascending.
    *Module choice:* The module sorts with `key=lambda pair: pair[0]` and no `reverse`, producing ascending order (smallest fitness first). This matches minimisation intent.

13. **`new_mean` example in the docstring uses integer inputs**
    *Bundle section:* Public contract, `new_mean` docstring Examples block.
    *Problem:* The example passes `points = [[4, 0], [0, 0], [9, 9], [2, 2]]` (ints) and prints the result. The bundle does not state what the printed output should be, but a reader might wonder whether the docstring promises float or int output. This interacts with REC-5.
    *Module choice:* The function returns floats as required by REC-5. The docstring example is silent on expected output format; it relies on the body to produce `[0.5, 6.5]` (or similar).

14. **Convention "the state and the parameters are frozen dataclasses" — but `new_mean` takes `StrategyParameters` by value**
    *Bundle section:* Architecture conventions vs. Public contract signature.
    *Problem:* The convention says a function that advances state returns a new object, implying functional immutability. But `new_mean` does not return a new `StrategyParameters`; it reads one and produces a plain list. The convention could be read as saying the module should also produce a new parameters object reflecting the step (e.g., updated weights), but REC-2 through REC-5 make clear that `new_mean` only computes the mean vector.
    *Module choice:* The module treats `StrategyParameters` as a read-only input and returns a plain `list[float]`. No new parameters object is produced. This follows the intent items literally rather than extrapolating from the convention.

15. **Bundle says "import nothing outside depends_on" but does not list `collections.abc.Sequence`**
    *Bundle section:* Architecture ("allowed … may import: parameters", "depends_on … cmaregen.parameters").
    *Problem:* The module imports `from collections.abc import Sequence`, which is standard library, not from `cmaregen.parameters`. The bundle says "standard library only" as a convention and lists `[project].dependencies stays empty`, but the explicit allow-list mentions only `parameters`. It is ambiguous whether standard-library imports are implicitly allowed or forbidden by the narrow reading of "allowed."
    *Module choice:* The module imports `collections.abc.Sequence` for type annotations. This is consistent with the broader convention ("standard library only") and the fact that the public contract's own signature uses `Sequence`, making it an unavoidable import.

16. **Bundle does not specify whether `new_mean` should validate that weights has exactly `mu` elements**
    *Bundle section:* REC-2, REC-4, Contracts of dependencies (`StrategyParameters.weights`).
    *Problem:* The contract for `StrategyParameters` says `weights` is a tuple of `mu` floats. If someone constructs a `StrategyParameters` with `len(weights) != mu`, the module could raise or silently produce wrong results. No intent item requires this check, and REC-4 lists only three conditions for `ValueError`. The tests never exercise this mismatch.
    *Module choice:* The module does not validate that `len(parameters.weights) == parameters.mu`. It trusts the frozen dataclass to be consistent, following the bundle's silence on this point and avoiding a check not required by any intent item or test.

17. **Bundle does not specify whether `new_mean` should handle NaN fitness values**
    *Bundle section:* Provenance "argument-errors" decision (4): "The numbers inside a vector are not checked."
    *Problem:* The provenance explicitly rejects checking individual numbers, saying "a value that is not a number fails in the arithmetic." But NaN comparisons in sorting are undefined: `NaN < anything` is False and `anything < NaN` is False, so Python's sort treats all NaNs as equal to each other and to every value. The bundle acknowledges this implicitly ("fails in the arithmetic") but does not specify whether a failure should occur or whether NaN silently corrupts the ranking.
    *Module choice:* No NaN handling. Sorting with `sorted` on fitness values containing NaN produces an unspecified order (implementation-defined for CPython). This follows the provenance decision to reject per-element checking.

18. **Bundle does not specify the behaviour when `mu > popsize`**
    *Bundle section:* Contracts of dependencies (`strategy_parameters`), REC-2, REC-3.
    *Problem:* The contract says `mu = popsize // 2`, so normally `mu ≤ popsize`. But nothing in `new_mean` validates this relationship. If someone constructs a `StrategyParameters` with `mu > popsize`, the loop `for k in range(parameters.mu)` would index into `order[k]` beyond its length, raising an `IndexError` rather than a `ValueError`.
    *Module choice:* The module does not guard against `mu > popsize`. It trusts that `strategy_parameters` or the test helper `made` produces consistent values. An inconsistency surfaces as an uncaught `IndexError`, which is arguably correct per the argument-errors provenance ("a value that is not a number fails in the arithmetic" — by analogy, an inconsistent parameter set fails naturally).

19. **Convention "one module per unit; the package __init__ re-exports the public names"**
    *Bundle section:* Architecture conventions, Consumers section.
    *Problem:* The bundle says `__init__.py` re-exports both functions but does not specify which names (just `ranked` and `new_mean`, or also `StrategyParameters`). This is outside this module's scope but affects whether the module should define `__all__`.
    *Module choice:* The module defines no `__all__`. Both public functions are importable by name; visibility control is left to `__init__.py` and the package maintainer.

20. **Bundle does not specify whether `ranked` should accept non-numeric fitness values**
    *Bundle section:* Type annotations (`Sequence[float]`), test `test_solutions_of_equal_fitness_keep_their_order`.
    *Problem:* The type annotation says `Sequence[float]`, but the stability test uses string solutions (`["a"], ["b"], …`) with float fitnesses. This is fine because only fitness values are compared, not solutions. However, if someone passed non-numeric fitness values (e.g., strings), Python would sort them lexicographically without error. The bundle does not specify whether this should raise `TypeError`.
    *Module choice:* No type checking on individual fitness values. The function accepts any sequence whose elements are mutually comparable by `<`, consistent with the provenance decision to reject per-element checking and with Python's duck-typing philosophy.
