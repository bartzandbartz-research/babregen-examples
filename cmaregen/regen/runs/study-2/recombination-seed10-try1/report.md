# Ambiguity, silence, and contradiction audit of `recombination.py`

1. **Bundle: Public contract docstrings vs. REC-4**  
   The public-contract docstring for `ranked` lists only one `ValueError` case (length mismatch between solutions and fitnesses). REC-4 says "Solutions and fitness values of different number raise ValueError in both functions," implying `new_mean` also raises on length mismatch—but the `new_mean` contract docstring already lists that plus two more checks. The module implements all three checks in `new_mean` (length mismatch, popsize wrong, coordinate count wrong), which matches REC-4 and the `new_mean` docstring but goes beyond what a reader of only the `ranked` contract might expect.

2. **Bundle: Convention "numbers are Python floats" vs. solutions containing ints**  
   The convention says numbers are Python floats, yet REC-5 explicitly acknowledges that input solutions may hold ints and that the result must be floats. The type hints say `Sequence[float]`, but the tests pass integer lists (`[[4, 0], …]`). The module resolves this by calling `float(sol[i])` inside the inner loop of `new_mean`, coercing every coordinate to float regardless of input type.

3. **Bundle: Convention "a function returns new lists or tuples and changes no argument"**  
   This is ambiguous about whether "changes no argument" means deep-copy semantics or only that the original sequence objects are not mutated in place. The module interprets it narrowly: `ranked` returns a new list whose elements are the *same* solution objects (not copies), which satisfies all tests because the tests check that the input lists themselves are unchanged, not that the inner sequences are distinct objects.

4. **Bundle: REC-2 example says "weights 0.75 and 0.25" with mu=2**  
   The invariant text gives a concrete worked example (best points `[0,8]` and `[2,2]` give `[0.5,6.5]`) but does not state whether these are the *only* two solutions or part of a larger population. The module treats them as the mu=2 best out of popsize=4; the test `test_the_mean_is_the_weighted_sum_of_the_best_solutions` confirms this interpretation with `made(2, 4, [0.75, 0.25])`.

5. **Bundle: "open choice: loops, comprehensions or helper functions for the sums over coordinates"**  
   The bundle explicitly leaves the implementation style open. The module uses a triple-nested loop (`for k … for i`) in `new_mean` and a single list comprehension with `sorted(…)` in `ranked`. No helper function is introduced despite the option being listed.

6. **Bundle: "open choice: private helpers and their names"**  
   The bundle allows private helpers but does not require any. The module introduces none; all logic lives inside the two public functions.

7. **Bundle: "open choice: the wording of error messages"**  
   Error message strings are left open. The module uses f-strings with specific formats (e.g., `"solutions has {len(solutions)} entries but fitnesses has {len(fitnesses)}"`). These exact strings are not specified by any test—the tests only check that `ValueError` is raised, never its message—so the wording is unconstrained.

8. **Bundle: Convention "the state and the parameters are frozen dataclasses; a function that advances them returns a new object"**  
   This convention talks about functions that *advance* state, but neither public function in this module advances anything (they are pure selections). The convention is silent on whether `new_mean` should return a new `StrategyParameters` or merely read from one. The module simply reads `parameters.mu`, `parameters.weights`, etc., without producing any new object.

9. **Bundle: REC-1 says "The fitness values are compared with `<` and nothing else"**  
   This is stated in the docstring but not as a testable invariant—it appears only in prose. Python's `sorted()` uses `<` under the hood, so the module's implementation via `sorted(…, key=lambda pair: pair[0])` satisfies this. However, if fitness values were `NaN`, `<` returns `False` for all comparisons and the sort order becomes implementation-defined. The bundle is silent on NaN handling (the provenance entry "argument-errors" explicitly rejects checking for it), so no guarantee exists.

10. **Bundle: Convention "every public function has type hints"**  
    The signatures use `Sequence[Sequence[float]]` and `Sequence[float]`, but the tests pass lists of ints. The module's docstring examples also pass ints (`[[4, 0], [0, 0], …]`). This is a contradiction between the stated convention/type-hints and the actual usage in tests and examples. The module does not add overloads or `int | float` unions; it keeps the contract signatures as given and relies on Python's lack of runtime type enforcement.

11. **Bundle: "open choice: the method of the eigendecomposition"**  
    Listed as an open choice but irrelevant to this module (it belongs to a linear-algebra unit). The module does not perform any eigendecomposition, so this ambiguity is inapplicable here.

12. **Bundle: `new_mean` return type—list[float] vs. list[Sequence[float]]**  
    The convention says "a vector is a sequence of numbers" and "a function returns new lists or tuples." The `new_mean` signature returns `list[float]`, which is correct (it's one vector, not many). However, the module builds it as `[0.0] * dimension` and accumulates into it—this produces a flat list of floats, matching the contract. No ambiguity in practice, but the convention's "a matrix a sequence of rows" could confuse a reader about whether `new_mean` returns a row or a matrix.

13. **Bundle: REC-4 says "Counts are checked where they enter"**  
    The provenance entry for argument-errors says dimension and popsize are validated in `strategy_parameters`, not here. Yet the module re-validates them in `new_mean`. This is *extra* checking beyond what the provenance mandates—it guards against a caller constructing `StrategyParameters` directly (as the test helper `made()` does) with inconsistent values. The bundle's tests exercise this path (`test_numbers_that_do_not_fit_raise_value_error`), so the extra checks are required by the evaluations even though the provenance entry suggests they belong elsewhere.

14. **Bundle: Convention "the objective is minimised"**  
    This convention is stated once globally and REC-1 reinforces it with a warning about generators that sort largest-first. The module sorts ascending (smallest first), which matches. However, if the bundle's convention were wrong or reversed for some future use case, this module would silently produce incorrect results—there is no runtime check that the caller intends minimisation.

15. **Bundle: `ranked` uses `sorted(zip(fitnesses, solutions), key=lambda pair: pair[0])`**  
    Python's `sorted()` is stable (equal keys preserve insertion order), which satisfies REC-1's tie-breaking requirement. However, the bundle never states that Python's sort stability is relied upon—it only says "solutions of equal fitness keep their order." The module implicitly depends on this language guarantee; if a future Python changed sort to be unstable, the behaviour would break. This is a silent assumption about the platform.

16. **Bundle: `new_mean` does not check that `parameters.mu <= len(solutions)`**  
    If `mu > popsize`, the slice `ranked(…)[:parameters.mu]` simply returns fewer elements than mu, and then `weights[k]` would raise an `IndexError` when `k >= len(best)`. The bundle's provenance says strategy_parameters validates mu = popsize // 2, so this cannot happen with correct parameters. But the test helper `made()` constructs `StrategyParameters` directly without such validation. No test exercises `mu > popsize`, and the module does not guard against it—the error would surface as an unhandled `IndexError` rather than a `ValueError`.

17. **Bundle: Convention "Google-style docstring with a live `{python}` Examples block"**  
    Both functions have example blocks in their docstrings, matching the convention. The examples are embedded verbatim from the public contract section. No ambiguity here—the module satisfies this requirement.

18. **Bundle: REC-5 says "A mean that is built with integer arithmetic for integer points would return ints for weights such as 1"**  
    This warns against a specific bug. The module avoids it by initialising `mean = [0.0] * dimension` (floats) and accumulating via `w * float(sol[i])`. Even if all inputs are ints and the weight is 1.0, the result coordinates are floats because `0.0 + 1.0 * int` produces a float in Python. The module's choice to start with `[0.0] * dimension` rather than `[0] * dimension` is deliberate and correct per REC-5.

19. **Bundle: "convention: numbers are Python floats" vs. `ranked` returning solutions unchanged**  
    `ranked` returns a permutation of the input solutions—it does not convert them to floats or copy their contents. If a caller passes integer lists, `ranked`'s output still holds integers. The convention says "numbers are Python floats," which could be read as requiring conversion, but REC-5 only mandates float outputs for `new_mean`, not `ranked`. The module leaves `ranked`'s output types unchanged, matching the tests (which compare by equality, not type).

20. **Bundle: Public contract shows `from collections.abc import Sequence` implicitly**  
    The public contract uses `Sequence` in signatures but does not show the import. The module imports it from `collections.abc`. This is standard for Python ≥ 3.13 and unambiguous, but technically the bundle never states where `Sequence` comes from—it could be `typing.Sequence` (deprecated since 3.9) or `collections.abc.Sequence`. The module's choice of `collections.abc` matches the modern convention.
