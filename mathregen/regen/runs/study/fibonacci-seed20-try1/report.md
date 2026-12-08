# Ambiguities, silences, and contradictions in the bundle, with the module's choices

---

**1. Architecture — open choice: algorithm**

*Bundle section:* "Architecture (compilation target)" → `open choice: the algorithm`

The bundle leaves the algorithm unspecified but implies two candidates: iteration and fast doubling. For very large indices these differ by orders of magnitude in running time. The module chooses a **simple iterative loop**, which is O(n) additions. Fast doubling would be O(log n). No test exercises performance at extreme indices, so either choice passes the durable evaluations.

---

**2. Architecture — open choice: private helpers and their names**

*Bundle section:* "Architecture (compilation target)" → `open choice: private helpers and their names`

The bundle says one module per function and leaves helper choices open. The module introduces **no private helpers**; all logic lives inside the single public `fibonacci` function. This is consistent with the architecture note that the package `__init__` re-exports only public names, but it also means there is nothing to reuse if a second Fibonacci variant (e.g., negative-index / Lucas) were ever added.

---

**3. Architecture — open choice: error-message wording**

*Bundle section:* "Architecture (compilation target)" → `open choice: the wording of error messages`

The bundle does not prescribe message strings; tests check only exception types, never text. The module writes its own messages (`"n must be an int, not {type}"`, `"n must not be negative, got {n}"`). These are fine for humans but could differ from any downstream tooling that greps for exact wording.

---

**4. FIB-3 / Architecture — `bool` rejection is a deviation from Python's type hierarchy**

*Bundle sections:* Intent FIB-3; Provenance "integers-only"; Architecture convention "arguments and results are Python ints"

FIB-3 explicitly says `bool` must raise `TypeError`, even though `bool` is a subclass of `int` in Python. The module implements this with an **early explicit check** (`isinstance(n, bool)`) before the general `isinstance(n, int)` guard. This ordering is essential: if the `int` check came first it would silently accept `True`/`False`. The bundle does not state whether a caller might subclass `bool` (impossible in practice—CPython forbids it—or of `int`), so the module's use of plain `isinstance` checks means that an `int` *subclass* (e.g., an `IntEnum`) would be accepted, which may or may not match caller expectations.

---

**5. FIB-3 — rejection of integral floats is correct but relies on Python's type system rather than a value check**

*Bundle section:* Intent FIB-3 → "a `float` with an integral value such as `3.0`"

The module rejects `3.0` because `isinstance(3.0, int)` is `False`. This works, but the bundle could be read as saying that a float whose *value* happens to be integral should also raise—a semantic check rather than a type check. If someone passed `numpy.float64(3.0)`, the module would reject it (not an `int`), which is correct per FIB-3, but only incidentally: any non-int numeric type is rejected for the same reason. The bundle does not discuss whether to distinguish "wrong type" from "right value, wrong type" in error messages; the module gives no such distinction.

---

**6. Silence — upper bound on `n` / resource exhaustion**

*Bundle section:* (nowhere)

The bundle says nothing about a maximum index. The iterative algorithm is O(n) in time and O(log n) in bit-width for intermediate values, so `fibonacci(10**9)` would take minutes to hours. There is no guard, warning, or documented limit. A caller could hang the process. The module silently accepts any non-negative `int`.

---

**7. Silence — negative-index Fibonacci (extension to negative indices)**

*Bundle section:* Intent FIB-3 says "A negative index raises `ValueError`."

The bundle does not discuss whether a mathematically valid extension exists (F(−n) = (−1)^(n+1)·F(n)) or whether the function should offer it behind a different API. The module simply raises `ValueError`, which is consistent with FIB-3 but forecloses any future caller who needs negative-index values without changing the public signature.

---

**8. Silence — thread safety and reentrancy**

*Bundle section:* "Purpose" → "The module is one public function without state."

The bundle says the function has no state, implying it is safe to call concurrently. The implementation confirms this (all local variables), but the bundle never explicitly states a thread-safety guarantee, nor does it discuss whether the function should be decorated or documented as such. The choice is implicit: the module makes no claims beyond "without state."

---

**9. Silence — return type annotation vs. runtime enforcement**

*Bundle section:* Public contract → `-> int`; FIB-2 invariant

The signature annotates the return as `int`, and FIB-2 says results are exact integers. The module does not assert or check the return value at runtime; it relies on the algorithm being integer-only by construction. This is fine for CPython but would differ under a hypothetical typed runtime that enforces annotations.

---

**10. Silence — `__all__` and re-export contract**

*Bundle section:* Architecture convention → "the package `__init__` re-exports the public names"; Consumers → "`src/mathregen/__init__.py` (code): re-exports fibonacci"

The bundle says the `__init__` re-exports, but does not specify whether this module should define `__all__`. The module defines none. Whether `from mathregen.fibonacci import *` yields just `fibonacci` or also leaks builtins is left to Python's default behaviour (everything not starting with `_`).

---

**11. Silence — the docstring example block is non-deterministic in output**

*Bundle section:* Public contract → Examples block

The example prints `[fibonacci(n) for n in range(10)]`. The bundle requires a "live" `{python}` block (QMD convention), but does not specify whether the expected output should be shown inline or computed at build time. The module reproduces exactly what the public-contract skeleton provides; no assertion is made about the rendered output.

---

**12. Possible contradiction — FIB-1 "reason" vs. provenance decision on rejected alternatives**

*Bundle sections:* Intent FIB-1 reason; Provenance "indexing-conventions" → rejected: count both from 1

FIB-1's reason says "An implementation that picks the other one is off by one index for every caller." The provenance section rejects counting from 1 because "`fibonacci(1) == fibonacci(2) == 1` leaves no place for 0." These are consistent, but FIB-1's reason could be misread as saying both conventions are equally valid and the implementer should choose; only the provenance section pins down which one. The module follows the provenance decision (count from 0), which is also what FIB-1's invariant demands (`fibonacci(0) == 0`). No actual contradiction, but a reader who sees only the intent section might be unsure whether the choice was already made.

---

**Summary of choices made by the module at each ambiguity:**

| # | Ambiguity | Module's choice |
|---|-----------|-----------------|
| 1 | Algorithm | Iterative O(n) loop |
| 2 | Private helpers | None |
| 3 | Error-message wording | Free-form f-strings; no contract on text |
| 4 | `bool` rejection ordering | Explicit early check before `int` check |
| 5 | Integral float rejection mechanism | Relies on `isinstance(…, int)` being `False` for floats |
| 6 | Upper bound on `n` | None imposed |
| 7 | Negative-index extension | Rejected with `ValueError`; no alternative path |
| 8 | Thread safety | Implicitly safe; not documented as such |
| 9 | Return-type enforcement | Annotation only; no runtime check |
| 10 | `__all__` | Not defined |
| 11 | Example block output | Left to QMD rendering; no inline assertion |
| 12 | Convention already decided? | Follows provenance decision (index from 0) |
