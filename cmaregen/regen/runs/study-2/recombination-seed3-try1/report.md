# Ambiguities, silences and contradictions in the bundle

---

1. **Bundle: Public contract — import of `StrategyParameters`; Architecture — "import nothing outside `depends_on`"**

   The public-contract signature for `new_mean` references `StrategyParameters`, which must be imported from `cmaregen.parameters`. Yet the architecture section says to import nothing outside `depends_on`, and `depends_on` lists only `cmaregen.parameters` (the module). The bundle never explicitly mentions importing a *name* (`StrategyParameters`) from that module.

   **Module's choice:** Imports both the module-level name and the class: `from cmaregen.parameters import StrategyParameters`. This is the only way to satisfy the signature; the prohibition on imports outside `depends_on` is read as prohibiting imports of modules not listed there, not names from listed modules.

2. **Bundle: Public contract — import of `Sequence`; Architecture conventions**

   Both function signatures use `Sequence[Sequence[float]]`, which requires importing `Sequence`. The bundle never lists `collections.abc.Sequence` in any import declaration or convention section. It is standard library, so it does not violate "import nothing outside `depends_on`" under a reading that treats the restriction as applying only to project-internal modules, but the bundle is silent on where standard-library imports belong.

   **Module's choice:** Imports `from collections.abc import Sequence`, consistent with Python ≥ 3.13 convention (where `Sequence` was removed from `typing`).

3. **Bundle: Convention — "a function returns new lists or tuples and changes no argument"**

   The convention says functions return "new lists *or* tuples." Both public functions happen to return lists, but the bundle does not state this as a requirement for these particular functions; it leaves open whether they could return tuples. The `ranked` docstring's Returns section in the contract says just `list`, while `new_mean`'s says `list[float]`.

   **Module's choice:** Both functions return lists, following the more specific type annotation in each signature (`-> list[Sequence[float]]` and `-> list[float]`).

4. **Bundle: Convention — "numbers are Python floats"; REC-5; test `test_the_mean_of_integer_points_holds_floats`**

   The convention says numbers are Python floats, yet the bundle acknowledges (in REC-5) that callers may pass integer-valued solutions and fitnesses. The mechanism for converting to float is left unspecified: should the function convert inputs at the boundary, or rely on arithmetic to produce floats? The module must decide where the conversion happens.

   **Module's choice:** Converts inside `new_mean`'s accumulation loop with `float(solution[i])` and `float(weights[k])`, so that even all-integer inputs yield a float result. In `ranked`, no conversion is needed because it only sorts and reorders, never performs arithmetic on the fitness values beyond comparison.

5. **Bundle: Convention — "the state and the parameters are frozen dataclasses; a function that advances them returns a new object"**

   This convention implies functions may receive or return `StrategyParameters`, but neither `ranked` nor `new_mean` modifies or returns one. The convention is irrelevant to this module's behaviour, yet it appears in the bundle without qualification. A reader might wonder whether `new_mean` should validate that its `parameters` argument is a frozen dataclass instance of the right type, or whether it can accept any object with the expected attributes (duck typing).

   **Module's choice:** Accepts whatever the caller provides; accesses only `.popsize`, `.dimension`, `.mu` and `.weights` by attribute name. No type-checking on `parameters`.

6. **Bundle: Convention — "an evaluation states the tolerance of every comparison that is not exact"**

   This convention applies to tests, but it creates a question for the module author: does `new_mean` need to guarantee any particular order of summation so that results are bit-exact? The provenance entry *floats-with-tolerance* says "a regenerated module may add the same numbers in another order," implying no such guarantee is expected. But the convention could be read as requiring the module itself to fix an order.

   **Module's choice:** Sums coordinates left-to-right over ranks 0…μ−1, accumulating into a list initialised at `0.0`. No special summation order or Kahan compensation; relies on the evaluation tolerance (rel_tol=1e-12) for non-exact cases.

7. **Bundle: REC-4 — "Solutions and fitness values of different number raise ValueError in both functions"**

   The word "number" is ambiguous: it could mean the *count* of solutions/fitnesses differs, or that individual solution vectors have inconsistent lengths relative to `dimension`. The evaluation test clarifies (it tests both cases for `new_mean`), but REC-4's phrasing conflates them. The module must decide which checks belong in `ranked` vs. `new_mean`.

   **Module's choice:** In `ranked`, only the length-mismatch between `solutions` and `fitnesses` is checked (matching the contract docstring). In `new_mean`, three additional checks are performed: `len(solutions) != popsize`, and per-solution `len(solution) != dimension`.

8. **Bundle: REC-2 — "With the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`"**

   This example uses only two of four solutions (μ = 2), but does not state which are selected when there are ties among the remaining solutions at the μ boundary. The bundle is silent on whether `new_mean` should raise if `len(weights) != mu`, or if `mu > len(solutions)`.

   **Module's choice:** Assumes `parameters.mu ≤ len(ordered)` (which equals `popsize`) and that `weights` has at least `mu` entries. No additional validation beyond what REC-4 specifies; trusts the caller to provide consistent parameters.

9. **Bundle: Convention — "the objective is minimised"**

   The bundle states this convention globally but never addresses what happens when fitness values are NaN or infinite. Comparison with `<` (as stated in `ranked`'s docstring) would behave unpredictably with NaN (all comparisons return False), potentially leaving the sort order arbitrary. The bundle does not specify whether NaN should raise, be treated as worst, or simply pass through.

   **Module's choice:** No special handling of NaN or infinity; relies on Python's default comparison semantics and stable sort. NaN values would compare as "not less than" anything, so their position in the sorted order depends on their original index (stable sort preserves insertion order for equal keys, but `<` with NaN returns False, making them appear "equal" to everything).

10. **Bundle: Public contract — `ranked` docstring says "The fitness values are compared with ``<`` and nothing else"**

    This states the comparison operator explicitly, but Python's `list.sort()` uses `__lt__` under the hood via a stable merge sort (Timsort). The bundle does not specify whether the function should use `sorted()`, `list.sort()`, or an explicit loop with `<`. A custom implementation using only `<` could produce different tie-breaking behaviour than Timsort's stability guarantee in edge cases involving non-float types.

    **Module's choice:** Uses Python's built-in stable sort (`indexed.sort(key=lambda pair: pair[0])`), relying on Timsort's stability for equal keys. The "compared with `<`" statement is satisfied because `sort` uses `<` internally.

11. **Bundle: Convention — "every public function has type hints"**

    Both functions have full type hints in the contract, but the convention does not say whether private helpers (if any) need them too. The module introduces no private helpers, so this is moot, but a future implementation might add one.

    **Module's choice:** No private helpers are introduced; all logic lives inside the two public functions.

12. **Bundle: Architecture — "open choice: loops, comprehensions or helper functions for the sums over coordinates"**

    The bundle explicitly leaves this open, but the choice affects readability and performance characteristics. The module must pick one style for the weighted-sum accumulation in `new_mean`.

    **Module's choice:** Uses an explicit nested loop (outer over ranks 0…μ−1, inner over dimensions 0…dimension−1) accumulating into a pre-allocated list of floats. No comprehension is used for the sum because it would require either `sum()` with a generator or manual reduction, both of which are less clear for a coordinate-wise accumulation across multiple vectors.

13. **Bundle: Architecture — "open choice: private helpers and their names"**

    The bundle leaves this open. The module could factor out validation logic shared between `ranked` and `new_mean` into a private helper, or duplicate it.

    **Module's choice:** Duplicates the length-mismatch check rather than introducing a private helper, keeping each function self-contained.

14. **Bundle: Convention — "the package __init__ re-exports the public names"**

    This tells us what `__init__.py` should do, but not whether this module needs an `__all__` to control what is exported when someone does `from cmaregen.recombination import *`. The bundle is silent on `__all__`.

    **Module's choice:** No `__all__` is defined; the two public functions are importable by name, and `__init__.py` re-exports them.

15. **Bundle: REC-3 — "The mean of equal points is that point"**

    This invariant states a property that should hold when all solutions are identical. It relies on the weights summing to 1 (which `strategy_parameters` guarantees). But the module does not verify this precondition; if a caller passes parameters whose weights do not sum to 1, the invariant would be violated. The bundle never says whether `new_mean` should check weight normalisation.

    **Module's choice:** Does not check that weights sum to 1; trusts the caller (or `strategy_parameters`) to provide correct weights.

16. **Bundle: Public contract — `ranked` return type is `list[Sequence[float]]`; test uses non-float solutions**

    The signature declares `Sequence[float]`, but the evaluation test `test_solutions_of_equal_fitness_keep_their_order` passes string elements (`["a"], ["b"]`). The function works correctly because it never inspects element types, but the type hint is misleading. The bundle does not address whether the type hint should be loosened to `Sequence[Any]` or whether tests are allowed to violate declared types.

    **Module's choice:** Keeps the declared type hint as given in the contract (`Sequence[Sequence[float]]`) and does not enforce it at runtime, allowing the test to pass with string elements.
