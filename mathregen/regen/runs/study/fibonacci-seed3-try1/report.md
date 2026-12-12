# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle lists iteration vs. fast doubling as an open choice without prescribing either. Fast doubling computes `fibonacci(n)` in O(log n) multiplications; naive iteration is O(n). For very large `n` (say 10⁶), the difference is dramatic. The module chooses **naive iterative** addition (`for _ in range(n): a, b = b, a + b`). This satisfies every evaluation but is asymptotically slower than fast doubling for large indices.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**
   Declared open; the module defines none. The single function is self-contained with no helper. No issue arises, but the bundle's inclusion of this item suggests the author anticipated that some implementations might need a helper (e.g., for fast doubling) and wanted the name to be considered.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   Declared open; no evaluation checks message text. The module writes `"n must be an int, got {type(n).__name__!s}"` and `"n must be non-negative, got {n}"`. These are reasonable but arbitrary; any other wording is equally valid per the bundle.

4. **Bundle section: Intent FIB-3 / Provenance "integers-only" vs. Python's `bool ⊂ int`**
   The intent says an index that is not an `int` raises `TypeError`, and separately that a `bool` also raises `TypeError`. But in Python, `isinstance(True, int)` is `True`, so any implementation using only `isinstance(n, int)` would accept booleans. The bundle does not explain *how* to distinguish them; it simply states both requirements as facts. The module uses `type(n) is bool` (exact type identity), which rejects `bool` subclasses but also means that a caller-defined subclass of `int` whose metaclass somehow produces a `True`-like value would slip through the first check and be accepted by `isinstance`. More practically, `type(n) is bool` fails to catch a custom class that *is* a direct `bool` instance via some exotic mechanism — but this is vanishingly unlikely.

5. **Bundle section: Architecture — "allowed" vs. "depends_on"**
   Both say "nothing inside the package." The two terms ("allowed imports" and "depends-on") are defined with identical content, making it unclear whether they carry different semantic weight (e.g., `allowed` might mean *permitted* while `depends_on` means *required*). The module imports nothing, so no ambiguity manifests.

6. **Bundle section: Intent FIB-1 — scope of the invariant**
   The invariant states `fibonacci(n) == fibonacci(n - 1) + fibonacci(n - 2)` for every n ≥ 2. This implicitly requires that `fibonacci(0)` and `fibonacci(1)` are defined first, but does not state whether negative indices beyond −1 should also satisfy a reflected recurrence (e.g., F(−n) = (−1)^(n+1) F(n)). The module raises `ValueError` for all negatives, which is consistent with the explicit contract but leaves the question of negative-index semantics unexplored.

7. **Bundle section: Public contract — docstring says "Raises TypeError if n … is a bool" but not *why***
   The docstring in the contract (and therefore the module) lists `bool` as triggering `TypeError`, but does not explain that this is because Python treats `bool` as a subclass of `int`. A reader might wonder whether other int-like types (e.g., numpy integers, sympy Integers) are also rejected. The module's `type(n) is bool` check rejects only the exact built-in `bool`; a hypothetical `class MyBool(int): pass` instance would be accepted.

8. **Bundle section: Durable evaluations — no test for very large `n`**
   The largest index tested is 200 (≈41 digits). There is no evaluation that exercises the O(n) iteration at scale (e.g., n = 10⁶ or n = 10⁸), so a performance regression from naive iteration vs. fast doubling would go undetected. The module's choice of iteration is therefore safe with respect to the evaluations but could be slow in production for large indices.

9. **Bundle section: Architecture — "convention: one module per function; the package `__init__` re-exports"**
   This convention describes a structural requirement that lives outside this file, yet it affects whether the module should define `__all__`. The bundle never mentions `__all__`, and the contract's docstring shows no `__all__`. The module defines none. If the package `__init__.py` uses `from mathregen.fibonacci import *`, an absent `__all__` would export every public name (including any future private helpers). This is a latent risk but does not affect current correctness.

10. **Bundle section: Intent FIB-3 — "a float with an integral value such as 3.0"**
    The intent explicitly calls out that `fibonacci(3.0)` must raise `TypeError`. The module's check (`not isinstance(n, int)`) does reject floats because `isinstance(3.0, int)` is `False`. However, the module does not distinguish between "wrong type" and "right type but bool" in a way that would allow different error messages for each case — both produce the same message template `"n must be an int, got {type(n).__name__!s}"`, which says "got float" or "got bool." This is fine per the open-choice on wording, but the bundle's emphasis on `bool` as a special case (separate intent line, separate evaluation function) suggests it might deserve a distinct message.

11. **Bundle section: Consumers — "`scripts/table.py` prints the first values"**
    The bundle lists this consumer but provides no information about what "the first values" means (how many? which range?). If `table.py` calls `fibonacci(n)` for some large upper bound, the O(n) iteration could be slow. The module's choice is irrelevant here — it satisfies whatever `table.py` does — but the bundle's silence on the range makes it impossible to assess whether performance matters.

12. **Bundle section: Architecture — "Pace: fast"**
    The word "fast" appears without definition. It could mean (a) wall-clock development speed, (b) runtime performance of the function, or (c) that evaluations should pass quickly. Under interpretation (b), naive iteration is the wrong choice for large `n`; under (a) or (c), it is fine. The module implicitly interprets "fast" as a development-pace directive and optimises for simplicity over asymptotic performance.

13. **Bundle section: Intent FIB-2 — "exact for every index, however large"**
    The invariant says the result must be exact "however large," but no evaluation tests beyond `n = 200`. Python's arbitrary-precision integers guarantee exactness for any size, so this is automatically satisfied. However, an implementation using a closed-form formula (explicitly rejected) or floating-point intermediate values would violate it silently. The bundle correctly rejects those approaches but does not specify whether the *implementation* should document its integer-only nature in the code (e.g., via comments), nor whether intermediate overflow-like situations need guarding.

14. **Bundle section: Public contract — docstring `Examples` block uses a live `{python}` directive**
    The convention says "a live ```{python} Examples block for every public function." This is a Jupyter/Quarto-specific feature (executable code cells in documentation). The module reproduces the example exactly as given, but the bundle does not specify what happens if the import path `from mathregen.fibonacci import fibonacci` fails during doc-building (e.g., if the package is not installed). This is an infrastructure concern outside the function itself.

15. **Bundle section: Architecture — "Python >= 3.13"**
    The bundle states Python ≥ 3.13 as a convention, but nothing in the module or the evaluations requires any feature newer than Python 3.x broadly (the code uses no match statements, no PEP 695 type parameters, etc.). The choice to use only ancient-compatible syntax is safe but means the module would also work on older Pythons, contradicting an implicit expectation that ≥ 3.13 features might be used or required.
