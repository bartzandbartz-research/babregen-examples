## Ambiguities, silences, and contradictions resolved by `recombination.py`

1. **Convention: "a function returns new lists or tuples" vs. concrete return type**
   - *Bundle section:* Architecture conventions say "a function returns new lists or tuples"; the public contract signature for `ranked` says `-> list[Sequence[float]]`.
   - *Problem:* The convention leaves open whether any given function must return a list specifically, or may choose either. The signature disambiguates for `ranked`, but the convention could be read as allowing tuples in some cases.
   - *Module's choice:* Follows the concrete signatures: both functions return `list`.

2. **Convention: "numbers are Python floats" vs. tests using non-float sequences**
   - *Bundle section:* Architecture conventions state numbers are Python floats; but test `test_solutions_of_equal_fitness_keep_their_order` passes `[["a"], ["b"], …]` (strings) and `test_ranked_returns_a_new_list_and_changes_no_argument` passes tuples.
   - *Problem:* The type annotation says `Sequence[float]`, the convention says floats, but the tests exercise non-numeric and non-list types through `ranked`. It is unclear whether `ranked` should enforce float types or accept any comparable values.
   - *Module's choice:* No runtime type check on individual elements; sorting relies on Python's natural ordering of whatever is present, so strings, ints, tuples all work.

3. **Convention: "frozen dataclasses" vs. plain class in contract**
   - *Bundle section:* Architecture conventions say "the state and the parameters are frozen dataclasses"; the dependency contract shows `@dataclass(frozen=True)` on `StrategyParameters`.
   - *Problem:* No ambiguity for this module per se, but a reader might wonder whether `recombination.py` itself should define or re-export anything related to that convention. It does not and need not.
   - *Module's choice:* Imports only the class name `StrategyParameters` for type annotation; no dataclass logic here.

4. **Open choice: loops, comprehensions, helper functions for coordinate sums**
   - *Bundle section:* Architecture open choices list "loops, comprehensions or helper functions for the sums over coordinates."
   - *Problem:* The bundle does not prescribe which style to use; all three are permitted.
   - *Module's choice:* Uses a triple-nested loop (`for k … for i`) with an explicit accumulator list `mean = [0.0] * dimension`. No comprehension or helper function is used for the inner sum.

5. **Open choice: private helpers and their names**
   - *Bundle section:* Architecture open choices list "private helpers and their names."
   - *Problem:* The bundle does not say whether any private helpers are expected or what they might be called.
   - *Module's choice:* No private helper functions; `new_mean` calls the public `ranked` directly.

6. **Open choice: variable names**
   - *Bundle section:* Architecture open choices list "the names of local variables."
   - *Problem:* The bundle is silent on naming, leaving it entirely to the implementer.
   - *Module's choice:* Uses short but descriptive names (`paired`, `ordered`, `mean`, `w`, `sol`, `idx`).

7. **Open choice: error message wording**
   - *Bundle section:* Architecture open choices list "the wording of error messages."
   - *Problem:* The bundle requires `ValueError` but does not prescribe the message text. Tests only check that a `ValueError` is raised, never its string.
   - *Module's choice:* Writes descriptive f-string messages (e.g., `"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)}"`).

8. **Import of `Sequence`: not covered by "import nothing outside depends_on"**
   - *Bundle section:* Architecture says "import nothing outside `depends_on`" and lists only `cmaregen.parameters`. The public contract uses `from collections.abc import Sequence` in the type annotation.
   - *Problem:* Strictly read, importing from the standard library is "outside depends_on." However, another convention says "standard library only," which seems to permit it. The bundle does not reconcile these two statements.
   - *Module's choice:* Imports `Sequence` from `collections.abc`, treating the "standard library only" convention as an implicit allowance for stdlib imports alongside the `depends_on` restriction on project-internal imports.

9. **Import of `StrategyParameters`: present in module but absent from contract snippet**
   - *Bundle section:* The public contract code block shows no import line; yet the signature uses `StrategyParameters`.
   - *Problem:* A reader could conclude that `StrategyParameters` is not needed or that the annotation should be omitted.
   - *Module's choice:* Imports it (`from cmaregen.parameters import StrategyParameters`) to match the signature and enable type checking.

10. **Double length check in `new_mean`: redundant but required**
    - *Bundle section:* REC-4 says both functions raise `ValueError` for mismatched lengths; provenance "argument-errors" says "A function that combines sequences raises ValueError when their lengths do not fit."
    - *Problem:* The module checks `len(solutions) != len(fitnesses)` explicitly at the top of `new_mean`, then calls `ranked` which performs the same check again. It is unclear whether the bundle intends this redundancy or expects `new_mean` to delegate entirely and let `ranked`'s exception propagate.
    - *Module's choice:* Checks lengths explicitly before calling `ranked`, providing an earlier, more specific error message. The duplicate check inside `ranked` never fires in normal flow.

11. **Stability of sort for equal fitness**
    - *Bundle section:* REC-1 says "Solutions of equal fitness keep their order."
    - *Problem:* Python's `list.sort()` is guaranteed stable (Timsort), but the bundle does not state this explicitly as a requirement on the implementation. A reader unfamiliar with Python's sort guarantee might implement an unstable sort.
    - *Module's choice:* Relies implicitly on Python's stable sort via `paired.sort(key=lambda pair: pair[1])`. No explicit stability mechanism is added.

12. **`new_mean` return type for integer inputs**
    - *Bundle section:* Convention says "numbers are Python floats"; REC-2 says "The result is a list of `dimension` floats." The example in the contract passes integers (`[4, 0]`).
    - *Problem:* If all weights and coordinates are exact binary fractions and all inputs are ints, could the sum remain an int? The bundle does not clarify whether integer arithmetic should be avoided or coerced.
    - *Module's choice:* Initializes `mean = [0.0] * dimension` (floats) and casts each coordinate with `float(sol[i])`, guaranteeing float output regardless of input type.

13. **Whether `new_mean` should validate that `len(weights) >= mu`**
    - *Bundle section:* REC-4 lists the errors `new_mean` must raise; it does not mention validating `parameters.weights`. The dependency contract says weights is a tuple of `mu` floats.
    - *Problem:* If someone constructs a `StrategyParameters` with fewer weights than `mu`, the loop `for k in range(mu)` would index out of bounds on `weights[k]`. The bundle does not say whether this is a precondition or an error to guard against.
    - *Module's choice:* No check; trusts that `parameters.weights` has at least `mu` elements, relying on `strategy_parameters` (or the frozen dataclass constructor) to have set them correctly.

14. **Whether `ranked` should accept tuples as input**
    - *Bundle section:* The type annotation says `Sequence[Sequence[float]]`; test `test_ranked_returns_a_new_list_and_changes_no_argument` passes a tuple of tuples.
    - *Problem:* The bundle does not explicitly state that the functions must work with any `Sequence`, only that they accept `Sequence`. It is unclear whether this is merely compatible-by-type or an intentional flexibility requirement.
    - *Module's choice:* Works transparently with any `Sequence` (list, tuple) because it uses `zip`, indexing by position, and `len()`—all of which work on sequences.

15. **No module-level `__all__`**
    - *Bundle section:* Convention says "the package `__init__` re-exports the public names"; no mention of `__all__` in this module.
    - *Problem:* Without `__all__`, a wildcard import would expose both functions but also any accidentally-defined private names. The bundle does not require `__all__`.
    - *Module's choice:* No `__all__` is defined; the two public functions are importable by name.

16. **The docstring example for `ranked` prints without asserting**
    - *Bundle section:* Convention says "Google-style docstring with a live ```{python} Examples block for every public name." The contract's example for `ranked` is just a `print` call.
    - *Problem:* It is unclear whether the example must produce an observable assertion or merely run without error. A doctest framework would require expected output; a Jupyter-style live block might not.
    - *Module's choice:* Copies the contract's example verbatim (a bare `print`), satisfying "live" in the sense that it executes, but producing no checkable output.

17. **The docstring example for `new_mean` calls an undefined helper**
    - *Bundle section:* Convention says "the package `__init__` re-exports the public names"; the contract example imports `strategy_parameters` from `cmaregen.parameters`, which is a valid dependency.
    - *Problem:* None—the import works given the declared dependency. However, if someone reads only this module in isolation without the bundle's dependency graph, the cross-module import looks like an undocumented coupling.
    - *Module's choice:* Keeps the example exactly as specified; no additional guard or fallback is added.

18. **Whether `ranked` must return a new list of the same objects (shallow copy) or deep copies**
    - *Bundle section:* REC-1 says "No argument is changed"; tests verify that input lists are unmodified but do not check whether returned sub-lists are the same objects or copies.
    - *Problem:* The bundle does not specify shallow vs. deep copying of individual solutions. A caller could mutate a solution obtained from `ranked` and affect the original if only a shallow copy is made.
    - *Module's choice:* Returns references to the same inner sequence objects (shallow); no copying of individual solutions occurs.

19. **The relationship between `mu`, `popsize`, and which positions are "best"**
    - *Bundle section:* REC-2 says "Coordinate i … is the sum over ranks k below mu"; REC-3 says "Only the mu best solutions count." The dependency contract defines `mu = popsize // 2`.
    - *Problem:* The bundle never explicitly states what happens if `mu > len(ordered)` after ranking. Since `new_mean` checks that `len(solutions) == popsize`, and `popsize >= 2` is enforced by `strategy_parameters`, and `mu = popsize // 2 <= popsize`, this should always hold—but the bundle does not state this invariant as a precondition of `new_mean`.
    - *Module's choice:* Does not guard against `mu > len(ordered)`; trusts that the caller provides consistent parameters.

20. **The convention "an evaluation states the tolerance" vs. tests using exact equality on floats**
    - *Bundle section:* The `floats-with-tolerance` provenance says evaluations compare with stated tolerance or check properties; but some tests use `==` on float lists (e.g., `assert new_mean(…) == [0.5, 6.5]`).
    - *Problem:* It is unclear whether the convention applies to durable evaluations or only to external comparisons. The exact-equality assertions suggest these particular values are expected to be exact in binary arithmetic (0.75 × value + 0.25 × value can be exact for small integers).
    - *Module's choice:* Computes with plain float arithmetic; the module makes no accommodation beyond using standard IEEE 754 doubles, relying on the test author having chosen values where exactness holds.

21. **No explicit handling of `mu == 0`**
    - *Bundle section:* The dependency contract says `popsize >= 2`, hence `mu = popsize // 2 >= 1`. But nothing in REC-4 or the contract for `new_mean` addresses `mu == 0`.
    - *Problem:* If someone constructs parameters with `mu=0` by hand (as the test helper `made()` could), the loop body never executes and `[0.0] * dimension` is returned—a zero vector. The bundle does not say whether this should be an error.
    - *Module's choice:* Returns a zero vector silently; no guard against `mu == 0`.

22. **The module docstring**
    - *Bundle section:* Convention says "Google-style docstring with a live Examples block for every public name"; the contract provides a module-level docstring.
    - *Problem:* No ambiguity—this is simply reproduced faithfully.
    - *Module's choice:* Copies `"Selection and recombination: the best points of a step form the new mean."` verbatim from the contract.

23. **Whether `new_mean` should call `ranked` or inline its logic**
    - *Bundle section:* REC-2 says "The solutions are ranked as `ranked` does"; no explicit instruction to call the public function vs. re-implementing.
    - *Problem:* The bundle could be read either way—calling `ranked` couples the two functions but avoids duplication; inlining decouples them but risks divergence.
    - *Module's choice:* Calls `ranked(solutions, fitnesses)` directly, ensuring consistent behaviour and avoiding code duplication.

24. **The provenance "argument-errors" says "(a bool is not an int here)" for type checking**
    - *Bundle section:* Provenance argument-errors item (1) says `strategy_parameters` raises TypeError for a non-int; the contract for `StrategyParameters` class says "the class itself checks nothing."
    - *Problem:* The bundle places all validation in the factory function, not the dataclass. But it does not explicitly state that consumer functions like `new_mean` may trust their parameters without re-validating types. A defensive implementation might add type checks here.
    - *Module's choice:* No type checking of `parameters` fields beyond using them; trusts that they were validated at construction time.

25. **The test uses a non-float element in one case but the module annotation says float**
    - *Bundle section:* The durable evaluation `test_numbers_that_do_not_fit_raise_value_error` passes `[2.0]` (a single-element list) among otherwise 2-element lists; this is caught by the dimension check, not a type error. But elsewhere tests pass integers where floats are annotated.
    - *Problem:* The bundle does not clarify whether runtime type enforcement is expected or whether annotations are purely documentation. No test checks that passing a non-numeric raises an error.
    - *Module's choice:* Relies on Python duck typing; no runtime type check of individual coordinate values.
