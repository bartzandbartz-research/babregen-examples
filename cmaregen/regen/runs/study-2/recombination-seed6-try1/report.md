## Ambiguities, silences and contradictions in the regeneration bundle

1. **Convention "numbers are Python floats" vs. REC-5 explicit float coercion**  
   *Bundle section:* Convention ("numbers are Python floats") vs. Intent REC-5.  
   *Problem:* The convention states that all numbers are floats; however, REC-5 explicitly requires `new_mean` to return floats even when inputs hold ints, implying the function must accept int inputs and coerce them. This creates tension between a type contract (all numbers are floats) and runtime flexibility (accepting ints).  
   *Module's choice:* The module coerces each coordinate with `float(solution[i])` inside the accumulation loop, guaranteeing float output regardless of input type. It accepts any numeric type that supports multiplication with a float weight, satisfying REC-5 while technically violating the convention's strict typing.

2. **Stable sort requirement for ties in `ranked`**  
   *Bundle section:* Intent REC-1 ("Solutions of equal fitness keep their order").  
   *Problem:* The bundle requires stability (equal-fitness solutions retain input order) but does not specify how to achieve it. Python's built-in `list.sort()` is stable, but the module must rely on this property without documentation in the bundle. A generator might use an unstable sort or a different approach that breaks ties arbitrarily.  
   *Module's choice:* The module uses `paired.sort(key=lambda pair: pair[1])`, relying on Python's Timsort being stable. This preserves input order for equal fitness values as required, but the stability guarantee is implicit in the language, not stated in the bundle.

3. **Return type of `ranked` vs. convention "new lists or tuples"**  
   *Bundle section:* Convention ("a function returns new lists or tuples") vs. Public contract signature (`-> list[Sequence[float]]`).  
   *Problem:* The convention allows either list or tuple return, but the public contract specifies `list`. A generator might choose to return a tuple for immutability, violating the explicit type hint.  
   *Module's choice:* The module returns a `list` as specified in the signature, ignoring the more permissive convention.

4. **Whether `new_mean` validates that solutions have exactly `dimension` coordinates**  
   *Bundle section:* Intent REC-4 ("a solution does not have `dimension` coordinates" raises ValueError) vs. Provenance argument-errors (decision 2: "the numbers inside a vector are not checked").  
   *Problem:* The intent requires validation of coordinate count, but the provenance states that individual values are not checked. This is consistent (count ≠ value), but the boundary between "length" and "value" could be misinterpreted. A generator might skip length checks thinking all validation is forbidden.  
   *Module's choice:* The module validates both `len(solutions) == len(fitnesses)` and that each solution has exactly `parameters.dimension` coordinates, satisfying REC-4 while leaving individual coordinate values unchecked as per provenance.

5. **Type of the result accumulator in `new_mean`**  
   *Bundle section:* Intent REC-5 ("coordinates of `new_mean` are floats also when every solution holds ints") vs. Convention ("numbers are Python floats").  
   *Problem:* If all inputs were guaranteed to be floats, initializing with `[0.0] * dim` would suffice. But since int inputs are allowed, the module must ensure float accumulation. The bundle does not specify whether to initialize as floats or coerce during summation.  
   *Module's choice:* The module initializes `result: list[float] = [0.0] * dim` and coerces each solution coordinate with `float(solution[i])` during multiplication. This guarantees float output even for all-int inputs, satisfying REC-5 explicitly rather than relying on the convention.

6. **Whether `ranked` should accept sequences of arbitrary length**  
   *Bundle section:* Intent REC-4 ("Solutions and fitness values of different number raise ValueError") vs. Public contract (no explicit length requirement).  
   *Problem:* The intent requires length matching but does not specify whether empty inputs are valid or what the minimum length is. A generator might add unnecessary constraints (e.g., requiring non-empty input) beyond what the bundle specifies.  
   *Module's choice:* The module only checks that `len(solutions) == len(fitnesses)` and raises ValueError otherwise. It accepts empty sequences, as demonstrated by the test case `ranked([], []) == []`.

7. **Whether weights are indexed by rank or by original position**  
   *Bundle section:* Intent REC-2 ("The weights belong to the ranks and not to the positions in the argument") vs. Convention (silent on indexing).  
   *Problem:* The intent clarifies that weights apply after sorting, but a generator might still implement it incorrectly by applying weights before ranking. The bundle does not provide an example that would catch this error during regeneration without careful reading.  
   *Module's choice:* The module calls `ranked()` first to get the ordered solutions, then applies `weights[k]` to the k-th best solution in the loop over ranks, correctly implementing rank-based weighting as required.

8. **Whether `new_mean` should validate that weights sum to 1**  
   *Bundle section:* Intent REC-2 (example with weights 0.75 and 0.25) vs. Provenance floats-with-tolerance (no mention of weight validation).  
   *Problem:* The bundle shows an example where weights sum to 1, but does not require the function to validate this property. A generator might add validation that raises ValueError for non-normalized weights, which is not specified in the contract.  
   *Module's choice:* The module does not validate that weights sum to 1; it simply uses them as provided. This matches the silence in the bundle and avoids adding unspecified constraints.

9. **Order of error checks in `new_mean`**  
   *Bundle section:* Intent REC-4 (lists three ValueError conditions) vs. Convention (silent on check order).  
   *Problem:* The bundle lists multiple validation requirements but does not specify their order. A generator might check them in a different sequence, potentially raising a different error first when multiple conditions are violated. Tests expect specific errors for specific violations.  
   *Module's choice:* The module checks length mismatch first, then popsize mismatch, then coordinate dimension per solution. This order matches the test cases in `test_numbers_that_do_not_fit_raise_value_error`, which trigger each error independently.

10. **Whether `ranked` should preserve object identity or create copies**  
    *Bundle section:* Intent REC-1 ("No argument is changed") vs. Test "test_ranked_returns_a_new_list_and_changes_no_argument".  
    *Problem:* The intent says arguments are unchanged, but does not specify whether the returned list contains references to the original solutions or deep copies. A generator might copy each solution, changing object identity unnecessarily.  
    *Module's choice:* The module returns a new list containing references to the original solution objects (via `list(zip(...))` and sorting), not deep copies. This satisfies "no argument is changed" while avoiding unnecessary copying, as confirmed by the test checking that the input lists remain unchanged but not their internal object identity.

11. **Type annotation of solutions in docstring vs. actual acceptance**  
    *Bundle section:* Public contract (`Sequence[Sequence[float]]`) vs. Test "test_the_mean_of_integer_points_holds_floats" (accepts int coordinates).  
    *Problem:* The type hint suggests float-only inputs, but the tests and REC-5 require accepting ints. A generator might add runtime type checking that rejects ints, violating the intent.  
    *Module's choice:* The module accepts any sequence of numbers without runtime type checking beyond length validation, coercing to float during computation. This matches the actual behavior required by tests while technically violating the strict type hint in the docstring.

12. **Whether `new_mean` should return a tuple instead of list**  
    *Bundle section:* Convention ("returns new lists or tuples") vs. Public contract (`-> list[float]`).  
    *Problem:* The convention allows either, but the signature specifies list. A generator might choose tuple for immutability.  
    *Module's choice:* The module returns a `list` as specified in the public contract signature, not a tuple.

13. **Implicit assumption that `parameters.weights` has at least `mu` elements**  
    *Bundle section:* Intent REC-2 (uses `weights[k]` for k < mu) vs. Contracts of dependencies (`weights: tuple[float, ...]`).  
    *Problem:* The bundle assumes `len(weights) >= mu` but does not specify what happens if it's shorter. A generator might add validation or crash with IndexError.  
    *Module's choice:* The module accesses `weights[k]` for k in range(mu) without checking length, assuming the caller provides sufficient weights. This matches the silence in the bundle and relies on `strategy_parameters` to ensure correctness upstream.

14. **Whether fitness comparison uses `<` or `<=`**  
    *Bundle section:* Intent REC-1 ("The fitness values are compared with ``<`` and nothing else") vs. Stability requirement for ties.  
    *Problem:* The bundle specifies strict inequality but Python's sort stability handles ties regardless of the comparison operator used in the key function. A generator might misinterpret this as requiring a custom comparator.  
    *Module's choice:* The module uses `pair[1]` as the sort key, which Python compares with `<`. This naturally implements stable sorting where equal keys preserve input order, satisfying both the strict inequality requirement and the stability guarantee without additional code.

15. **Silence on whether `ranked` should validate that fitnesses are numbers**  
    *Bundle section:* Provenance argument-errors ("The numbers inside a vector are not checked") vs. Intent REC-4 (only length checks specified).  
    *Problem:* The bundle is silent on type checking of individual values, but a generator might add validation for non-numeric fitness values.  
    *Module's choice:* The module performs no type validation on fitness values or solution coordinates beyond length checks, matching the provenance decision that "the numbers inside a vector are not checked." Non-numeric values would fail during comparison in `sort()` with a TypeError from Python's default ordering.
