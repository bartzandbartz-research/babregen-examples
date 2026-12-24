# Ambiguity, silence and contradiction register for `recombination.py`

---

1. **Bundle section: Architecture / open choice — "loops, comprehensions or helper functions for the sums over coordinates"**
   The bundle explicitly leaves this open. The module uses a triple-nested loop (`for k … for i …`) with an accumulator list `[0.0] * dimension` and `+=`. A comprehension-based approach (e.g., building each coordinate in one expression) would be equally valid but produces different intermediate types.
   **Choice:** Nested loops with explicit accumulation.

2. **Bundle section: Architecture / open choice — "private helpers and their names"**
   The bundle allows private helpers; the module introduces none beyond what is publicly required. A helper that validates lengths, or one that converts to float early, would also satisfy every intent item.
   **Choice:** No private helpers at all; validation is inline in `new_mean`.

3. **Bundle section: Architecture / open choice — "the names of local variables"**
   Completely open. The module uses `pairs`, `idx`, `ordered`, `mu`, `weights`, `dimension`, `result`, `k`, `w`, `i`. Different names would satisfy the bundle equally.
   **Choice:** As listed; no further comment needed since this is purely stylistic.

4. **Bundle section: Architecture / open choice — "the wording of error messages"**
   The module writes its own `ValueError` messages (e.g., `"solutions and fitnesses differ in length: 3 vs 2"`). The bundle says the wording is an open choice; any message that raises `ValueError` satisfies REC-4.
   **Choice:** Descriptive f-string messages that name both counts.

5. **Bundle section: Public contract — `ranked` example block**
   The public-contract docstring for `ranked` shows the expected output as a comment (`# [[0, 0], [1, 1], [2, 2]]`). The module reproduces this exactly. However, the bundle's **durable evaluation** `test_solutions_of_equal_fitness_keep_their_order` passes solutions whose elements are *strings* (e.g., `[["a"], ["b"]]`), while the type signature says `Sequence[Sequence[float]]`. The type hint is therefore violated by the tests.
   **Choice:** The module keeps the type hints from the public contract verbatim (`Sequence[Sequence[float]]`) and does not widen them to `Any`, trusting that the annotations are documentation rather than enforced at runtime.

6. **Bundle section: Intent REC-1 — "The fitness values are compared with `<` and nothing else"**
   The module uses Python's built-in `list.sort(key=lambda pair: pair[1])`, which compares with `__lt__`. For floats this is `<`. But the contract says *nothing else*—which could mean that NaN handling, `-0.0 == 0.0`, or exotic comparison protocols must not be relied upon. The module does not add any explicit guard; it trusts that standard float ordering suffices.
   **Choice:** Relies on Python's default `<` for floats via `list.sort`. No special NaN/inf handling is added.

7. **Bundle section: Intent REC-2 — "the weights belong to the ranks and not to the positions in the argument"**
   The bundle stresses this distinction, but it is only observable when the solutions arrive out of order. The module correctly sorts first (via `ranked`) and then applies `weights[k]` to rank `k`. However, the bundle does not specify what happens if `len(weights) < mu`; the module would raise an `IndexError`, which is neither a `ValueError` nor documented.
   **Choice:** No guard on `len(weights)` vs `mu`; trusts that `StrategyParameters` maintains the invariant.

8. **Bundle section: Intent REC-5 — "The coordinates of `new_mean` are floats also when every solution holds ints"**
   The module initialises `result = [0.0] * dimension`, guaranteeing float accumulation even for integer inputs, because `w * float(solution[i])` forces a float multiply and the accumulator starts as a float. However, the bundle does not say whether individual coordinates of the *return value* must be exactly `type(value) is float` or merely that they support float arithmetic. The evaluation checks `type(value) is float`, which is stricter than "supports float operations."
   **Choice:** `[0.0] * dimension` ensures every element starts as a Python `float`; the explicit `float(solution[i])` cast guarantees no integer leaks through even if weights were integers (they are typed `tuple[float, ...]`, but a caller could pass ints via the raw dataclass).

9. **Bundle section: Intent REC-3 — "The mean of equal points is that point"**
   This invariant says that when all `mu` best solutions are identical, the result equals that point. The module achieves this only because `weights` sum to 1 (an invariant maintained by `strategy_parameters`). If a caller constructs `StrategyParameters` directly with weights that do not sum to 1, the mean of equal points would *not* be that point. The bundle does not say whether `new_mean` should verify the weight-sum property.
   **Choice:** No verification; relies on the invariant from `strategy_parameters`.

10. **Bundle section: Intent REC-4 — "Solutions and fitness values of different number raise ValueError in both functions"**
    The module checks this correctly in both `ranked` and `new_mean`. However, the bundle is silent about what should happen when `solutions` or `fitnesses` are empty. `ranked([], [])` returns `[]` (tested). But `new_mean([], [], parameters)` would pass the length check only if `parameters.popsize == 0`, which `strategy_parameters` forbids (`popsize >= 2`). The module does not add a separate guard for this edge case.
    **Choice:** Empty inputs to `ranked` are handled naturally; empty inputs to `new_mean` would raise `ValueError` from the popsize check (assuming valid parameters).

11. **Bundle section: Public contract — `new_mean` signature uses `StrategyParameters`, but Architecture says "import nothing outside depends_on" which lists only `cmaregen.parameters`**
    The module imports `from cmaregen.parameters import StrategyParameters`. This is correct and allowed. However, the bundle's Architecture also says "the state and the parameters are frozen dataclasses; a function that advances them returns a new object." `new_mean` does not advance anything—it reads. The bundle is silent on whether reading from a frozen dataclass has any side effect or constraint beyond what Python enforces.
    **Choice:** Reads four fields (`mu`, `weights`, `popsize`, `dimension`) without mutation; no special treatment needed.

12. **Bundle section: Durable evaluation — `test_the_mean_lies_between_the_best_solutions`**
    The test asserts `min(column) < result[i] < max(column)` (strict inequalities). This is only true when the weights are strictly positive and not all concentrated on one solution. With `strategy_parameters(2, 6)`, `mu = 3`, and there are three distinct points contributing. But if two of the three best had identical fitness, the tie-breaking order determines which enters; the test relies on the first occurrence winning ties (as REC-1 specifies). The bundle does not explicitly state that strict inequality is guaranteed in all cases—it could fail if a weight were 0 or if `mu = popsize` and all points are identical.
    **Choice:** The module's implementation naturally satisfies this for positive weights summing to 1 with at least two distinct values among the best `mu`; no additional guard is added.

13. **Bundle section: Durable evaluation — `test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions`**
    The test passes fitness `[1.0, 5.0, 5.0, 9.0]` with points `[[8], [4], [0], [2]]`. Here the best is rank 0 (fitness 1.0 → point `[8]`), then two tied at 5.0 (points `[4]` and `[0]`). With `mu=2`, the mean should include only the first two ranked solutions: `[8]` and whichever of `[4]` or `[0]` comes first in argument order among the ties. The test expects `[7.0]` = 0.75×8 + 0.25×4, confirming that among tied fitnesses the *earlier* position wins. This is exactly what Python's stable sort does. The bundle states this in REC-1 but does not specify whether `list.sort` (which is stable) or some other mechanism should be used; it could also be achieved with a decorated sort key `(fitness, original_index)`.
    **Choice:** Relies on Python's `list.sort` being stable (guaranteed by the language spec), which preserves argument order among ties.

14. **Bundle section: Architecture — "convention: numbers are Python floats"**
    The type signatures say `Sequence[float]`, but the evaluation `test_the_mean_of_integer_points_holds_floats` passes integers for both points and fitnesses. The module accepts this without coercion of inputs; it only ensures the *output* is float via `[0.0] * dimension`. The bundle does not say whether `new_mean` should reject non-float inputs or silently accept them.
    **Choice:** Accepts any numeric type for inputs (duck-typing); guarantees float output through initialisation and explicit casting.

15. **Bundle section: Public contract — `ranked` returns `list[Sequence[float]]`, but the module's implementation extracts solutions from `(solution, fitness)` tuples via a list comprehension**
    The return type says each element is a `Sequence[float]`. If the input contains lists, the output elements are those same list objects (not copies). REC-1 says "No argument is changed" and "returns a new list." The module returns a *new outer list* whose inner sequences are the *same objects* as the inputs. The evaluation `test_ranked_returns_a_new_list_and_changes_no_argument` checks that the original list object is unchanged but does not check whether the inner lists are copies or references.
    **Choice:** Returns a new outer list containing references to the same inner sequence objects; no deep copy is performed.

16. **Bundle section: Intent REC-2 — "With the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`"**
    This is a concrete example that must match exactly (or within tolerance). The module computes `0.75 * 0 + 0.25 * 2 = 0.5` and `0.75 * 8 + 0.25 * 2 = 6.5`. These are exact in IEEE 754, so no tolerance issue arises here. The bundle does not specify whether the accumulation order matters for this example; with only two terms, addition is commutative in float.
    **Choice:** Straightforward weighted sum; no reordering risk with `mu=2`.

17. **Bundle section: Public contract — docstring says "The fitness values are compared with `<` and nothing else"**
    This phrasing could be read as a constraint on the implementation (use only `<`, not `<=`) or as documentation of semantics. Python's `sort` uses `<` internally, so both readings lead to the same code. However, if someone were to implement ranking via manual pairwise comparison using `<=`, ties would break differently. The module does not enforce this at a language level.
    **Choice:** Uses `list.sort(key=...)` which compares with `<`; stable sort preserves original order for ties.

18. **Bundle section: Durable evaluation — `test_numbers_that_do_not_fit_raise_value_error`**
    The test checks that `new_mean(POINTS + [[1.0, 1.0]], VALUES + [4.0], parameters)` raises `ValueError`. Here both sequences have length 5 but popsize is 4. The module's second check (`len(solutions) != parameters.popsize`) catches this. However, the bundle does not specify whether the length-of-solution-vs-dimension check should fire *before* or *after* the popsize check when multiple errors are present simultaneously.
    **Choice:** Checks in order: (1) solutions vs fitnesses length, (2) solutions count vs popsize, (3) each solution's dimension. First failure raises immediately.

19. **Bundle section: Architecture — "convention: a vector is a sequence of numbers and a matrix a sequence of rows; a function returns new lists or tuples and changes no argument"**
    The convention says functions return "new lists or tuples." `ranked` returns a new list; `new_mean` returns a new list. Both are consistent. However, the bundle does not say whether the inner sequences (the solutions) in `ranked`'s output should be copies or references. The word "changes no argument" is satisfied either way since neither interpretation mutates anything.
    **Choice:** References to original inner sequences; no deep copy.

20. **Bundle section: Durable evaluation — `test_the_mean_uses_the_weights_of_the_default_parameters`**
    This test constructs points via `[float(k * k - 3 * i) for i in range(3)] for k in range(popsize)` and compares with a manually computed expected value using `math.isclose(rel_tol=1e-12, abs_tol=1e-12)`. The module's accumulation order is `for k in range(mu): w = weights[k]; solution = ordered[k]`—i.e., ranks 0 through mu−1 in order. The expected value in the test sums over `r in range(parameters.mu)` in the same rank order. Both accumulate left-to-right by rank, so floating-point rounding is identical.
    **Choice:** Accumulates in rank order (k = 0, 1, …, mu−1), matching the evaluation's expectation for bit-identical or near-identical results.

21. **Bundle section: Public contract — `new_mean` parameter type is `StrategyParameters`, but the module also accesses `.weights[k]` without checking that `k < len(weights)`**
    If `parameters.mu > len(parameters.weights)`, an `IndexError` would propagate uncaught. The bundle does not specify whether this should be caught and re-raised as `ValueError`. Since `strategy_parameters` guarantees `len(weights) == mu`, the invariant holds for correctly constructed parameters, but a hand-built `StrategyParameters` (as in `made()`) could violate it if weights length ≠ mu.
    **Choice:** No guard; trusts that `mu == len(weights)` as maintained by the contract of `strategy_parameters`.

22. **Bundle section: Intent REC-4 — "argument-errors" provenance entry says "A function that combines sequences raises ValueError when their lengths do not fit"**
    This applies to both `ranked` and `new_mean`. The module checks this in both. However, the provenance also says "(4) The numbers inside a vector are not checked." The module honours this—no element-level validation is performed. But it does call `float(solution[i])`, which would raise `TypeError` for non-numeric values. This is an implicit type check that the bundle says should *not* be enforced ("An int is as good as a float, and a value that is not a number fails in the arithmetic").
    **Choice:** The explicit `float()` cast is a belt-and-suspenders measure; it does not change behaviour for valid inputs but would produce a clearer error than raw multiplication for invalid ones. The bundle's provenance says this failure mode is acceptable ("fails in the arithmetic").

23. **Bundle section: Durable evaluation — `test_the_mean_of_integer_points_holds_floats`**
    The test passes integer fitnesses `[3, 1, 9, 2]`. These are used as sort keys by `ranked`, which works correctly with ints (Python can compare ints and floats). The module does not coerce fitnesses to float before sorting. The bundle's convention says "numbers are Python floats" but the evaluation deliberately uses ints to test REC-5.
    **Choice:** No coercion of fitness inputs; sorting works identically for int and float comparisons in Python.

24. **Bundle section: Public contract — `new_mean` docstring example does not show expected output**
    The public-contract docstring for `new_mean` shows the call but no comment with the result (unlike `ranked` which shows `# [[0, 0], [1, 1], [2, 2]]`). The module's version also omits it. This is consistent but leaves the reader to compute: with default parameters for dimension=2 and popsize=4, mu=2, weights are computed by formula; points `[4,0],[0,0],[9,9],[2,2]` with fitnesses `[3,1,9,2]`; best two are `[0,0]`(f=1) and `[2,2]`(f=2); mean = w₀·[0,0] + w₁·[2,2].
    **Choice:** No output comment added; matches the public contract verbatim.

25. **Bundle section: Architecture — "convention: every public function has type hints for its arguments and for its result"**
    Both functions have full type hints matching the public contract exactly. The module imports `Sequence` from `collections.abc`, which is correct for Python ≥ 3.13 (where `collections.abc.Sequence` is the canonical location). No additional return-type narrowing or overloads are provided.
    **Choice:** Type hints copied verbatim from the public contract; no widening, no overloads.

26. **Bundle section: Durable evaluation — `test_only_the_mu_best_solutions_count`**
    The test replaces one of the *worse* solutions with an extreme value and checks the mean is unchanged. This works because the replaced solution's fitness (9.0) is worse than all mu=2 best, so it never enters the weighted sum. The module achieves this correctly by sorting and taking only the first `mu`. However, if the replacement had a *better* fitness, the test would fail—but that scenario is not tested here and is not required by any intent item beyond what REC-3 states.
    **Choice:** No special handling; correct by construction through ranking and slicing to mu.

27. **Bundle section: Architecture — "convention: one module per unit; the package `__init__` re-exports the public names"**

