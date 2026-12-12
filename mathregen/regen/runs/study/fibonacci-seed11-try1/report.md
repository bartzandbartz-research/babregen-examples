# Ambiguity / silence / contradiction log for `fibonacci.py`

Each item names the bundle section, describes the gap or conflict, and records what the module does about it.

---

1. **Architecture – "allowed" vs. "depends_on"**  
   *Problem.* The bundle lists both `allowed` ("nothing inside the package") and `depends_on` ("nothing inside the package"). If they mean different things — e.g., one is transitive, one is direct; or one refers to runtime imports and the other to test-time — the module could be allowed a broader or narrower import set.  
   *Choice.* The module imports nothing at all (not even `__future__`), which satisfies both readings simultaneously.

2. **Architecture – "open choice: the algorithm"**  
   *Problem.* The bundle explicitly leaves iteration vs. fast doubling open, with no guidance on when each is preferred or whether there is a performance threshold that should tip the decision.  
   *Choice.* Simple iterative addition (`for _ in range(n): a, b = b, a + b`). Correct for every non-negative `n`, O(n) additions of big integers; fast doubling was judged unnecessary given the evaluation set (largest tested index is 200).

3. **Architecture – "open choice: private helpers and their names"**  
   *Problem.* The bundle says one module per function, yet also leaves open whether a private helper should exist (e.g., an `_iter` generator or a fast-doubling routine).  
   *Choice.* No private helpers. The entire algorithm fits in four lines inside the public function body; extracting a helper would add indirection without value.

4. **Architecture – "open choice: the wording of error messages"**  
   *Problem.* No template, style guide, or example is given for exception message text.  
   *Choice.* Messages are descriptive and include the offending value via f-string interpolation (`f"expected an int, got {type(n).__name__!r}"` / `f"Fibonacci index must be non-negative, got {n}"`).

5. **FIB-3 / "integers-only" – bool rejection strategy**  
   *Problem.* The bundle says a `bool` raises `TypeError`, but does not specify the mechanism. Python's normal `isinstance(n, int)` check returns `True` for both `True` and `False`. Two natural strategies exist: (a) test `type(n) is not int`, or (b) test `isinstance(n, bool)` first and then `isinstance(n, int)`. The choice matters if a caller subclasses `int` (e.g., an `IntEnum`).  
   *Choice.* `type(n) is not int` — an exact-type check. This rejects every non-`int` type including `bool`, but also rejects any hypothetical `int` subclass the caller might pass. The bundle's evaluations do not test subclasses, so this choice is safe for them; it trades openness to subclasses for simplicity and strictness.

6. **FIB-3 / "integers-only" – float rejection**  
   *Problem.* The intent says a `float` with an integral value such as `3.0` raises `TypeError`, but does not say whether the function should ever accept it (e.g., via `int()` coercion) or always reject it unconditionally. The "rejected" entry in provenance confirms unconditional rejection, but the wording of FIB-3 ("An index that is not an `int` raises `TypeError`") could be read as a blanket rule that already covers floats without special mention.  
   *Choice.* Floats are rejected by the same `type(n) is not int` guard; no special-case code for floats exists or is needed.

7. **FIB-3 – error message content**  
   *Problem.* The bundle says nothing about whether callers should be able to match on exception messages (e.g., via string comparison in tests). It only specifies the exception types.  
   *Choice.* Messages are human-readable and include context, but no machine-parseable contract is promised. Tests use `pytest.raises(TypeError)` / `pytest.raises(ValueError)` without checking message text.

8. **Public contract – docstring is normative or illustrative?**  
   *Problem.* The bundle provides a complete public contract including the full docstring with an example block. It is unclear whether this docstring must be reproduced verbatim (as part of the "contract") or may be reworded as long as it covers the same sections and examples.  
   *Choice.* The module reproduces the docstring exactly, treating it as normative text.

9. **Public contract – import path in example block**  
   *Problem.* The example block imports `from mathregen.fibonacci import fibonacci`. If the package layout or name changes, this path breaks silently inside a live `{python}` code block.  
   *Choice.* Reproduced verbatim from the bundle; the module trusts that the package is installed as `mathregen`.

10. **Purpose – "fast" pace vs. correctness for very large n**  
    *Problem.* The bundle says "Pace: fast," which could mean "write it quickly, optimise later" or "the algorithm must be efficient." An O(n) loop is trivially correct but becomes slow for indices in the millions (big-integer addition of thousands-of-digits numbers). Fast doubling would be O(log n) multiplications. No threshold is given.  
    *Choice.* Iterative approach chosen; it passes all evaluations and is simple. The bundle's "fast" pace likely refers to development speed, not runtime performance.

11. **Consumers – `__init__.py` re-export**  
    *Problem.* The bundle says the package `__init__` re-exports the public name, but does not specify whether it uses `from .fibonacci import fibonacci`, an `__all__`, or some other mechanism. If this module defines additional names (e.g., a private helper), they must not leak through the re-export.  
    *Choice.* The module exports exactly one public name (`fibonacci`); no `__all__` is defined, so any accidental top-level binding would be importable. This is acceptable because there are no other bindings at module level beyond the function and its docstring string literal.

12. **FIB-1 – indexing convention vs. "off by one" warning**  
    *Problem.* FIB-1 warns that picking the wrong convention shifts every value by one index. This is a risk, not an ambiguity per se, but it highlights that the bundle had to make a deliberate choice and document it; the module must not silently adopt the other convention in any code path (e.g., if someone later adds a `fibonacci_1based` variant).  
    *Choice.* The module follows the documented 0-based convention (`fibonacci(0) == 0`). No alternative entry point exists.

13. **Durable evaluations – exponential test cost**  
    *Problem.* `test_every_value_is_the_sum_of_the_two_before_it` calls `fibonacci(n)` for every `n` in `range(2, 200)`, and each call is O(n). The total work is Θ(n²) big-integer additions. This is not a contradiction but a latent performance issue that could become noticeable on slow CI hardware or if the range were increased.  
    *Choice.* No action taken by this module; it does not cache values between calls (the bundle says "without state"). The test author accepts the cost.

14. **Architecture – "one module per function" convention vs. module-level docstring**  
    *Problem.* The convention says one module per function, but the module has a module-level docstring (`"""Fibonacci numbers."""`). It is unclear whether this docstring is part of the contract or merely stylistic; if the project enforces a single-line module docstring style, any deviation would fail linting.  
    *Choice.* A one-line module docstring is provided, matching the public contract block exactly.

15. **Bundle silence – no mention of `__all__`**  
    *Problem.* The bundle never mentions whether the module should define `__all__`. Without it, `from mathregen.fibonacci import *` would export only `fibonacci` (the sole top-level name), but this is incidental rather than intentional.  
    *Choice.* No `__all__` is defined; the single public function is the only importable name anyway.
