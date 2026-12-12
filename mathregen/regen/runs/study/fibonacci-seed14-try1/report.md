# Ambiguities, silences, and contradictions in the bundle

---

1. **Subclass acceptance — silence on `isinstance` vs exact type**

   *Bundle section:* FIB-3 / Public contract docstring (`TypeError: If n is not an int`).

   *Problem:* The tests pass only non-int types (`float`, `str`, `None`, `list`) and `bool`. They never test a subclass of `int` (e.g. a custom class inheriting from `int`). Python's own convention varies — some builtins use exact type checks, others use `isinstance`. The bundle does not say which to follow for subclasses.

   *Module choice:* Uses both guards: `type(n) is bool` catches `bool` by exact identity (since `bool` is a subclass of `int`, an `isinstance`-only check would miss it), and `not isinstance(n, int)` accepts any `int` subclass via duck-typing. This means custom `int` subclasses are accepted while `bool` is rejected.

2. **Error message wording — bundle says "open choice" but pins nothing**

   *Bundle section:* Architecture ("open choice: the wording of error messages").

   *Problem:* The bundle explicitly marks this as an open choice with no constraint. Tests only check exception types, never message content. Any string works; any absence also works.

   *Module choice:* Provides f-string messages (`f"n must be an int, got {type(n).__name__!s}"` and `f"n must be non-negative, got {n}"`). The `!s` conversion on the type name is harmless but unusual; it simply forces `str()` which is already the default.

3. **Algorithm — bundle says "open choice," module picks iteration**

   *Bundle section:* Architecture ("open choice: the algorithm (iteration or fast doubling)").

   *Problem:* The bundle offers two named algorithms and lets the implementer choose. For very large indices, fast-doubling is O(log n) multiplications; iterative addition is O(n) additions. No evaluation tests a performance threshold that would force one over the other.

   *Module choice:* Simple forward iteration (`for _ in range(n): a, b = b, a + b`). Correct for all indices Python can represent; not asymptotically faster than necessary for very large `n`.

4. **Guard order — silence on which check runs first**

   *Bundle section:* (not addressed anywhere).

   *Problem:* The bundle lists TypeError and ValueError in the docstring but never specifies the order of checks. If both conditions could apply simultaneously (they cannot here, since a negative value must already be an `int`), the observable behaviour would differ. More practically: if someone passes a non-int that is also `< 0`, which exception fires?

   *Module choice:* TypeError is checked first, then ValueError. This means a hypothetical non-int that somehow compares less than zero would raise TypeError, not ValueError. The tests never exercise this edge because they test each error condition independently with correctly-typed values.

5. **Validation strategy — silence on pre-validation vs. fail-in-place**

   *Bundle section:* (not addressed anywhere).

   *Problem:* The bundle does not say whether to validate all arguments before computing or to let Python's natural errors surface during computation. For a single-argument function this makes no observable difference, but the pattern matters for consistency across the package (e.g., `nth_prime` might take more arguments).

   *Module choice:* Validates everything up front (type check, then range check) before entering the loop. This is defensive and consistent with the docstring's explicit Raises section.

6. **Private helpers — bundle says "open choice," module uses none**

   *Bundle section:* Architecture ("open choice: private helpers and their names").

   *Problem:* The bundle allows private helpers but does not require them. For a single-loop function, helpers add no value; for fast-doubling they might (a helper for the doubling step).

   *Module choice:* No private helpers. Everything lives in `fibonacci`. This is consistent with "one module per function" and avoids adding names that are not part of the public contract.

7. **`__init__.py` re-export — convention stated, but this bundle cannot satisfy it**

   *Bundle section:* Architecture ("convention: one module per function; the package `__init__` re-exports the public names") and Consumers (`src/mathregen/__init__.py`).

   *Problem:* The convention says `__init__.py` must re-export `fibonacci`, but this bundle's scope is only `fibonacci.py`. If `__init__.py` does not exist yet or uses a different import path, the example in the docstring (`from mathregen.fibonacci import fibonacci`) would still work, but a consumer importing from `mathregen` directly could break.

   *Module choice:* The module is self-contained and importable via its full path. It makes no attempt to create or modify `__init__.py`. The docstring example imports from the full submodule path, which always works regardless of `__init__.py`.

8. **Docstring example block — silent on whether it must be executable in tests**

   *Bundle section:* Architecture convention ("live ```{python} Examples block") and Public contract (the example).

   *Problem:* The word "live" implies the example is rendered and executed by a documentation tool (e.g., Quarto, Sphinx with live-code). But no durable evaluation runs it. If the import path in the example (`from mathregen.fibonacci import fibonacci`) does not match the actual package layout at render time, the "live" block fails silently or loudly depending on the renderer.

   *Module choice:* Reproduces the docstring verbatim from the public contract, including `from mathregen.fibonacci import fibonacci`. This is the safest reproduction but ties the example to a specific package path that must exist when documentation is built.

9. **`bool` rejection rationale — intent vs. Python semantics**

   *Bundle section:* FIB-3 ("this includes `bool`") and integers-only decision ("The functions accept an int and refuse everything else with TypeError, also a bool").

   *Problem:* In Python, `bool` is a subclass of `int`; `True == 1` and `False == 0`. Every place that accepts an `int` naturally accepts a `bool` without special-casing. The bundle mandates rejecting `bool`, which means the function must add a guard that goes against Python's type hierarchy. This is unusual enough to be worth calling out: the module must actively *reject* something Python would otherwise accept silently.

   *Module choice:* Adds an explicit `type(n) is bool` check before the `isinstance` check. The error message includes the type name, so a caller sees `"n must be an int, got bool"`. This satisfies the evaluation but means `fibonacci(True)` raises TypeError even though `True` is technically an `int`.

10. **Return value for `fibonacci(0)` vs. loop structure — silence on off-by-one risk**

    *Bundle section:* FIB-1 invariant (`fibonacci(0) == 0`).

    *Problem:* The bundle specifies the sequence but not how to implement it. A naive implementation might start with `a, b = 1, 1` (the other convention) and then need a special case for `n == 0`. The module must get the starting values right so that zero iterations of the loop return `0`.

    *Module choice:* Starts with `a, b = 0, 1`. For `n = 0`, the loop body runs zero times and returns `a = 0`. For `n = 1`, one iteration gives `a = 1`. This matches FIB-1 exactly. The alternative convention (starting at `1, 1`) would require either a different loop structure or an offset adjustment; the module avoids that by choosing the OEIS-aligned starting pair.

11. **The `assert type(fibonacci(200)) is int` test — silent on whether intermediate values could be something else**

    *Bundle section:* Durable evaluations (`test_a_large_value_is_an_exact_int`).

    *Problem:* The test asserts the *type* of the return value is exactly `int`. This rules out returning a numpy integer, a SymPy Integer, or any other numeric type that merely supports arithmetic. But it also means the implementation must never accidentally introduce a non-int intermediate (e.g., via `//` on a float). The bundle does not discuss this explicitly as a constraint beyond FIB-2's prose.

    *Module choice:* All intermediates are plain Python `int` literals (`0`, `1`) and additions thereof. No other numeric type is introduced anywhere in the function body. This guarantees the return type is `int`.
