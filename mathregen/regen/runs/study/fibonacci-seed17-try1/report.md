# Ambiguity, silence, and contradiction report for `fibonacci.py`

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**
 The bundle explicitly leaves open whether to use private helper functions (e.g., a recursive or iterative inner function) and what they should be named. The module chooses to have **no private helpers at all**: the entire computation lives inside `fibonacci` as a two-variable iterative loop (`a, b = 0, 1`). This is consistent with the "one module per function" convention but forecloses any future internal decomposition without breaking callers.

2. **Bundle section: Architecture — "open choice: the algorithm"**
 The bundle says the algorithm (iteration vs. fast doubling) is an open choice. The module chooses **naive iteration** (`for _ in range(n): a, b = b, a + b`). This is O(n) additions; for very large `n` (e10 000+) it will be noticeably slower than fast doubling. No performance contract in the bundle forces either choice, so this is purely free — but it should be recorded as a deliberate decision.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
 The module writes three distinct f-string messages:
 - `f"n must be an int, not a bool (got {type(n).__name__})"` for `bool`
 - `f"n must be an int, not {type(n).__name__}"` for other non-int types
 - `f"n must be non-negative, got {n}"` for negative values

 The bundle gives no specification of wording. Any re-generation could choose different strings; tests that match on message text (the durable evaluations here do not) would break. This is benign but should be noted.

4. **Bundle section: Intent FIB-3 vs. Architecture — "allowed" and "depends_on"**
 The bundle says both `allowed` and `depends_on` are empty ("nothing inside the package"). Yet it also lists a convention that "`__init__.py` re-exports the public names." The module does not import from or reference `__init__.py`, which is correct for its own file, but the relationship between "this module imports nothing" and "the package re-exports this function" is left implicit. If someone reads only the Architecture section they might wonder whether a self-import or circular guard is needed. The module simply does not import anything — no ambiguity in practice, but silence in the bundle.

5. **Bundle section: Intent FIB-3 / Provenance "integers-only" — bool rejection strategy**
 The provenance decision says the functions should refuse `bool` with `TypeError`. Because Python's `isinstance(True, int)` returns `True`, a naive `isinstance(n, int)` check would **accept** booleans. The module handles this by checking `isinstance(n, bool)` **before** checking `isinstance(n, int)`. This ordering is not stated in the bundle; it is an implementation necessity that any re-generation must discover independently. A different order (or a single combined check) could silently accept `True`/`False`.

6. **Bundle section: Intent FIB-3 — float with integral value**
 The intent says a `float` such as `3.0` raises `TypeError`. The module achieves this via the general `not isinstance(n, int)` guard (since `isinstance(3.0, int)` is `False`). The bundle never prescribes how to reject floats — only that they must be rejected. Any approach that accepts "things `int()` would accept" (e.g., calling `int(n)` first) would violate the intent. The module's choice is correct but fragile if someone later adds a coercion step.

7. **Bundle section: Public contract docstring vs. actual Raises section**
 The public-contract docstring says:
 > `TypeError`: If `n` is not an ``int``, or is a ``bool``.

 This phrasing ("is not an int, **or is a bool**") could be read as though `bool` is somehow separate from "not an int" — it is technically both, since `isinstance(True, int)` is `True`. The module's docstring copies this wording verbatim. A reader might wonder whether the two conditions are disjoint or nested. In practice the implementation treats them sequentially (bool first, then non-int), which works but makes the docstring slightly misleading about the type hierarchy.

8. **Bundle section: Architecture convention — "Python >= 3.13"**
 The module uses no Python-3.13-specific features (no `type` statement, no pattern matching on types, no `override` decorator). It is compatible with any Python ≥ 3.0 in practice. The bundle's version floor is not exercised; a re-generation targeting an older Python would produce the same code. This silence means the convention has no observable effect and could be dropped without consequence.

9. **Bundle section: Purpose — "one public function without state"**
 The module exposes exactly one callable (`fibonacci`) and uses only local variables. However, the bundle does not say whether `__all__` should be defined in the module itself or only in `__init__.py`. The module defines no `__all__`, relying entirely on the package's `__init__.py` to control what is public. This is consistent with the convention but is an implicit assumption about where `__all__` lives.

10. **Bundle section: Durable evaluations — type identity check**
 The test asserts `type(fibonacci(200)) is int`. If a subclass of `int` were ever introduced (unlikely in CPython), the iterative addition could return that subclass depending on operand types. Since both operands start as plain `int`, this never happens, but the bundle's strict identity check (`is int`) is more rigid than an `isinstance` check and would break under any exotic integer-like type. The module satisfies it by construction; no explicit choice was needed, but the test's rigidity is worth noting.

11. **Bundle section: Consumers — `scripts/table.py` and `README.md`**
 The bundle lists consumers that "must keep working" but provides no details about their interface expectations beyond "prints the first values." If `table.py` calls `fibonacci(n)` for a range of `n`, it depends on the function accepting positional `int` arguments. The module satisfies this, but the bundle never states whether keyword access (`fibonacci(n=5)`) must work — and indeed the parameter is named `n`, so it does. This is not ambiguous in practice, only silent.

12. **Bundle section: Intent FIB-1 — "for every n >= 2"**
 The invariant says `fibonacci(n) == fibonacci(n - 1) + fibonacci(n - 2)` for every `n ≥ 2`. The module satisfies this by construction (the iterative loop maintains the recurrence), but there is no explicit assertion or runtime check. If a caller somehow passes a very large `n` and memory runs out, the function will raise `MemoryError`, not a domain-specific exception. The bundle is silent on error handling for resource exhaustion at extreme indices; the module does nothing special.
