# Ambiguities, silences and contradictions in the regeneration bundle — choices made by `recombination.py`

1. **Bundle section: Architecture / conventions vs. Durable evaluations (`test_solutions_of_equal_fitness_keep_their_order`).**
   *Problem:* The convention says "numbers are Python floats" and the type signatures say `Sequence[float]`, but the evaluation passes string elements (`["a"], ["b"], …`) to `ranked`. The bundle never states whether `ranked` is polymorphic or float-only.
   *Choice:* No runtime type check is imposed on individual elements; sorting is driven solely by comparing the fitness values, so any orderable type works in practice.

2. **Bundle section: Architecture / open choice — "loops, comprehensions or helper functions for the sums over coordinates".**
   *Problem:* The bundle leaves it to the implementor whether `new_mean` uses a loop, a comprehension or a helper for accumulating coordinate-wise weighted sums.
   *Choice:* An explicit triple-nested loop (`for k … for i …`) with an accumulator list `[0.0] * dimension`.

3. **Bundle section: Architecture / open choice — "private helpers and their names".**
   *Problem:* The bundle allows private helpers but does not prescribe any.
   *Choice:* No private helper is introduced; both public functions are self-contained (the length check is duplicated rather than factored out).

4. **Bundle section: Architecture / open choice — "the wording of error messages".**
   *Problem:* Error message text is left free.
   *Choice:* Descriptive f-strings that name the mismatched counts or indices, e.g. `"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"`.

5. **Bundle section: Architecture / open choice — "the method of the eigendecomposition".**
   *Problem:* The bundle flags this as an open choice but it is irrelevant to `recombination.py` (it belongs to a linalg unit).
   *Choice:* Not applicable; no eigendecomposition code appears here.

6. **Bundle section: Architecture / open choice — "the names of local variables".**
   *Problem:* Variable naming is left free.
   *Choice:* Short, domain-conventional names (`paired`, `ordered`, `best`, `result`, `w`, `sol`, `k`, `i`, `idx`).

7. **Bundle section: Architecture / convention — "standard library only" vs. the module's own import of `cmaregen.parameters`.**
   *Problem:* The convention says "Python >= 3.13, standard library only", yet the module must import from the sibling package `cmaregen.parameters` (per `allowed` and `depends_on`). These two statements are in tension unless one reads the convention as governing third-party dependencies only.
   *Choice:* The intra-package import of `StrategyParameters` is treated as allowed; no external dependency is added.

8. **Bundle section: Architecture / convention — "numbers are Python floats" vs. the docstring examples that pass integers.**
   *Problem:* The contract's example calls (`ranked([[0, 0], …])`, `new_mean(points, [3.0, …], parameters)`) mix `int` and `float`. The convention says floats; the examples are not consistent about coercing.
   *Choice:* No coercion is performed on input; Python's arithmetic handles `int` operands transparently, and the result list is initialised with `0.0` so every element becomes a float after accumulation.

9. **Bundle section: Architecture / convention — "a function returns new lists or tuples".**
   *Problem:* The convention allows returning either a list or a tuple; both public functions return mutable sequences. The choice between the two is not stated.
   *Choice:* Lists are returned (`list[Sequence[float]]` and `list[float]`), matching the type annotations in the contract.

10. **Bundle section: Intent REC-4 / argument-errors provenance — where exactly to check lengths.**
    *Problem:* The bundle says "A function that combines sequences raises ValueError when their lengths do not fit" but does not prescribe whether `new_mean` should re-check the solutions-vs-fitnesses length or delegate entirely to `ranked`. A silent failure mode is: if only `ranked` checks, a caller of `new_mean` with mismatched lengths gets the error from inside `ranked`; if both check, the error message may differ.
    *Choice:* Both functions independently raise `ValueError` for a length mismatch between solutions and fitnesses, so the error originates in whichever function was called first.

11. **Bundle section: Intent REC-2 — "The weights belong to the ranks and not to the positions in the argument."**
    *Problem:* The bundle warns against applying weights before sorting but does not specify what happens if `mu > len(weights)` or if `weights` is shorter than `mu`. It assumes they match, but this invariant is enforced only by `strategy_parameters`, not here.
    *Choice:* No additional check that `len(parameters.weights) == parameters.mu`; the module trusts the frozen dataclass to be internally consistent (it iterates `for k in range(mu)` and indexes `weights[k]`).

12. **Bundle section: Intent REC-3 — "The mean of equal points is that point, and the mean lies between the best solutions."**
    *Problem:* This property holds only if the weights sum to 1. The bundle does not state whether `new_mean` should verify this; a caller could construct a `StrategyParameters` whose weights do not sum to 1 (the class "checks nothing").
    *Choice:* No runtime check that the weights sum to 1; the module assumes correctness of the parameters object.

13. **Bundle section: Intent REC-4 — error for solutions with wrong dimension.**
    *Problem:* The bundle says `new_mean` raises `ValueError` when "a solution does not have `parameters.dimension` coordinates." It is ambiguous whether this check should happen before or after ranking, and whether it should report the index of the offending solution.
    *Choice:* The check runs before ranking (after the popsize check), iterating over all solutions in their original order and reporting the first mismatched index via `enumerate`.

14. **Bundle section: Durable evaluations — `test_the_mean_uses_the_weights_of_the_default_parameters`.**
    *Problem:* The test constructs points deterministically from a formula but uses `strategy_parameters(3)` whose default popsize depends on `log(3)`, giving a non-trivial weight vector. The bundle does not state whether the evaluation is expected to pass with exact equality or with tolerance; it in fact uses `isclose` with `rel_tol=1e-12`.
    *Choice:* The module performs plain float arithmetic without compensation (no Kahan summation), relying on the test's tolerance.

15. **Bundle section: Public contract — docstring for `ranked` says "Returns: list" while `new_mean` says "Returns: list[float]".**
    *Problem:* The return type annotations differ in specificity (`list[Sequence[float]]` vs. `list[float]`). This is consistent but the bundle does not clarify whether the inner sequences of `ranked`'s result are guaranteed to be lists (they are whatever was passed in — possibly tuples).
    *Choice:* `ranked` returns a new list whose elements are the same objects as those in the input `solutions` sequence (no copying of individual solutions occurs); this is consistent with "changes no argument."

16. **Bundle section: Architecture / convention — "the state and the parameters are frozen dataclasses; a function that advances them returns a new object".**
    *Problem:* This convention implies that functions consuming `StrategyParameters` should not mutate it, but does not explicitly say so for `new_mean`. A reader could wonder whether the function might update some field.
    *Choice:* The parameters are treated as read-only; no mutation is attempted (the frozen dataclass would prevent it at runtime anyway).

17. **Bundle section: Intent REC-3 — "a change of a worse one leaves the mean as it is."**
    *Problem:* This invariant relies on the stable-sort property of Python's `sorted` to handle ties deterministically. The bundle does not explicitly state that a stable sort must be used; it only says "solutions of equal fitness keep their order" (REC-1). If an unstable sort were used, a tie at the mu boundary could select a different solution.
    *Choice:* Python's built-in `sorted` is used, which guarantees stability, so ties are broken by original position as required.

18. **Bundle section: Durable evaluations — `test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions`.**
    *Problem:* The test has fitness values `[1.0, 5.0, 5.0, 9.0]` with `mu=2`. Two solutions tie at 5.0; only one enters the mean (the first of the tied pair). The bundle does not state whether this is "first in original order" or "last"; it depends on sort stability.
    *Choice:* Stable sort places the earlier-in-argument solution first among ties, so when slicing `ordered[:mu]` the earlier one enters the mean — matching the test's expectation of `[7.0]` (weight 0.75 × 8 + 0.25 × 4 = 7).

19. **Bundle section: Public contract — `new_mean` signature uses `StrategyParameters` without a conditional import.**
    *Problem:* The module imports `StrategyParameters` at the top level, creating a hard dependency on `cmaregen.parameters`. If that module were missing or broken, importing `recombination.py` would fail even if only `ranked` is needed. The bundle does not discuss lazy imports or circular-dependency risk.
    *Choice:* A straightforward top-level import; no conditional or deferred loading.

20. **Bundle section: Architecture / convention — "one module per unit; the package `__init__` re-exports the public names".**
    *Problem:* The bundle says `__init__.py` re-exports both functions, but does not specify whether this module should also define an `__all__`. Without it, a bare `from cmaregen.recombination import *` would export everything including the imported `StrategyParameters`.
    *Choice:* No `__all__` is defined in this module; the re-export responsibility falls on `__init__.py`, which can be selective.
