# Ambiguities, silences, and contradictions in the bundle

---

1. **Bundle: Architecture — "open choice: the algorithm"**
   The bundle explicitly leaves the algorithm as an open choice ("iteration or fast doubling"). It gives no guidance on which to prefer, nor any performance target beyond "Pace: fast."
   **Module's choice:** Simple iterative O(n) addition. No fast-doubling or matrix method is used.

---

2. **Bundle: Architecture — "open choice: private helpers and their names"**
   The bundle leaves it open whether the module should define any private helpers (e.g., a generator, a memoised wrapper).
   **Module's choice:** No private helpers; all logic lives inside `fibonacci`.

---

3. **Bundle: Architecture — "open choice: the wording of error messages"**
   The bundle does not prescribe what the `TypeError` or `ValueError` messages should say.
   **Module's choice:** Descriptive f-strings that name the expected type, the actual type (or value), and whether it is a `bool`. Example: `"Index must be an int, not a bool; got True."`.

---

4. **Bundle: FIB-3 vs. Durable evaluations — order of guard checks**
   The bundle does not specify whether a negative *boolean* (e.g., hypothetically) should raise `TypeError` or `ValueError`, nor the general ordering of type-check before value-check for other edge cases. In practice, every `bool` is either `True` (1) or `False` (0), both non-negative, so this never bites — but the bundle is silent on the *principle*.
   **Module's choice:** Type checks (`bool`, then general type) are performed before the value check (`n < 0`). This ensures that a hypothetical negative bool would get `TypeError`, which is the more specific diagnostic.

---

5. **Bundle: FIB-3 — "An index that is not an int raises TypeError; this includes bool, and a float with an integral value such as 3.0."**
   The intent item mentions only three examples of non-int inputs (`bool`, `float`). It does not state whether *any* subclass of `int` (e.g., a custom class inheriting from `int`) should be accepted or rejected. Python's `isinstance(n, int)` would accept such subclasses; `type(n) is not int` would reject them.
   **Module's choice:** Uses `isinstance`, so `int` *subclasses* are silently accepted. The module does not enforce exact type identity.

---

6. **Bundle: Public contract (docstring) — no upper bound on n**
   Neither the docstring, FIB-2, nor any intent item states a maximum index or warns about performance for very large `n`. A caller could pass `fibonacci(10**9)` and hang indefinitely with an O(n) loop. The bundle is silent on whether an upper bound should be enforced or documented.
   **Module's choice:** No upper-bound check; the function accepts any non-negative `int` without limit.

---

7. **Bundle: Architecture — "convention: Python >= 3.13, standard library only"**
   The bundle states a minimum Python version but does not use it to justify any particular syntax or feature choice (e.g., pattern matching, `type` statement, etc.). It is unclear whether the module should *require* 3.13 at runtime (via a guard) or merely target it as the development environment.
   **Module's choice:** No runtime version check; the code uses only syntax available in much earlier Python versions (basic `isinstance`, f-strings, tuple unpacking).

---

8. **Bundle: Architecture — "one module per function"**
   This convention is stated but not enforced or explained beyond a single sentence. It is unclear whether it means "exactly one public callable per file" or "group related functions into files by topic." For this unit the distinction does not matter because there is only one function, but the principle is ambiguous for future units (e.g., `primes.py` might have several).
   **Module's choice:** Follows the convention literally: one public function (`fibonacci`) in one module.

---

9. **Bundle: Public contract — no mention of negative-index Fibonacci extension**
   The bundle does not discuss whether a caller *might* want `fibonacci(-1)` to return `1` (the standard extension via F(−n) = (−1)^(n+1) F(n)). It only says "A negative index raises ValueError." A reader could wonder if this is a deliberate rejection of the extension or simply an oversight.
   **Module's choice:** Negative indices unconditionally raise `ValueError`; no extended-sequence convention is offered.

---

10. **Bundle: Durable evaluations — `type(fibonacci(200)) is int`**
    The test uses `is` comparison for type identity, which would fail if the function returned an `int` subclass (e.g., via a custom metaclass or library). The bundle does not discuss whether this strictness is intentional.
    **Module's choice:** Returns a plain `int`; no subclassing occurs in the implementation, so the test passes.

---

11. **Bundle: Consumers — `scripts/table.py` "prints the first values"**
    The consumer description says it prints the first values but does not specify how many, whether it calls `fibonacci` directly or iterates, or what format is expected. This ambiguity could affect a regeneration if the script's expectations (e.g., number of rows) were encoded elsewhere.
    **Module's choice:** Not addressed in this module; the function simply provides correct values for any non-negative index.

---

12. **Bundle: Architecture — "the package `__init__` re-exports the public names"**
    The bundle states that `__init__.py` re-exports `fibonacci`, but does not specify whether it should also define `__all__`. The module itself has no `__all__`, leaving it ambiguous whether the package's namespace is fully controlled or open.
    **Module's choice:** No `__all__` in this file; defers to whatever `__init__.py` does (outside scope).
