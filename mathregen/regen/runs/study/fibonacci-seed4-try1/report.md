# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Architecture — "nothing inside the package" for imports**

   The bundle says `allowed` is "nothing inside the package" and `depends_on` is also "nothing inside the package." This phrasing literally means no intra-package imports are allowed, but it does not clarify whether *all* standard-library imports are also forbidden. A reader could infer that the function may use, say, `functools.lru_cache`, while another reader would see "nothing" as a blanket ban on any import at all. The module imports nothing — it is self-contained with only built-in types and operators.

2. **Architecture — open choice: algorithm**

   The bundle lists the algorithm (iteration vs. fast doubling) as an *open choice*. The module chooses simple iteration via a `for` loop that accumulates two values (`a, b`). This is O(n) additions but avoids any recursion-depth or bit-manipulation complexity.

3. **Architecture — open choice: private helpers**

   The bundle says "private helpers and their names" are an open choice. The module defines none; everything lives in the single `fibonacci` function body.

4. **Architecture — open choice: error-message wording**

   The bundle explicitly marks the wording of error messages as an open choice, yet every evaluation only checks that the correct *exception class* is raised (`pytest.raises(ValueError)`, `pytest.raises(TypeError)`), never the message text. The module's choices are `"n must be an int, got {type(n).__name__!r}"` for TypeError and `"n must be non-negative, got {n}"` for ValueError — neither is constrained by any test or contract beyond the exception type.

5. **FIB-3 vs. durable evaluations — `bool` rejection**

   FIB-3 says a `bool` raises `TypeError`. The evaluation `test_a_bool_index_raises_type_error` confirms this. However, in Python `isinstance(True, int)` is `True`, so the naive type guard `if not isinstance(n, int): raise TypeError` would *not* reject booleans. The module uses `type(n) is not int`, which rejects `bool` (because `type(True)` is `bool`, not `int`). This is a design decision the bundle forces but does not call out explicitly — it only says "this includes `bool`" in prose, never specifying the guard mechanism.

6. **FIB-3 vs. durable evaluations — strict type check rejects subclasses**

   The same `type(n) is not int` guard also rejects any hypothetical subclass of `int`. The bundle does not discuss whether `enum.IntEnum` members or other `int` subclasses should be accepted or rejected. The module's choice (reject everything whose exact type is not `int`) follows the strictest reading of FIB-3 but could surprise a caller passing an `IntEnum`.

7. **FIB-2 — "exact for every index, however large"**

   The invariant says the result is exact for *every* index, however large. In practice Python's arbitrary-precision integers are limited by available memory, so there is no true upper bound. The module makes no attempt to cap or warn about very large indices; it relies entirely on Python's unbounded `int`. This is consistent with the bundle but worth noting as an implicit assumption that the caller's machine has enough RAM for arbitrarily large Fibonacci numbers.

8. **Public contract — type annotation vs. runtime rejection**

   The signature annotates `n: int`, which in a type-checker context accepts `bool` (since `bool` is a subclass of `int`). The function then rejects `bool` at runtime. This creates a tension between the static type and the dynamic behaviour that the bundle does not address. The module follows both — it keeps the annotation as given but enforces the stricter check at runtime.

9. **Public contract — Examples block import path**

   The docstring's example uses `from mathregen.fibonacci import fibonacci`, which assumes the package is installed and importable under that name. The bundle does not specify whether the module should be importable as `mathregen.fibonacci` or only via a relative path during development. The module reproduces the import path verbatim from the contract without any conditional or fallback logic.

10. **Consumers — `__init__.py` re-export**

    The bundle lists `src/mathregen/__init__.py` as a consumer that "re-exports fibonacci," but the regeneration task only covers `fibonacci.py`. The module makes no attempt to create or modify `__init__.py`; it assumes an external process handles this. This is consistent with the "one module per function" convention, but the dependency on an unshown file is a silent coupling.

11. **Consumers — `scripts/table.py` and `README.md`**

    The bundle lists these as consumers that must keep working, yet neither file's content is shown or constrained by any evaluation. The module provides no guarantees beyond the public function signature; if either consumer relies on a specific return type identity (`type(fibonacci(0)) is int`) or exception message text, those assumptions are not verified here.

12. **Durable evaluations — `test_a_large_value_is_an_exact_int` checks `type(...) is int`**

    The evaluation asserts `type(fibonacci(200)) is int`, which means the function must return a value whose *exact* type is `int`, not a subclass. The module's loop produces plain Python `int` values naturally, so this is satisfied, but the constraint is easy to violate if someone were to introduce a custom integer-like type or use `numpy.int64`.

13. **Pace: "fast"**

    The bundle says "Pace: fast," which could be interpreted as an instruction to optimise (e.g., use fast doubling for O(log n) additions). The module chooses the simplest correct algorithm (linear iteration), prioritising clarity over performance. This is a judgement call not forced by any evaluation, since no timing test exists in the durable evaluations.

14. **Convention — "Python >= 3.13"**

    The bundle states Python >= 3.13 as the target version but does not use any feature specific to that version (no `type` statement from PEP 695, no pattern matching beyond what existed earlier, etc.). The module uses only features available since long before 3.13. This is harmless but means the bundle's version constraint is untested and possibly superfluous for this unit alone.
