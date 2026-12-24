# Ambiguity, silence and contradiction register for `recombination.py`

---

1. **Bundle section: Public contract vs. module docstring — import of `Sequence`**

   The public-contract code block shows both function signatures using `from collections.abc import Sequence`, but the block itself contains no import statement (it is meant as a skeleton). The Architecture section says "import nothing outside `depends_on`", and `depends_on` lists only `cmaregen.parameters`. The bundle never explicitly states that standard-library imports are permitted alongside the dependency import, though it could be inferred from the convention line "standard library only".

   **Module's choice:** Imports `Sequence` from `collections.abc`, treating it as an unrestricted standard-library import consistent with the type annotations in the contract. This is almost certainly correct but rests on inference rather than a bundle statement.

---

2. **Bundle section: Public contract — `new_mean` example block has no expected output**

   The `ranked` example ends with `print(ranked(...))` and the comment shows the expected result (`# [[1, 1], [2, 2], [0, 0]]`). The `new_mean` example also calls `print(new_mean(points, [3.0, 1.0, 9.0, 2.0], parameters))` but provides **no comment showing the expected output**. A reader (or a doctest runner) cannot verify correctness from the docstring alone.

   **Module's choice:** The module reproduces the example exactly as given in the contract — no expected-output comment is added. This preserves fidelity to the contract but leaves the docstring less useful than it could be for `new_mean`.

---

3. **Bundle section: Architecture open choices — "private helpers and their names"**

   The bundle lists this as an open choice, implying that private helper functions are a legitimate design option but not prescribing any. It is silent on whether the module *should* have helpers or *must not*.

   **Module's choice:** No private helpers are defined; all logic lives inside `ranked` and `new_mean`. The only cross-function call is `new_mean` delegating to `ranked`, which is a public-to-public call rather than a helper.

---

4. **Bundle section: Architecture open choices — "loops, comprehensions or helper functions for the sums over coordinates"**

   This open choice covers the weighted-mean summation in `new_mean`. A comprehension-based approach (e.g., `[sum(weights[k] * sol[i] for k in range(mu)) for i in range(dimension)]`) would produce the same result but with different floating-point accumulation order. The bundle's floats-with-tolerance convention acknowledges that "a regenerated module may add the same numbers in another order, and the last digits of a float then differ."

   **Module's choice:** Uses nested `for` loops accumulating into a pre-allocated `[0.0] * dimension` list. This accumulates coordinate-by-coordinate (all ranks for coordinate 0 first, then all ranks for coordinate 1, etc.), which is one valid order but not necessarily the same as what a comprehension would produce if it iterated rank-first.

---5. **Bundle section: Architecture open choices — "the names of local variables"**

   Open choice; no guidance on naming. The module uses `indices`, `ordered`, `best`, `result`, `w`, `sol`, `i`, `k`. These are reasonable but entirely unconstrained by the bundle.

   **Module's choice:** As stated above. No issue beyond acknowledging this is an open dimension.

---6. **Bundle section: Architecture open choices — "the wording of error messages"**

   The module defines four distinct `ValueError` messages across two functions. The bundle says only that a `ValueError` must be raised, never prescribing the message text. The test (`test_numbers_that_do_not_fit_raise_value_error`) checks only the exception type, not the message content.

   **Module's choice:** Descriptive f-string messages that include the relevant counts (e.g., `"solutions and fitnesses differ in length: {len(solutions)} vs {len(fitnesses)"`). These are helpful for debugging but could differ from any reference implementation's wording. No test will fail on this, so it is safe.

---7. **Bundle section: REC-4 / argument-errors — validation of `fitnesses` length in `new_mean`**

   The bundle says `new_mean` must raise `ValueError` when solutions and fitnesses differ in length (REC-4). The module does this by checking `len(solutions) != len(fitnesses)` *before* checking `len(solutions) != popsize`. If both conditions hold simultaneously, the first check fires. The order of validation is not prescribed.

   **Module's choice:** Length-mismatch between solutions and fitnesses is checked first; population-size mismatch second; per-solution dimension mismatch third. This ordering means that if someone passes 3 solutions with 4 fitness values *and* `popsize=4`, the error message says "differ in length" rather than "does not match popsize." The test does not distinguish these cases (it checks each condition separately), so this is safe but is an unspecified design choice.

---8. **Bundle section: Contracts of dependencies — `weights` ordering guarantee**

   The `StrategyParameters` docstring says weights are "the largest first" and positive, summing to 1. The bundle's intent REC-2 says weight `k` corresponds to the solution of rank `k`, where rank 0 is the best (smallest fitness). The module indexes `weights[k]` for the k-th ranked solution (`best[k]`). This assumes that `weights[0]` is the largest weight and applies to the best solution.

   However, the bundle never explicitly states what happens if a caller constructs `StrategyParameters` with weights in non-descending order (the test helper `made()` does exactly this — it accepts arbitrary weight lists). The module simply uses `weights[k]` for rank `k`, which is correct by definition regardless of whether the weights are sorted.

   **Module's choice:** Uses `weights[k]` for the k-th best solution, trusting that whoever built the parameters assigned the weights correctly to ranks. This works for both default and hand-built parameters. No assumption about weight ordering is made in this module.

---9. **Bundle section: Public contract — return type of `ranked`**

   The signature says `-> list[Sequence[float]]`. Each element of the returned list is a reference to one of the input sequences (not a copy). If the inputs are mutable lists, the returned list shares references with the original. The bundle's convention says "a function returns new lists or tuples and changes no argument" — but this refers to the *list container*, not deep-copying each element.

   **Module's choice:** Returns `[solutions[i] for i in indices]`, which is a new list containing references to the original solution sequences. This matches the convention (new list, arguments unchanged) and passes all tests, including `test_ranked_returns_a_new_list_and_changes_no_argument`. No deep copy is made.

---10. **Bundle section: Public contract — return type of `ranked` with non-float solutions**

    The test `test_solutions_of_equal_fitness_keep_their_order` passes string-element lists (`["a"]`, etc.) as "solutions." The type signature says `Sequence[Sequence[float]]`. The module does not enforce the element type, which is correct Python practice (type hints are not enforced at runtime) and consistent with the tests.

    **Module's choice:** Accepts any sequence of sequences regardless of the declared float type hint. This is standard Python behaviour and matches what the tests require.

---11. **Bundle section: Convention — "numbers are Python floats"**

    The convention says numbers are Python floats, yet `new_mean` receives solutions that may contain integers (the test uses `[4.0, 0.0]` etc., but also the example in the contract docstring uses `[4, 0]`). The module applies `float(sol[i])` during accumulation, which handles int inputs gracefully.

    **Module's choice:** Calls `float()` on each coordinate before multiplying by the weight. This is defensive and ensures the accumulator stays a float even if the input contains ints. It is not strictly required (Python would promote automatically) but adds clarity.

---12. **Bundle section: Convention — "a vector is a sequence of numbers and a matrix a sequence of rows; a function returns new lists or tuples"**

    The convention says functions return "new lists or tuples" but does not specify *which* (list vs tuple). Both `ranked` and `new_mean` return `list`. The tests confirm this: `assert type(result) is list`. So the choice is actually pinned by the tests, even though the bundle's prose is ambiguous.

    **Module's choice:** Returns `list` in both functions, matching the type annotations and the tests. No tuple variant is offered.

---13. **Bundle section: Convention — "the state and the parameters are frozen dataclasses; a function that advances them returns a new object"**

    This convention applies to other modules (e.g., `update.py`). For this module, `StrategyParameters` is received but never advanced or returned as a new object. The convention is silent on whether `new_mean` should also return updated parameters (it does not).

    **Module's choice:** `new_mean` returns only the mean vector; it does not produce or modify any state. This matches the contract signature and intent items. No contradiction, but the silence could mislead someone expecting a functional-update pattern.

---14. **Bundle section: Architecture — "open choice: the method of the eigendecomposition"**

    Listed as an open choice in this bundle's architecture section, though eigendecomposition belongs to `linalg`, not `recombination`. Its presence here is either a copy-paste artifact or indicates that the recombination module was expected to contain some linear-algebra code.

    **Module's choice:** Ignores this open choice as irrelevant to the two functions in scope (`ranked` and `new_mean`). No eigendecomposition occurs here.

---15. **Bundle section: REC-2 example — "With the weights 0.75 and 0.25 the best points `[0, 8]` and `[2, 2]` give `[0.5, 6.5]`"**

    The bundle states this as an invariant example but uses integer coordinates in the prose while the tests use floats (`[4.0, 0.0]`, etc.). The calculation: rank-0 point is `[0.0, 8.0]` (fitness 1.0), rank-1 is `[2.0, 2.0]` (fitness 2.0). Weighted mean coordinate 0: `0.75*0 + 0.25*2 = 0.5`. Coordinate 1: `0.75*8 + 0.25*2 = 6.5`. The bundle says `[0, 8]` and `[2, 2]`, which are the integer versions of these points.

    This is not a contradiction — it is an informal illustration using simpler numbers. But it introduces slight ambiguity about whether solutions must be floats or ints are acceptable.

    **Module's choice:** Accepts both via `float()` conversion. The test uses floats; the prose example uses ints. Both work.

---16. **Bundle section: Durable evaluations — `test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions`**

    This test checks that when two solutions have equal fitness and one is at rank 0 vs rank 1, the tie-breaking by input order matters because it determines which enters the weighted mean. Fitness values are `[1.0, 5.0, 5.0, 9.0]` with `mu=2`. The first case has points `[[8], [4], [0], [2]]` — ranks: fitness 1.0 (rank 0), then two tied at 5.0. Due to stable sort, the tie is broken by input order: `[4]` comes before `[0]` in the original list, so rank 1 goes to `[4]`. Result: `0.75*8 + 0.25*4 = 7.0`. The second case swaps positions of `[8]` and `[0]`, so `[0]` is at index 1 (before `[4]` at index 2), giving rank 1 to `[0]`: `0.75*8 + 0.25*0 = 6.0`.

    The bundle's REC-3 mentions "a tie at the edge is decided by the order of the solutions" in its evaluation list, confirming this is intentional. The stable-sort requirement from REC-1 ("solutions of equal fitness keep their order") is what makes this work. No ambiguity here — just noting that the test is subtle and depends on Python's `sorted` being stable (which it is by specification).

    **Module's choice:** Uses `sorted(range(len(fitnesses)), key=lambda i: fitnesses[i])`, which is guaranteed stable in Python ≥ 3.13 (and all CPython versions). This satisfies the tie-breaking requirement.

---17. **Bundle section: Public contract — docstring format**

    The convention says "Google-style docstring with a live ```{python} Examples block for every public name." Both functions have such blocks in the contract, but the `new_mean` example lacks expected output (see item 2). The module reproduces both examples verbatim from the contract.

    **Module's choice:** Reproduces the contract's docstrings exactly, including the incomplete example for `new_mean`. A regeneration could have added the missing output comment; the module does not take that liberty.

---18. **Bundle section: Architecture — "convention: one module per unit; the package `__init__` re-exports the public names"**

    The bundle says this but is silent on whether *this* module should define an `__all__`. Without `__all__`, `from cmaregen.recombination import *` would export everything, including `Sequence` and `StrategyParameters`.

    **Module's choice:** No `__all__` is defined. The public API surface (`ranked`, `new_mean`) is clear from the names, but a wildcard import would also pull in the two imported symbols. This is a minor omission that could matter if someone does `import *`.

---19. **Bundle section: REC-4 — validation scope**

    The bundle says "solutions and fitness values of different number raise ValueError in both functions." For `ranked`, this is the only validation required. But `ranked` does not check that each solution has consistent length (i.e., that all solutions are vectors of the same dimension). It simply sorts by fitness and returns references.

    The module does exactly this: `ranked` checks only `len(solutions) != len(fitnesses)` and nothing else. This matches REC-4, which assigns per-solution dimension checking to `new_mean` only.

    **Module's choice:** No dimension check in `ranked`; dimension check only in `new_mean`. This is correct per the bundle but could surprise a user who expects `ranked` to validate solution shapes.

---20. **Bundle section: Architecture open choices — "the wording of error messages"**

    Covered in item 6 above, but worth noting that the module uses four distinct error message templates while the tests only check for `ValueError` type (not message content). Any wording would pass. The module's choice is descriptive and includes relevant counts.
