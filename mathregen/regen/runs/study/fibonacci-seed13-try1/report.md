# Ambiguities, silences, and contradictions in the bundle

---

1. **Bundle: "Architecture" — open choice on algorithm**
   The bundle explicitly marks the algorithm as an open choice ("iteration or fast doubling; trial division or a sieve"). No criterion is given for choosing between them (e.g., asymptotic complexity, memory, code clarity).
   *Module's choice:* Simple iterative loop (`for _ in range(n)`), which is O(n) time and O(1) space. Fast doubling was not used despite being listed as an option.

2. **Bundle: "Architecture" — open choice on private helpers**
   The bundle says private helpers are an open choice but does not say whether any should exist or what they would be called. The constraint "one module per function; the package `__init__` re-exports the public names" suggests no helpers, but this is never stated explicitly.
   *Module's choice:* No private helpers at all; the single public function contains all logic inline.

3. **Bundle: "Architecture" — open choice on error message wording**
   The bundle says error messages are an open choice but gives no template or style guide for them (e.g., should they include the offending value? the type name? a suggestion?).
   *Module's choice:* Error messages follow a consistent pattern: `TypeError` includes the type name (`f"n must be an int, not {type(n).__name__}"`); `ValueError` includes both the constraint and the actual value (`f"n must be non-negative, got {n}"`).

4. **Bundle: FIB-3 vs. "Public contract" docstring — bool rejection is redundant in Python**
   In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` returns `True`. A naive implementation using only `isinstance(n, int)` would accept booleans silently. The bundle mentions this in FIB-3 and the docstring but never explains *why* an explicit check is needed or that it must precede the general `int` check.
   *Module's choice:* Checks `isinstance(n, bool)` first (before the general `isinstance(n, int)` check), raising `TypeError` with a message that names the type as `"bool"`. The two checks produce identical-looking messages but are separate branches.

5. **Bundle: "Architecture" — "convention: arguments and results are Python ints; no floating-point arithmetic"**
   This is stated as a convention but does not clarify whether `numpy.int64` or other integer-like types (e.g., custom `__index__` implementations) should be accepted or rejected. The bundle's intent items only discuss `bool`, `float`, and obvious non-int types.
   *Module's choice:* Uses strict `isinstance(n, int)` with no allowance for duck-typed integers. Any type that is not a direct instance of Python's built-in `int` (and is not `bool`) is rejected.

6. **Bundle: Durable evaluations — test coverage gap for non-integer types**
   The test `test_an_index_that_is_not_an_int_raises_type_error` is parametrized with `[1.0, 2.5, "3", None, [1]]`. It does not test a custom integer-like type (e.g., one implementing `__index__`). The bundle is silent on whether such types should be accepted.
   *Module's choice:* They would be rejected, since the implementation uses only `isinstance(n, int)`, which returns `False` for any non-`int` subclass.

7. **Bundle: "Architecture" — "convention: Python >= 3.13"**
   The bundle specifies a minimum Python version but never explains why 3.13 is required or what features from that version are used (or expected to be used). This makes it unclear whether the module should use any 3.13-specific features (e.g., `type` statement, pattern matching enhancements) or simply target that runtime.
   *Module's choice:* No Python-3.13-specific syntax is used; everything is compatible with much older Python versions.

8. **Bundle: "Architecture" — "this unit may import: nothing inside the package"**
   The bundle states this twice in slightly different words ("may import from: nothing inside the package" and "this unit may import: nothing inside the package"), which could be read as two distinct scopes (the function vs. the module). This is likely a formatting redundancy, but it introduces minor ambiguity about whether any module-level imports beyond `__future__` are permitted at all.
   *Module's choice:* The module imports nothing — no standard library, no `__future__`, no package-internal modules.

9. **Bundle: FIB-3 — "a float with an integral value such as 3.0"**
   The intent item explicitly calls out `float` with an integral value (e.g., `3.0`) as something that must raise `TypeError`. However, the docstring's `Raises:` section says only "If `n` is not an `int`, or is a `bool`." It does not mention floats separately. The bundle never explains whether `float('nan')`, `float('inf')`, or complex numbers with zero imaginary part should be treated differently from other non-int types.
   *Module's choice:* All non-`int`, non-`bool` values are rejected identically by the same `isinstance(n, int)` check. No special handling for any particular float value.

10. **Bundle: "Consumers" — "`scripts/table.py` prints the first values"**
    The bundle lists this as a consumer that must keep working but never specifies how many values are printed, what format is used, or whether `table.py` calls `fibonacci` in a loop up to some bound. This makes it impossible to verify from the module alone that the consumer will work correctly (e.g., if the caller tries very large indices and hits performance issues).
    *Module's choice:* The module does nothing about this; it simply exposes the function. Performance for large `n` is O(n), which could be slow but is not tested beyond n=200.

11. **Bundle: "Consumers" — "`README.md` states the index convention and shows fibonacci(10)"**
    The bundle says the README must show `fibonacci(10)` but never specifies its expected value or whether the README should also demonstrate error handling. This is a documentation obligation that the module cannot fulfill itself.
    *Module's choice:* Not addressed in the module; this is a documentation-level concern outside the function body.

12. **Bundle: "Purpose" — "The module is one public function without state"**
    The bundle says the module contains exactly one public function, but does not address whether `__all__` should be defined, whether the module docstring must match the contract's docstring verbatim, or whether any other names (e.g., a private `_fibonacci`) may exist at module level.
    *Module's choice:* No `__all__` is defined. The module-level docstring is `"Fibonacci numbers."`, matching the public contract exactly. Only one name (`fibonacci`) exists at module scope.

13. **Bundle: FIB-2 — "exact for every index, however large"**
    The invariant says the result must be exact for *every* index, but no upper bound is specified or tested beyond `fibonacci(200)`. For very large indices (e.g., n = 10⁶), the iterative approach takes O(n) additions of increasingly large integers. The bundle never states a performance requirement or maximum expected index.
    *Module's choice:* No guard against extremely large inputs; the function will compute correctly but may be slow for very large `n`.

14. **Bundle: "Public contract" — type annotation `n: int` vs. runtime rejection of bool**
    The signature annotates `n` as `int`, and in Python's type system `bool` is a subtype of `int`. A strict type checker (e.g., mypy) would consider passing `True` valid according to the annotation alone. The bundle requires runtime rejection but provides no mechanism for static analysis to catch this — there is no `@typing.no_type_check`, no custom type alias, and no note about how a type checker should flag bool arguments.
    *Module's choice:* Relies entirely on runtime checks; does nothing to help static type checkers flag the bool case.
