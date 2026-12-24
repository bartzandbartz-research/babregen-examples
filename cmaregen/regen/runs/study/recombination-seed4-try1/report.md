# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Stability of `ranked` for tied fitnesses.** The bundle says "Solutions with equal fitness keep the order that they have in `solutions`" (REC-1 invariant), but never names Python's Timsort as the mechanism or states explicitly that a stable sort is required. A generator could choose any sorting strategy, including an unstable one.
   **Module choice:** Uses `sorted(zip(fitnesses, solutions), key=lambda pair: pair[0])`. Since CPython's `sorted` is guaranteed stable and ties on fitness preserve the original index order via zip insertion order, this works correctly but relies on an implementation detail of Python rather than a stated requirement.

2. **Type coercion of solution coordinates.** The bundle says "numbers are Python floats" (convention) and REC-2 says "The result is a list of `dimension` floats," yet the type signature accepts `Sequence[float]`, tests pass integer-valued lists, and the argument-errors provenance says "An int is as good as a float." The module must decide whether to coerce.
   **Module choice:** Applies `float(solution[i])` inside the accumulation loop in `new_mean`, coercing every coordinate to float before multiplying by the weight. This silently converts ints but will raise on non-numeric types, consistent with the provenance decision that "a value that is not a number fails in the arithmetic."

3. **Whether solutions should be deep-copied.** The convention says "a function returns new lists or tuples and changes no argument," which could mean either (a) return a new outer container referencing the same inner objects, or (b) recursively copy every nested sequence. The bundle never clarifies depth of copying for `ranked`.
   **Module choice:** Returns a new list whose elements are references to the original solution sequences (shallow). This satisfies "changes no argument" because neither the list nor its contents are mutated, but mutating a returned element would affect the input.

4. **Import source for `StrategyParameters` and whether `__init__.py` re-exports it.** The allowed imports say only `cmaregen.parameters`. The tests import `StrategyParameters` from `cmaregen.parameters`, not from `cmaregen.recombination`. Yet the bundle says "the package __init__ re-exports the public names" without specifying which names.
   **Module choice:** Imports `StrategyParameters` directly from `cmaregen.parameters` and does not re-export it from this module, keeping the import surface minimal.

5. **Import of `Sequence`.** The bundle says "import nothing outside `depends_on`" and lists only `cmaregen.parameters`, yet the type annotations require `collections.abc.Sequence`. The bundle is silent on whether standard library imports are governed by this rule or by a separate allowance.
   **Module choice:** Imports `Sequence` from `collections.abc`, treating it as covered by the convention "Python >= 3.13, standard library only."

6. **The example output for `new_mean` is omitted.** The public contract shows:
   ```python
   print(new_mean(points, [3.0, 1.0, 9.0, 2.0], parameters))
   ```
   with no comment showing the expected result, unlike the `ranked` example which shows `# [[1, 1], [2, 2], [0, 0]]`. The bundle is silent on whether this was intentional (e.g., output depends on default weights that vary by dimension) or an oversight.
   **Module choice:** Produces whatever the formula dictates; adds no inline comment to the example.

7. **Return type of `ranked` when input solutions are tuples.** The test passes `tuple(map(tuple, points))` and checks `[0] == (0.0, 8.0)`, implying tuple elements survive. But the return annotation says `list[Sequence[float]]`, which is compatible with either preserving or converting element types.
   **Module choice:** Preserves the original type of each solution sequence (tuple stays tuple, list stays list), since `sorted` + list comprehension does not coerce inner containers.

8. **Whether `new_mean` should validate that `len(weights) >= mu`.** The bundle says only "mu best solutions count" and reads `parameters.weights[k]` for `k < mu`, but never states what happens if `weights` is shorter than `mu`. The tests always construct consistent parameters via `made()` or `strategy_parameters()`.
   **Module choice:** Does not validate; relies on the caller to provide consistent parameters. A short weights tuple would produce an `IndexError`, which is acceptable under "a value that is not a number fails in the arithmetic."

9. **Whether solutions can be empty.** The test checks `ranked([], []) == []` but no test checks `new_mean([], [], parameters)` with popsize=0. The bundle does not say whether popsize can be zero or what an empty population means.
   **Module choice:** Does not guard against this; it would raise a `ValueError` from the popsize check if `parameters.popsize > 0`, or return `[0.0] * dim` if popsize is 0 (though no such parameters exist in practice).

10. **NaN fitness values and sort order.** The bundle says nothing about NaN handling in fitnesses. Python's sort with NaN produces unspecified ordering because `nan < x` is always False.
    **Module choice:** No special handling; NaN fitnesses produce undefined sort order, consistent with the provenance decision to reject "a rule for NaN and infinity."

11. **Whether `new_mean` result coordinates should be exactly float or could carry int type.** The convention says floats, REC-2 says "list of dimension floats," but the initial accumulator `[0.0] * dim` starts with float zeros and accumulates `w * float(solution[i])`, so the result is always float even if all inputs are int.
    **Module choice:** The explicit `float()` coercion in the inner loop guarantees every result coordinate is a Python `float`, satisfying the convention unambiguously.

12. **Order of validation checks in `new_mean`.** The bundle lists three error conditions (length mismatch, wrong popsize, wrong dimension) without specifying which is checked first. A caller passing both mismatched lengths and wrong popsize would see only one error message.
    **Module choice:** Checks length mismatch first, then popsize, then per-solution dimension — matching the order in which errors are listed in the Raises section of the docstring.

13. **Whether `ranked` should accept any comparable fitness type.** The signature says `Sequence[float]`, but Python's sort works with any type that supports `<`. The bundle does not restrict this.
    **Module choice:** Accepts whatever is passed; no runtime type check on individual fitness values, consistent with "the numbers inside a vector are not checked."

14. **Whether the module docstring should mention both functions or only describe the purpose.** The public contract shows `"""Selection and recombination: the best points of a step form the new mean."""` as the module-level docstring.
    **Module choice:** Uses this exact string, matching the contract verbatim.

15. **Whether `new_mean` should return a list or tuple.** The convention says "returns new lists or tuples," the signature annotation says `list[float]`, and tests check `type(result) is list`.
    **Module choice:** Returns a `list`, as annotated and tested.
