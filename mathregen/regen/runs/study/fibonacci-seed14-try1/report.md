# Ambiguities, silences, and contradictions in the bundle

---

1. **Algorithm choice** — *Bundle: Architecture ("open choice: the algorithm")*  
   The bundle explicitly leaves iteration versus fast-doubling (or any other strategy) open. The module chooses a simple iterative loop that accumulates two values. This is O(n) additions; for very large `n` it will be noticeably slower than fast doubling, but no performance requirement in the bundle constrains that choice.

2. **Private helpers** — *Bundle: Architecture ("open choice: private helpers and their names")*  
   The bundle allows private helpers but does not require any. The module introduces none; all logic lives inside `fibonacci` itself.

3. **Error message wording** — *Bundle: Architecture ("open choice: the wording of error messages"); Intent FIB-3*  
   FIB-3 mandates the exception types (`TypeError`, `ValueError`) but says nothing about their messages. The module uses short, ad-hoc strings (`"n must be an int, not …"`, `"n must be non-negative"`). No test checks message content, so any wording would pass; the choice is arbitrary.

4. **`bool` rejection strategy** — *Bundle: Intent FIB-3*  
   FIB-3 says `bool` must raise `TypeError` but does not prescribe how. The module uses a separate `isinstance(n, bool)` guard *before* the general `isinstance(n, int)` check, because `bool` is a subclass of `int` and would otherwise pass the second check silently. This two-step pattern is an implementation decision forced by Python's type hierarchy; the bundle does not discuss it.

5. **Whether to accept `float` subclasses or other numeric types** — *Bundle: Intent FIB-3, Provenance "integers-only"*  
   The bundle says non-int types must raise `TypeError`, including integral floats like `3.0`. The module uses a single `isinstance(n, int)` check after the bool guard, which rejects every non-`int` type (floats, strings, etc.) in one shot. It does not attempt to accept anything "close" to an int (e.g., objects implementing `__index__`). The bundle is silent on whether such duck-typed values should be accepted; the module takes the strictest reading.

6. **Ordering of validations** — *Bundle: Intent FIB-3*  
   FIB-3 lists negative-index → `ValueError` and non-int → `TypeError` as separate invariants but does not specify which check runs first when both could apply (impossible for a real int, but relevant if a custom type were to satisfy one check yet fail the other). The module checks type first (`bool`, then `int`), then value (`n < 0`). This ordering is an implementation choice.

7. **Return value for `fibonacci(1)`** — *Bundle: Intent FIB-1*  
   FIB-1 states `fibonacci(1) == 1`. The module's loop runs once when `n = 1`, setting `(a, b) = (1, 0 + 1)`, and returns `a` which is `1`. This is correct but non-obvious from the code structure alone; a reader must trace through. No ambiguity in the bundle here—just noting that the implementation relies on this being consistent with the invariant.

8. **Import path / package name** — *Bundle: Architecture ("this unit may import: nothing inside the package")*  
   The public contract example shows `from mathregen.fibonacci import fibonacci`, but the module itself has no imports (correctly). The bundle says "one module per function; the package `__init__` re-exports" — the module file does not include an `__init__.py`. This is expected (the bundle targets only this one file), but it means the module on its own cannot be tested via the import path shown in the docstring without the rest of the package scaffold.

9. **Python version pinning** — *Bundle: Architecture ("convention: Python >= 3.13")*  
   The bundle targets Python ≥ 3.13, but the module uses no feature newer than what has been available since Python 3.x (basic `isinstance`, integer arithmetic). There is no version guard or comment in the module. If a caller runs on an older interpreter it will still work; the constraint exists only in the bundle's convention section and is not enforced by code.

10. **Docstring format** — *Bundle: Architecture ("convention: Google-style docstring with a live ```{python} Examples block")*  
    The module reproduces the public contract docstring verbatim, including the `{python}` fenced example block. This is a MyST-NB / Quarto directive that requires a specific rendering pipeline to become executable. The bundle does not specify what happens if the docstring is rendered outside that pipeline (e.g., plain `pydoc`). The module makes no accommodation for either case.
