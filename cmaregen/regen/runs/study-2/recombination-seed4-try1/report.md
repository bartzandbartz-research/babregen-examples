# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Stability of `ranked` / Python sort implementation**
   - *Bundle section:* REC-1 ("Solutions of equal fitness keep their order.")
   - *Problem:* The intent requires a stable sort (ties preserve original order), but neither the public contract nor the intent states that the implementation must be explicitly stable or warns about relying on `list.sort`'s stability guarantee. A generator could reasonably use an unstable algorithm and fail `test_solutions_of_equal_fitness_keep_their_order`.
   - *Module's choice:* Uses `list.sort(key=lambda pair: pair[1])`, which is guaranteed stable in Python (Timsort). This satisfies the requirement but relies on a language guarantee that the bundle never makes explicit.

2. **Comparison operator used for sorting**
   - *Bundle section:* Public contract docstring ("The fitness values are compared with `<` and nothing else.") vs. REC-1 reason ("A generator … sorts the largest value first")
   - *Problem:* The docstring specifies `<` as the comparison, but Python's `list.sort` uses `__lt__` internally for ordering; it never actually evaluates a user-supplied comparator with `<`. A generator might implement a manual sort that explicitly calls `a < b`, or use `sorted` with a custom key that inverts the order. The bundle does not clarify whether "compared with `<`" is a semantic constraint (ascending order) or an implementation instruction.
   - *Module's choice:* Sorts ascending by default via `list.sort(key=…)`, which uses `<` internally for comparisons but never exposes the operator to user code.

3. **Type of solutions in tests vs. type hints**
   - *Bundle section:* Convention ("a vector is a sequence of numbers") and public contract (`Sequence[Sequence[float]]`) vs. test `test_solutions_of_equal_fitness_keep_their_order` which passes `[["a"], ["b"], …]`.
   - *Problem:* The type hint says `float`, but the tests pass strings as solution coordinates. This contradicts the convention that "numbers are Python floats" and leaves a generator unsure whether to enforce runtime types or trust the annotation. If a generator added runtime type checking, it would fail on these tests.
   - *Module's choice:* Trusts the type hint at the signature level but does not enforce any runtime type check, allowing strings through silently.

4. **Whether `new_mean` should also validate solution coordinate lengths against each other**
   - *Bundle section:* REC-4 ("a solution does not have `dimension` coordinates") and argument-errors provenance ("A function that combines sequences raises ValueError when their lengths do not fit").
   - *Problem:* The bundle says to raise `ValueError` if a solution has the wrong number of coordinates, but does not say whether solutions should also be checked against each other for mutual consistency (e.g., all having the same length). A generator could check only against `parameters.dimension` or could additionally verify that every solution has the same length as every other.
   - *Module's choice:* Checks each solution independently against `parameters.dimension`; does not cross-check solutions against each other beyond this common reference.

5. **Order of validation checks in `new_mean`**
   - *Bundle section:* REC-4 (lists three error conditions for `new_mean`) and argument-errors provenance ("Counts are checked where they enter, lengths where they are combined").
   - *Problem:* The bundle does not specify the order in which the three `ValueError` conditions should be tested. A caller could pass mismatched lengths *and* wrong popsize; the first error raised is implementation-dependent.
   - *Module's choice:* Checks length mismatch between solutions and fitnesses first, then popsize, then per-solution dimension. This order mirrors the docstring's Raises section ordering but was not mandated.

6. **`ranked` does not validate against `parameters.popsize` or `parameters.dimension`**
   - *Bundle section:* REC-4 (only mentions length mismatch for `ranked`) and public contract (`ranked` raises only on length mismatch).
   - *Problem:* The bundle is silent on whether `ranked` should enforce any structural constraints beyond the length match. It could reasonably validate that all solutions have equal length, or that lengths are positive, but does not.
   - *Module's choice:* Only checks `len(solutions) != len(fitnesses)`; no further validation.

7. **Float conversion of weights**
   - *Bundle section:* REC-5 ("The coordinates of `new_mean` are floats also when every solution holds ints.") and convention ("numbers are Python floats").
   - *Problem:* The bundle mandates that the result is floats, but does not specify whether intermediate arithmetic should be done in float or whether only the final output needs to be float. If weights are already floats (as `tuple[float, ...]` dictates), the multiplication with int coordinates will naturally produce floats; an explicit conversion of weights is redundant but harmless. The bundle also doesn't say whether solution coordinates should be converted before multiplication.
   - *Module's choice:* Explicitly converts each weight with `float(weights[k])` and each coordinate with `float(solution[i])`, ensuring float arithmetic throughout even if inputs are ints.

8. **Whether the result accumulator starts at `[0.0] * dimension` or uses a different initialisation**
   - *Bundle section:* Convention ("a function returns new lists or tuples") and REC-2 (formula for coordinate `i`).
   - *Problem:* The bundle does not specify how to initialise the result vector. A generator might use `[0.0] * dimension`, a list comprehension, `numpy.zeros`, etc. The choice affects whether `-0.0` can appear if all contributions are negative zero.
   - *Module's choice:* Uses `[0.0] * dimension` and accumulates with `+=`.

9. **Whether `ranked` should return the same objects or copies of solutions**
   - *Bundle section:* Convention ("a function returns new lists or tuples and changes no argument") and REC-1 ("returns a new list").
   - *Problem:* "Returns a new list" could mean a new outer list containing references to the original solution objects (shallow), or deep copies. The tests (`test_ranked_returns_a_new_list_and_changes_no_argument`) only check that the input lists are unchanged, not that solutions themselves are copied. A generator might deep-copy each solution; another would share references.
   - *Module's choice:* Returns a new outer list with references to the original solution objects (shallow). No deep copy is made.

10. **Whether `new_mean` should handle the case where `mu > len(ordered)`**
    - *Bundle section:* REC-4 ("the number of solutions is not `popsize`") and convention that `mu = popsize // 2`.
    - *Problem:* The bundle assumes `mu <= popsize`, but does not state what happens if a caller constructs a `StrategyParameters` with `mu > popsize`. The module would get an `IndexError` when accessing `ordered[k]` for `k >= len(ordered)`. No explicit check is mandated.
    - *Module's choice:* Does not guard against `mu > len(solutions)`; relies on the invariant that `mu <= popsize`, which is enforced by `strategy_parameters`.

11. **Whether `new_mean` should validate that weights sum to 1**
    - *Bundle section:* Convention ("weights … are positive and sum to 1") and REC-2 (example with weights 0.75 + 0.25 = 1).
    - *Problem:* The bundle states as a convention that weights sum to 1, but does not say whether `new_mean` should verify this at runtime. A caller could construct a `StrategyParameters` by hand (as the tests do via `made`) with arbitrary weights; the function simply uses whatever is given.
    - *Module's choice:* Does not validate that weights sum to 1 or are positive; trusts the parameters object.

12. **Whether solutions can be tuples instead of lists**
    - *Bundle section:* Convention ("a vector is a sequence of numbers") and test `test_ranked_returns_a_new_list_and_changes_no_argument` which passes tuples via `tuple(map(tuple, points))`.
    - *Problem:* The type hint says `Sequence[Sequence[float]]`, which includes tuples. But the bundle does not clarify whether `new_mean` should accept tuple solutions or only lists. A generator might add a runtime check for list type.
    - *Module's choice:* Accepts any sequence; uses indexing (`solution[i]`) and `len()` which work on both lists and tuples.

13. **Whether the module docstring should be identical to the public contract**
    - *Bundle section:* Public contract (provides a complete module with docstrings).
    - *Problem:* The bundle provides exact docstrings in the "Public contract" section, but also says "Write `src/cmaregen/recombination.py` from scratch." It is ambiguous whether these docstrings must be reproduced verbatim or are merely illustrative.
    - *Module's choice:* Reproduces them verbatim (the module matches the public contract exactly).

14. **Import of `StrategyParameters` in the public contract**
    - *Bundle section:* Public contract signature for `new_mean` uses `StrategyParameters` but the import block at the top of the module only imports from `cmaregen.parameters`.
    - *Problem:* The public contract shows `from cmaregen.parameters import StrategyParameters` is needed, but the bundle's architecture section says "allowed … may import: parameters" without specifying which names. A generator might not know whether to import just the class or also the factory function.
    - *Module's choice:* Imports only `StrategyParameters` (the type used in the signature); does not import `strategy_parameters`.

15. **Whether `ranked` should use `sorted()` or mutate-and-sort a copy**
    - *Bundle section:* Convention ("changes no argument") and REC-1 ("returns a new list").
    - *Problem:* Both approaches satisfy "changes no argument", but they differ in whether the original list object is ever sorted in place. A generator could do `copy = list(solutions); copy.sort(key=…)` (which creates a new list of references) or use `sorted(zip(…))`. The bundle doesn't prescribe either.
    - *Module's choice:* Creates a paired list via `list(zip(solutions, fitnesses))`, sorts it in place with `.sort()`, then extracts solutions. This avoids modifying any input.

16. **Whether the error message format is constrained**
    - *Bundle section:* Architecture ("open choice: the wording of error messages").
    - *Problem:* Explicitly listed as an open choice, so no ambiguity here—this is correctly identified by the bundle itself. However, a generator might worry that evaluations check error message content; they don't (tests only use `pytest.raises(ValueError)` without matching the message).
    - *Module's choice:* Writes descriptive messages with f-strings including relevant counts; not tested for exact wording.

17. **Whether `new_mean` should accept an empty population**
    - *Bundle section:* Convention ("popsize … an int of at least 2") and REC-4 (raises ValueError if number of solutions ≠ popsize).
    - *Problem:* The bundle says `popsize >= 2`, but does not say whether `new_mean` should reject a call where `solutions` is empty even if `parameters.popsize` is also 0 (which shouldn't happen with valid parameters). A generator might add an explicit check for empty input.
    - *Module's choice:* Relies on the popsize check (`len(solutions) != popsize`) to catch degenerate cases; does not add a separate emptiness guard.

18. **Whether `new_mean` should validate that fitness values are numbers**
    - *Bundle section:* Argument-errors provenance ("The numbers inside a vector are not checked. An int is as good as a float, and a value that is not a number fails in the arithmetic.").
    - *Problem:* The provenance explicitly says numbers inside vectors are not checked. However, fitness values are used only for sorting (via `<`), not arithmetic. A non-numeric fitness would fail during comparison with a `TypeError`, not during mean computation. The bundle doesn't clarify whether this distinction matters.
    - *Module's choice:* Does not validate fitness types; relies on Python's comparison protocol to raise naturally if values are incomparable.

19. **Whether the module-level docstring is part of the public contract**
    - *Bundle section:* Public contract (shows `"""Selection and recombination: …"""` as a module docstring).
    - *Problem:* The bundle provides it in the contract but doesn't explicitly state whether it must be preserved. A generator might omit or alter it.
    - *Module's choice:* Reproduces it verbatim from the public contract.

20. **Whether `ranked` should accept an empty list**
    - *Bundle section:* Tests (`test_the_smallest_fitness_comes_first` tests `ranked([], []) == []`).
    - *Problem:* The bundle doesn't explicitly state in the intent or convention that empty inputs are valid for `ranked`. A generator might add a guard rejecting empty input.
    - *Module's choice:* Handles it naturally: `len([]) == len([])` passes, `zip` produces nothing, sort of empty list is empty, result is `[]`.

21. **Convention "the state and the parameters are frozen dataclasses; a function that advances them returns a new object" vs. this module**
    - *Bundle section:* Convention (frozen dataclasses) and Purpose ("The module is two public functions without state.").
    - *Problem:* The convention about returning new objects from functions that advance state doesn't directly apply here since neither function mutates or advances parameters. But it's ambiguous whether `new_mean` should return a "new" frozen object or just a list of floats.
    - *Module's choice:* Returns a plain `list[float]`, not a dataclass. The convention is interpreted as applying only to stateful objects, not to computed values.

22. **Whether `mu` could be zero**
    - *Bundle section:* Convention ("popsize … an int of at least 2") and parameters contract ("mu = popsize // 2").
    - *Problem:* With `popsize >= 2`, `mu >= 1`. But the bundle doesn't state this explicitly for `new_mean`; a generator might wonder if `mu = 0` is possible and whether to handle it (return all zeros).
    - *Module's choice:* Does not guard against `mu = 0`; the loop `for k in range(mu)` simply doesn't execute, returning `[0.0] * dimension`. This would be wrong but unreachable with valid parameters.

23. **Whether solutions passed to `new_mean` need not be in any particular order**
    - *Bundle section:* REC-3 ("The order of the solutions in the argument does not matter, except between solutions of equal fitness.") and test `test_the_order_of_the_solutions_does_not_matter`.
    - *Problem:* The intent says order doesn't matter (except for ties), which is a strong statement. But it's unclear whether this means the function should be robust to any permutation or whether it's merely an observation about correctness. A generator might add sorting of solutions by some canonical form before computing the mean, violating tie-breaking semantics.
    - *Module's choice:* Passes solutions directly to `ranked`, which sorts stably; the result depends on input order only for ties, as required.

24. **Whether `new_mean` should use `math.fsum` or Kahan summation for numerical accuracy**
    - *Bundle section:* Convention ("numbers are Python floats") and floats-with-tolerance provenance (tolerances of 1e-12 for closed formulas).
    - *Problem:* The bundle specifies tolerances but doesn't mandate any particular summation method. For `mu` values that can be large in high dimensions, naive accumulation could lose precision. A generator might use `fsum`, Kahan summation, or simple `+=`.
    - *Module's choice:* Uses simple `+=` accumulation; relies on the small dimensionality assumption ("at most about ten coordinates") from follows-purecma provenance to keep errors negligible.

25. **Whether the function should handle NaN fitness values**
    - *Bundle section:* Convention and argument-errors provenance ("a value that is not a number fails in the arithmetic" — but NaN comparisons with `<` always return False).
    - *Problem:* The provenance says non-numbers fail in arithmetic, but NaN *is* a float. With NaN fitness values, `list.sort` behaviour is undefined (NaN < x is False for all x, so sort order depends on implementation details of Timsort). The bundle doesn't address this.
    - *Module's choice:* Does not handle NaN specially; sorting with NaN present produces an unspecified but deterministic order (Timsort's behaviour).

26. **Whether `new_mean` should return a list or tuple**
    - *Bundle section:* Convention ("a function returns new lists or tuples") and public contract (`-> list[float]`).
    - *Problem:* The convention says "lists or tuples" but the type hint says `list`. A generator might return a tuple for immutability.
    - *Module's choice:* Returns a `list`, matching the type hint exactly.

27. **Whether `ranked` should be used internally by `new_mean` or whether the sorting logic should be inlined**
    - *Bundle section:* Architecture ("one module per unit") and public contract (both functions are public).
    - *Problem:* The bundle doesn't specify whether `new_mean` should call `ranked` or duplicate its logic. Calling `ranked` creates a coupling between the two functions; inlining avoids it but duplicates code.
    - *Module's choice:* Calls `ranked` from `new_mean`, treating it as a reusable helper despite both being public API.

28. **Whether the example in the docstring should produce a specific output**
    - *Bundle section:* Public contract examples (e.g., `print(ranked([[0, 0], [1, 1], [2, 2]], [5.0, 0.5, 3.0]))`).
    - *Problem:* The bundle provides example code blocks but doesn't state what output they should produce. A generator might not verify the examples are correct or might change them.
    - *Module's choice:* Reproduces the examples verbatim without verifying their output; the expected outputs would be `[[1, 1], [0, 0], [2, 2
