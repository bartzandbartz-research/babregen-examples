# Ambiguity, silence, and contradiction analysis for `recombination.py`

---

1. **Bundle section: Architecture convention vs. Public contract — return type of `ranked`**
   The architecture convention says "a function returns new lists or tuples," which could mean the outer container may be a tuple. The public contract signature explicitly types the return as `list[Sequence[float]]`. The module follows the signature and always returns a `list`, ignoring the more permissive convention.

2. **Bundle section: Architecture — import of `StrategyParameters`**
   The bundle says "import nothing outside `depends_on`" and lists only `cmaregen.parameters` as a dependency, but never mentions importing from the standard library's `collections.abc`. The module imports `Sequence` from `collections.abc`; this is a standard-library name not listed in any explicit allow-list or `depends_on`, yet the convention also says "standard library only" for project dependencies.

3. **Bundle section: Architecture — private helpers**
   The bundle lists "private helpers and their names" as an open choice, implying they are expected to exist. The module defines none; it inlines all logic into the two public functions. This is valid under the open-choice declaration but represents a departure from what one might expect given that the choice was offered.

4. **Bundle section: Architecture — loops vs. comprehensions**
   "Loops, comprehensions or helper functions for the sums over coordinates" is an open choice. The module uses an explicit nested `for` loop with index-based iteration (`for k in range(mu): … for i in range(dimension):`) rather than a comprehension. This is allowed but constrains future readers who might expect a more idiomatic Python approach.

5. **Bundle section: Architecture convention — "numbers are Python floats"**
   The convention states numbers are Python floats, yet the type signature accepts `Sequence[float]` and the input may contain ints (the module's own example passes `[4, 0]`, not `[4.0, 0.0]`). The module silently coerces via `float(sol[i])` in the inner loop of `new_mean`. No explicit conversion is documented or validated at the boundary; int inputs are accepted without error.

6. **Bundle section: Architecture convention — "changes no argument"**
   The convention says a function returns new lists or tuples and changes no argument. For `ranked`, the module creates a new outer list but places references to the *same inner sequence objects* into it. The inner sequences are shared, not copied. This satisfies shallow immutability (the outer container is new) but would violate deep immutability if the caller mutated an inner sequence through the returned list.

7. **Bundle section: REC-4 and Architecture — `TypeError` for non-int fields**
   The provenance entry "argument-errors" says `strategy_parameters` raises `TypeError` for a value that is not an int, but this module does not validate whether `parameters.mu`, `parameters.popsize`, or `parameters.dimension` are actually ints. If someone constructed a `StrategyParameters` by hand with float fields (as the test helper `made()` does — it passes `mu=len(weights)` which is an int, so no issue arises in practice), the module would silently accept them. The bundle is silent on whether this module should add its own type checks beyond what `strategy_parameters` provides.

8. **Bundle section: REC-2 worked example vs. Public contract docstring example**
   REC-2 gives a concrete numerical invariant: "With the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`." The public contract's docstring example for `new_mean` uses popsize=4 with four points and default parameters (weights are *not* [0.75, 0.25] — they come from the log formula). These are different scenarios; neither is wrong, but a reader might conflate them. The module implements both correctly in their respective contexts.

9. **Bundle section: Public contract docstring example for `new_mean`**
   The example calls `strategy_parameters(2, popsize=4)` and passes four points with fitnesses `[3.0, 1.0, 9.0, 2.0]`. With mu = popsize // 2 = 2, only the two best solutions enter the mean. The expected output is not stated in the docstring (it uses `print`), so a reader cannot verify correctness from the bundle alone. The module computes it correctly for whatever weights `strategy_parameters` produces.

10. **Bundle section: Public contract docstring example for `ranked`**
    Similarly, the example prints `ranked([[0, 0], [1, 1], [2, 2]], [5.0, 0.5, 3.0])` but does not state the expected output. The module would produce `[[1, 1], [2, 2], [0, 0]]`.

11. **Bundle section: REC-1 — tie-breaking mechanism**
    "Solutions of equal fitness keep their order" is stated as an invariant but no mechanism is specified (stable sort? explicit index key?). The module uses `sorted(range(len(fitnesses)), key=lambda k: (fitnesses[k], k))`, which sorts by `(fitness, original_index)`. This is correct and stable. However, the bundle never prescribes this implementation strategy; a simple `sorted(enumerate(...), key=...)` or `list.sort(key=..., stable=True)` would also work. The choice of sorting indices rather than solutions directly is an open decision not constrained by the bundle.

12. **Bundle section: Architecture convention — "the state and the parameters are frozen dataclasses"**
    This convention says parameters are frozen dataclasses, but `StrategyParameters` in the dependency contract has no validation (`"the class itself checks nothing"`). The module trusts all fields of `parameters` implicitly. If `mu > popsize`, or if `weights` is shorter than `mu`, or if `dimension <= 0`, the module will produce wrong results or raise an uncontrolled exception (e.g., `IndexError`). The bundle is silent on whether this module should guard against such misuse of a hand-constructed `StrategyParameters`.

13. **Bundle section: Architecture convention — "the objective is minimised"**
    This is stated as a convention but never enforced or documented at runtime. If someone passes maximisation fitness values, the module will silently produce wrong results (selecting the *worst* solutions). The bundle provides no mechanism to detect this; it relies entirely on caller discipline.

14. **Bundle section: Architecture — `open choice: the method of the eigendecomposition`**
    This open choice is listed in the architecture section but has nothing to do with recombination. It appears to be a copy-paste artefact from a shared bundle template or an error. The module correctly ignores it.

15. **Bundle section: Architecture convention — "one module per unit; the package `__init__` re-exports"**
    The bundle says `__init__.py` re-exports public names, but this module has no explicit `__all__`. Whether `from cmaregen.recombination import *` would export both functions depends on whether `__init__.py` does `from .recombination import ranked, new_mean` or uses some other mechanism. The module itself is silent on `__all__`.

16. **Bundle section: Architecture convention — "a vector is a sequence of numbers and a matrix a sequence of rows"**
    The type signature for solutions is `Sequence[Sequence[float]]`, which matches this convention (a matrix of rows). However, the test `test_solutions_of_equal_fitness_keep_their_order` passes solutions like `[["a"], ["b"]]` — strings inside sequences, not floats. The module's `ranked` function does not type-check inner elements and works correctly with any comparable type. This is consistent with the convention that "the numbers inside a vector are not checked" (from provenance), but it contradicts the type signature which says `Sequence[float]`.

17. **Bundle section: REC-3 — "The mean of equal points is that point"**
    The invariant states this as a property, relying on weights summing to 1. The module does not verify that `sum(weights) == 1`; it trusts the parameters. If someone passes weights that don't sum to 1 (e.g., via a hand-constructed `StrategyParameters`), the mean of equal points would *not* be that point. The bundle is silent on whether this invariant should be enforced at runtime.

18. **Bundle section: Architecture convention — "Python >= 3.13"**
    The module uses no Python 3.13-specific features. It could run on any Python ≥ 3.9 (when `collections.abc.Sequence` became subscriptable in type annotations). The bundle states a floor of 3.13 but the code does not leverage it; there is no ambiguity here, just an observation that the module is more portable than the convention requires.

19. **Bundle section: Durable evaluations — `test_the_mean_uses_the_weights_of_the_default_parameters`**
    The test constructs points as `[float(k * k - 3 * i) for i in range(3)] for k in range(parameters.popsize)` and computes the expected result using the same sorting logic (`sorted(range(len(values)), key=lambda k: (values[k], k))`). This mirrors the module's implementation strategy. If the module used a different tie-breaking mechanism (e.g., last-occurrence-wins), the test would still pass because it uses the same `(value, index)` sort. The bundle does not specify *which* stable-sort algorithm to use, only that ties are broken by input order; any correct stable sort satisfies this.

20. **Bundle section: Public contract — `Raises` section of `new_mean`**
    The docstring lists three conditions for `ValueError`: length mismatch between solutions and fitnesses, wrong number of solutions vs. popsize, and wrong dimension of a solution. The module checks these in that order (mismatch → popsize → per-solution dimension). However, the test `test_numbers_that_do_not_fit_raise_value_error` also expects `ValueError` when `len(solutions) == len(fitnesses)` but both differ from popsize *and* one solution has wrong dimensions. The module checks popsize before dimensions, so if both are wrong simultaneously, it raises on popsize first. This is consistent with the test (which tests each condition in isolation), but the bundle does not prescribe check ordering when multiple conditions fail at once.

21. **Bundle section: Architecture — `open choice: the names of local variables`**
    The module uses descriptive names (`indices`, `ordered`, `result`, `w`, `sol`, `i`, `k`). This is an open choice with no constraint; listed here for completeness since the bundle explicitly marks it as open.

22. **Bundle section: Architecture — `open choice: the wording of error messages`**
    The module provides detailed f-string error messages that include the actual values (e.g., `"solutions and fitnesses differ in length: {len(solutions)} solutions but {len(fitnesses)} fitness values"`). This is more informative than a bare `ValueError("mismatch")`. The bundle marks wording as an open choice; no constraint exists.

23. **Bundle section: Public contract — docstring for `ranked` says "The arguments are not changed"**
    The module satisfies this by creating a new list. However, it does not document that the *inner* sequences in the returned list are shared references. A caller who mutates an inner sequence through the result would also mutate the original input's inner sequence. The bundle is silent on whether deep copying is required; the convention "changes no argument" is interpreted as shallow immutability (the outer container and length are preserved, not the contents of nested sequences).

24. **Bundle section: Durable evaluations — `test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions`**
    The test passes `[1.0, 5.0, 5.0, 9.0]` as fitnesses with mu=2. Two solutions tie at 5.0 (the second-best). With weights [0.75, 0.25], the result depends on which tied solution is ranked second. The test asserts different results for two orderings of input, confirming that first-occurrence wins in ties. The module's `(fitnesses[k], k)` sort key ensures this. However, the bundle's REC-1 says "Solutions of equal fitness keep their order" without specifying *which* tied solutions enter the mean when mu cuts through a tie group. The module resolves this by giving earlier-indexed solutions higher priority (lower rank), which is consistent with Python's stable sort semantics but is not explicitly stated in the bundle — it is implied by "keep their order."

25. **Bundle section: Architecture convention — "convention: Google-style docstring"**
    The module uses Google-style docstrings (with `Args:`, `Returns:`, `Raises:` sections). However, the `Raises` section lists conditions but does not use the standard Google format of listing exception type followed by condition on a new line. It uses inline prose within the `ValueError:` entry. This is consistent with the public contract's own docstrings (which also use this style), so there is no contradiction — just an observation that "Google-style" is interpreted loosely here.
