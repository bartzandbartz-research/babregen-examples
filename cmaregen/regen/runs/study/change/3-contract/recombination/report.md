## Ambiguity, silence, and contradiction log for `recombination.py`

1. **Bundle: Architecture conventions / REC-5 — numeric type of solutions**
   The convention says "numbers are Python floats" but REC-5 explicitly requires the mean to return floats even when every solution holds ints. The module resolves this by initialising the result as `[0.0] * dimension` and casting each operand with `float(w) * float(sol[i])`, so integer inputs produce float outputs without requiring the caller to pre-cast.

2. **Bundle: Architecture conventions — "a function returns new lists or tuples"**
   The convention says functions return "new lists or tuples" but never states which. Both public functions in the module return `list`. The bundle's type annotations in the Public contract also say `list`, so this is consistent, but the convention itself leaves the choice open and the module silently commits to list.

3. **Bundle: REC-4 / argument-errors — order of validation checks**
   The bundle lists three error conditions for `new_mean` (length mismatch between solutions and fitnesses; wrong popsize; wrong dimension per solution) but never specifies which is checked first when more than one applies. The module checks length mismatch, then popsize, then per-solution dimension — a top-down order from the most general to the most specific.

4. **Bundle: Architecture conventions — "the state and the parameters are frozen dataclasses"**
   The convention says the parameters are frozen dataclasses, but `StrategyParameters` is defined in `cmaregen.parameters`, not here. The module trusts that `parameters.mu`, `parameters.weights`, etc., exist and have the right types without any defensive check. If a caller hand-builds a `StrategyParameters` with `mu > len(weights)` or `weights` of the wrong length, the module will raise an `IndexError` rather than a `ValueError`. The bundle is silent on whether `new_mean` should validate its parameters object.

5. **Bundle: REC-2 — weight ordering assumption**
   REC-2 says "the weights belong to the ranks and not to the positions in the argument." The bundle assumes `weights[0]` corresponds to rank 0 (the best solution). It never states explicitly that `weights` must be sorted largest-first, though the Parameters contract does say "the largest first." The module simply indexes `weights[k]` for rank `k`, trusting the caller. If weights were given smallest-first, the result would silently be wrong.

6. **Bundle: REC-1 — tie-breaking mechanism**
   REC-1 says "solutions of equal fitness keep their order" (stable sort). The module implements this by sorting on `(fitness, original_index)` rather than relying on Python's `list.sort` stability guarantee. This is correct but the bundle never specifies *how* stability should be achieved — it could have been left to Python's Timsort. The choice of an explicit index key is a design decision the module makes without being told to.

7. **Bundle: Public contract docstring for `ranked` — "compared with `<` and nothing else"**
   The docstring says fitness values are compared with `<` only. This implies no use of `==`, `<=`, or any other comparison. The module's sort key uses a tuple `(fitness, index)`, which relies on Python's tuple comparison that internally uses `==` to decide whether the first elements are equal before falling through to the second element. The bundle is silent on whether this constitutes a violation of "compared with `<` and nothing else."

8. **Bundle: Architecture conventions — open choice for loops vs comprehensions**
   The bundle marks the summation strategy as an open choice. The module uses explicit nested `for` loops in `new_mean` to accumulate coordinate sums, rather than a comprehension or `sum()` call. This is a valid choice but one the bundle explicitly leaves open and the module silently commits to.

9. **Bundle: Architecture conventions — "private helpers and their names" (open choice)**
   The bundle says private helper names are an open choice. The module defines no private helpers; both public functions are self-contained. This is a valid choice but one made without acknowledgement.

10. **Bundle: REC-4 / argument-errors provenance — "the numbers inside a vector are not checked"**
    The provenance decision explicitly says "an int is as good as a float, and a value that is not a number fails in the arithmetic." This means `new_mean` should *not* validate individual coordinate values. The module honours this by performing no per-value type check; it only checks lengths. However, if a caller passes non-numeric values (e.g., strings), the error will be a `TypeError` from the arithmetic, not a `ValueError`. The bundle is silent on whether this is acceptable or whether a friendlier error should be raised.

11. **Bundle: REC-2 example — "with the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`"**
    This is stated as an invariant but it is really just one evaluation case. The module does not special-case these weights; it implements the general formula. No contradiction here, but a reader might wonder if there should be a fast path for two-element weight vectors. There isn't, and shouldn't be.

12. **Bundle: Architecture conventions — "one module per unit; the package `__init__` re-exports the public names"**
    The convention says the package `__init__` re-exports the public names, but this is about `__init__.py`, not about this module. The module itself does not import from or re-export through `__init__`. This is correct behaviour for a leaf module; no action needed here, just noting it as something the bundle assumes about another file.

13. **Bundle: Public contract — import of `StrategyParameters`**
    The Public contract shows `from cmaregen.parameters import StrategyParameters` in the type annotation of `new_mean`. The module imports only `StrategyParameters`, not `strategy_parameters` (the factory function). This is correct for the module's own use, but the docstring example calls `strategy_parameters(2, popsize=4)`, which requires that name to be importable from `cmaregen.parameters`. The module does not import it — the example in the docstring would fail if run as-is within this module. The bundle is silent on whether docstring examples must actually execute or are illustrative only.

14. **Bundle: REC-3 — "the mean lies between the best solutions"**
    This invariant says the result should lie between (presumably min and max of) the `mu` best solutions per coordinate. The module does not enforce this; it relies on the weights summing to 1 and being non-negative, which is guaranteed by `strategy_parameters`. If a caller hand-builds parameters with negative or unnormalised weights, the invariant can be violated. The bundle is silent on whether `new_mean` should validate its weights.

15. **Bundle: Architecture conventions — "the objective is minimised"**
    This convention determines that smaller fitness is better. Both functions honour it: `ranked` sorts ascending, and `new_mean` takes the first `mu` entries (the best). No contradiction, but the bundle never states what should happen if someone wants maximisation — there is no parameter for direction.

16. **Bundle: Architecture conventions — open choice on "loops, comprehensions or helper functions"**
    The module uses a list comprehension in `ranked` to extract solutions from the sorted tuples (`[solution for _, solution, _ in paired]`). In `new_mean`, it uses explicit loops. The bundle marks this as an open choice; the module makes a mixed choice without flagging it.

17. **Bundle: REC-4 — error message wording (open choice)**
    The bundle explicitly says error message wording is an open choice. The module provides f-string messages with counts and indices but no custom exception class or structured error info. This is consistent with the "argument-errors" provenance decision that `ValueError` is the right type, but the specific format of each message is entirely at the module's discretion.

18. **Bundle: Architecture conventions — import of `Sequence` from `collections.abc`**
    The module imports `from collections.abc import Sequence`. This is not listed in `depends_on` (which only lists `cmaregen.parameters`). However, the convention says "standard library only" and `collections.abc` is standard library, so this is fine. The bundle's `allowed` / `depends_on` sections list only inter-package dependencies; the module correctly uses a stdlib import without needing explicit permission.

19. **Bundle: Public contract — docstring example for `ranked` prints the result**
    The example calls `print(ranked([[0, 0], [1, 1], [2, 2]], [5.0, 0.5, 3.0]))`. This would print `[[1, 1], [2, 2], [0, 0]]` (the solutions reordered by ascending fitness). The module's implementation produces this correctly. No issue, but the bundle does not specify whether examples must be runnable or merely illustrative — and example #13 above shows one that would fail if run in isolation.

20. **Bundle: Architecture conventions — "a vector is a sequence of numbers"**
    The type annotation uses `Sequence[Sequence[float]]`, implying float coordinates. But the tests pass lists of ints (`[[4, 0], [0, 8], ...]`). Python's structural typing allows this at runtime, but strictly speaking the annotation says `float` and the data contains `int`. The module accepts both without complaint (no runtime type checking), which is correct for Python but creates a tension between the static annotation and the actual usage the tests exercise.
