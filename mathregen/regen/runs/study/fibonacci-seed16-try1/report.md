# Ambiguities, silences and contradictions in the bundle

1. **Architecture — "standard library only" vs "import nothing inside the package"**  
   The architecture section says both *"this unit may import: nothing inside the package"* and *"convention: Python >= 3.13, standard library only"*, which could be read as encouraging a `from functools import cache` or similar stdlib import for memoisation. The bundle never states explicitly whether stdlib imports are allowed in this module.  
   **Module's choice:** No imports at all — the iterative loop uses no external facility.

2. **Architecture — "open choice: the algorithm"**  
   The bundle lists iteration and fast-doubling as open choices but gives no guidance on when to prefer one, nor any performance threshold beyond "fast pace". For very large indices (e.g. `fibonacci(1_000_000)`) the two algorithms differ by orders of magnitude in wall-clock time.  
   **Module's choice:** Simple iterative O(n) addition — correct for every index Python can represent, but slow for very large ones.

3. **Architecture — "open choice: private helpers and their names"**  
   The bundle acknowledges that private helpers may exist but does not specify what they should be called or whether any are expected. This is a pure silence; it matters only if the algorithm required them (fast doubling, for example, typically needs a helper).  
   **Module's choice:** No private helpers — the loop body is self-contained inside `fibonacci`.

4. **Architecture — "open choice: the wording of error messages"**  
   The bundle explicitly leaves this open but does not state any convention or template that downstream tooling (e.g. snapshot tests, i18n) might expect.  
   **Module's choice:** Free-form f-strings in English (`"n must be an int, got …"` / `"n must be non-negative, got …"`).

5. **FIB-3 — `bool` rejection mechanism vs the public signature**  
   FIB-3 requires that a `bool` raises `TypeError`, yet Python's type system treats `bool` as a subclass of `int`. The bundle says "this includes `bool`" but never prescribes *how* to detect it. Two common approaches are `type(n) is not int` (rejects every non-exact type, including subclasses of `int`) and `isinstance(n, int) and not isinstance(n, bool)` (accepts `int` subclasses other than `bool`). The bundle does not say whether user-defined `int` subclasses should be accepted or rejected.  
   **Module's choice:** `type(n) is not int` — the strictest identity check; rejects every subclass of `int`, including any future user extension, and incidentally catches `bool`.

6. **FIB-3 — rejection order when both checks could apply**  
   The bundle lists negative-index (`ValueError`) and non-int-type (`TypeError`) as separate invariants but does not state which check runs first if a caller passes something that is "not an int" *and* conceptually negative (e.g. `-1` is a valid `int`, so this only arises for exotic types). The bundle is silent on precedence.  
   **Module's choice:** Type check (`TypeError`) before value check (`ValueError`).

7. **Public contract docstring — import path in the example**  
   The Examples block inside the public-contract signature reads `from mathregen.fibonacci import fibonacci`, while the architecture section says to write the file at `src/mathregen/fibonacci.py`. Depending on how the package is installed (editable, wheel, namespace), the import path could differ. The bundle does not clarify whether `mathregen` or a prefixed name should appear.  
   **Module's choice:** Uses exactly the import path from the contract docstring: `from mathregen.fibonacci import fibonacci`.

8. **Provenance — "no caller needs an approximate value for a very large index"**  
   The provenance section *assumes* this but never states a maximum supported index or any performance guarantee for large indices. A caller could reasonably expect `fibonacci(10**7)` to complete in reasonable time; the iterative approach makes that impractical (it would require ~10 million additions of ever-growing big integers).  
   **Module's choice:** No guard, no caching, no fast doubling — correctness is preserved for any index Python can hold in memory, but performance degrades linearly.

9. **Consumers — `scripts/table.py` and `README.md`**  
   The bundle lists these as consumers that "must keep working" but provides neither their source code nor the exact format they expect from `fibonacci`. If either consumer relies on a specific repr, locale formatting, or upper bound, the module cannot know.  
   **Module's choice:** Returns a plain Python `int`; no special formatting is applied.

10. **Architecture — "convention: one module per function"**  
    This convention implies that each public function lives in its own file and that cross-function imports are forbidden ("nothing inside the package"). Yet the bundle also says *"the package `__init__` re-exports the public names"*, which means `__init__.py` does import from sibling modules. The tension is whether "nothing inside the package" applies only to this module's own imports or as a blanket prohibition on intra-package imports everywhere.  
    **Module's choice:** Follows the letter of the constraint for *this* file — it imports nothing from within the package; `__init__.py` (not written here) handles re-exporting.

11. **FIB-3 — test uses `[1]` as a TypeError input**  
    The durable evaluation passes a list `[1]` to trigger `TypeError`. This is fine with `type(n) is not int`, but the bundle never specifies whether the error message should mention the offending type or value. Different wording could break doctests or snapshot tests that are not shown in the bundle.  
    **Module's choice:** The error message includes `type(n).__name__` (e.g. `'list'`) for `TypeError`, and the raw value of `n` for `ValueError`.

12. **Durable evaluations — no test for very large indices or timing**  
    The tests check up to `fibonacci(200)` but never stress-test performance. The bundle's "fast pace" note is about the regeneration workflow, not runtime performance of the function itself. There is no stated upper bound on index size that must be supported within a time limit.  
    **Module's choice:** No optimisation beyond the basic loop; any large-index performance is incidental to Python's arbitrary-integer arithmetic speed.
