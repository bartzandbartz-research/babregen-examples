# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **REC-2 / REC-3 — "mean" vs. "weighted sum"**  
   The module docstring, the function name `new_mean`, and several intent descriptions use the word *mean*, which normally implies that weights are normalised (summing to 1) or that a simple arithmetic mean is taken over selected solutions. Yet REC-2 explicitly prescribes a weighted **sum** whose result depends on whatever weights happen to be in `parameters.weights`, without any renormalisation step. The bundle never states whether the function should enforce Σ w = 1 before computing, nor does it say that callers are responsible for providing normalised weights.  
   **Module's choice:** Treats the weights as given and computes a weighted sum with no renormalisation. This matches REC-2's formula literally but would produce values ≠ "mean" in the usual sense if the weights did not sum to 1.

---

2. **REC-5 — float conversion of integer coordinates**  
   REC-5 states that "the coordinates of `new_mean` are floats also when every solution holds ints." The module achieves this by initialising the accumulator as `[0.0] * dim` and casting each coordinate with `float(sol[i])`. However, the bundle never says whether the function should reject non-float/non-int inputs (e.g., strings, complex numbers), nor whether it should convert fitness values to float before comparison.  
   **Module's choice:** Converts coordinates via `float()` but does not validate their type beyond length checks. Fitness values are used as-is for sorting without any coercion.

---

3. **REC-4 — error checking scope**  
   The bundle says: "A function that combines sequences raises ValueError when their lengths do not fit." But it is silent on whether `new_mean` should check individual solution dimensions before or after calling `ranked`, and whether the dimension check applies to all solutions or only those within the top μ. The module checks every solution's length, even though only μ are used.  
   **Module's choice:** Validates all solutions' lengths unconditionally, raising ValueError on any mismatch regardless of rank. This is stricter than what REC-3 implies ("only the μ best count") but safer for callers who might pass malformed data.

---

4. **Public contract — type hint precision**  
   The public signature declares `solutions: Sequence[Sequence[float]]` and returns `list[float]`. However, the test suite passes lists of integers (`[[4, 0], [0, 8], ...]`) and expects floats out. The bundle never specifies whether the function should coerce inputs or assume they are already float-compatible.  
   **Module's choice:** Accepts any numeric type for coordinates (via `float()` conversion) but does not validate types beyond length. This allows flexibility at the cost of potential silent coercion errors (e.g., string "3" would become 3.0).

---

5. **REC-1 — stability of sort under equal fitness**  
   REC-1 says: "Solutions with equal fitness keep the order that they have in `solutions`." Python's default `sorted()` is stable, so this should work. But the bundle does not specify whether the implementation must guarantee stability explicitly or may rely on language semantics. The module uses `sorted(... key=lambda pair: pair[0])`, which relies on Python's built-in stability.  
   **Module's choice:** Relies on Python's guaranteed stable sort. No explicit tie-breaking mechanism is added, assuming the language contract suffices.

---

6. **Architecture — import restrictions**  
   The bundle states: "import nothing outside `depends_on`", and lists only `cmaregen.parameters`. Yet the module imports `Sequence` from `collections.abc`, which is standard library but not listed in `depends_on`. The bundle does not clarify whether standard library imports are exempt from this rule or must be enumerated separately.  
   **Module's choice:** Imports `Sequence` from `collections.abc` as part of type hints, treating it as implicitly allowed under the "standard library only" convention mentioned elsewhere.

---

7. **REC-2 — weight indexing assumption**  
   REC-2 says weights are indexed by rank k from 0 to μ−1. But the bundle never specifies whether `parameters.weights` is guaranteed to have exactly μ elements, or whether it might be longer/shorter. The module assumes `len(weights) >= mu` without checking. If `weights` were shorter, an IndexError would occur silently.  
   **Module's choice:** Assumes `parameters.weights` has at least μ entries and indexes directly by rank k. No defensive check is added; responsibility lies with the caller to provide valid parameters.

---

8. **Durable evaluations — tolerance specification inconsistency**  
   The floats-with-tolerance provenance item says: "1e-12 for a closed formula, 1e-9 for state after several steps." But no evaluation in `test_regen_eval_recombination.py` uses 1e-9; all use 1e-12 or exact equality. The bundle never explains why recombination tests don't need looser tolerance despite floating-point accumulation.  
   **Module's choice:** No action needed—the module produces deterministic results for given inputs, so tight tolerances suffice. But the inconsistency in the provenance note suggests either unused guidance or misplaced expectations.

---

9. **Public contract — return type mutability**  
   The public signature returns `list[float]`, and REC-3 says "no argument is changed." But the bundle never specifies whether the returned list should be fresh or could share memory with inputs (e.g., via slicing). The module constructs a new list, satisfying immutability. However, the contract does not forbid returning a view or shared structure.  
   **Module's choice:** Returns a newly constructed list with no shared references to input solutions, ensuring full isolation as required by tests.

---

10. **REC-3 — "mean lies between best solutions" property**  
    REC-3 claims: "the mean lies between the best solutions." This is true only if weights are positive and sum to 1 (convex combination). The bundle never states that `new_mean` enforces or assumes this condition. If weights were negative or summed >1, the result could lie outside the convex hull.  
    **Module's choice:** Computes weighted sum without validating weight properties. Assumes caller provides valid weights per CMA-ES conventions but does not enforce them locally.

---

11. **Architecture — dataclass convention vs. function signature**  
    The bundle says: "state and parameters are frozen dataclasses; a function that advances them returns a new object." But `new_mean` takes `StrategyParameters` as input and returns a list, not a new parameter object. The convention implies parameters should be immutable and passed by value, which they are—but the module never documents whether mutating `parameters` would affect future calls (it wouldn't, since it's frozen).  
    **Module's choice:** Treats `StrategyParameters` as read-only input. No mutation occurs; relies on dataclass immutability guarantee from dependency.

---

12. **REC-4 — popsize validation timing**  
    REC-4 says new_mean raises ValueError if number of solutions ≠ popsize. But the bundle does not specify whether this check should occur before or after ranking, nor whether it should validate μ ≤ popsize. The module checks popsize early but never validates that μ is reasonable relative to popsize (e.g., μ > popsize would cause IndexError in loop).  
    **Module's choice:** Validates solution count against popsize upfront but assumes μ ≤ popsize without checking. Relies on `strategy_parameters` to enforce this invariant externally.

---

13. **Intent REC-2 — example calculation ambiguity**  
    REC-2 gives an example: "weights 0.75 and 0.25, points [0,8] and [2,2] give [0.5,6.5]." But it doesn't specify whether these are the only two points or part of a larger set. The module's behavior depends on whether other points exist with better fitness.  
    **Module's choice:** Implements general case—only top μ solutions contribute, regardless of total population size. Example is treated as illustrative, not exhaustive.

---

14. **Public contract — docstring example output**  
    The public docstring shows:
    ```python
    print(ranked([[0, 0], [1, 1], [2, 2]], [5.0, 0.5, 3.0]))
    ```
    But never states what the expected output is. A reader cannot verify correctness without running it. The bundle assumes the reader knows CMA-ES minimises.  
    **Module's choice:** Implements correctly per REC-1 (smallest fitness first), but relies on external knowledge that 0.5 < 3.0 < 5.0 determines order.

---

15. **Architecture — "one module per unit" vs. private helpers**  
    The bundle lists "private helpers and their names" as an open choice, yet also says "one module per unit." It's ambiguous whether helper functions should be defined in the same file (as private) or imported from elsewhere. The module defines no helpers—it inlines everything.  
    **Module's choice:** No private helpers; all logic is inline within public functions. This satisfies "one module per unit" but forfeits potential code reuse if other modules needed similar functionality.

---

16. **Durable evaluations — test coverage gap for weight validation**  
    The tests never verify behavior when weights are invalid (negative, sum ≠ 1, wrong length). REC-2 and REC-3 assume valid weights but provide no guardrails. The bundle is silent on whether `new_mean` should validate weights or trust the caller.  
    **Module's choice:** Trusts caller to provide valid weights per CMA-ES conventions. No validation performed; assumes correctness is enforced upstream in `strategy_parameters`.

---

17. **REC-3 — "order does not matter except ties" ambiguity**  
   REC-3 says: "The order of the solutions in the argument does not matter, except between solutions of equal fitness." But it doesn't specify whether this applies to identical points with different fitness (which should be ordered by fitness) or only to truly tied cases. The module sorts solely by fitness, so point identity/order is irrelevant unless fitness ties exist.  
   **Module's choice:** Orders purely by fitness value; original position affects only tie-breaking via stable sort. Matches REC-3's intent but requires precise interpretation of "except between solutions of equal fitness."

---

18. **Public contract — return type for ranked**  
   The public signature returns `list[Sequence[float]]`, but the test passes lists of strings (`["a"]`) and expects them back unchanged. The bundle never clarifies whether `ranked` should validate element types or accept any sequenceable object.  
   **Module's choice:** Accepts any sequence type for solutions without validation; sorts based only on fitness values. Type hints are advisory, not enforced at runtime.

---

19. **Architecture — convention "numbers are Python floats" vs. test inputs**  
   The bundle states: "numbers are Python floats," yet tests pass integer coordinates and expect float outputs. It's ambiguous whether input coercion is required or whether the function should preserve input types where possible.  
   **Module's choice:** Coerces all coordinates to float during accumulation, ensuring output type matches contract regardless of input type. This satisfies REC-5 but adds overhead for already-float inputs.

---

20. **REC-4 — error message wording as open choice**  
    The bundle lists "the wording of error messages" as an open choice, yet the module uses specific f-string formats that could break if tests checked exact strings. Fortunately, the durable evaluations use `pytest.raises(ValueError)` without matching messages, so this is safe. But future changes to error text would not be caught by current tests.  
    **Module's choice:** Uses descriptive but non-contractual error messages. Wording is free to change without breaking tests, per the open choice designation.
