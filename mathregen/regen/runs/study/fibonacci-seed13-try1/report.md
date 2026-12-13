# Ambiguities, silences and contradictions in the bundle — choices made by `fibonacci.py`

---

1. **Bundle §Architecture / open choice: "the algorithm"**
   The bundle declares the algorithm an *open choice* ("iteration or fast doubling") but simultaneously fixes a pace of "fast". These pull in opposite directions: iteration is trivially correct and fast for moderate indices; fast doubling is asymptotically superior for very large indices. The module **chose simple iterative computation** — a two-variable loop that accumulates `a, b` over `range(n)`. This satisfies the correctness invariant (FIB-1) with minimal code and no risk of an off-by-one in a divide-and-conquer scheme.

2. **Bundle §Architecture / open choice: "the wording of error messages"**
   The bundle leaves message text to the implementer but provides no template or style guide beyond Google-style docstrings. The module chose f-strings that name the offending type (`type(n).__name__`) for `TypeError` and echo the bad value for `ValueError`. This is a reasonable convention but not one the bundle mandates; an alternative implementation could use different wording, and tests would still pass because they check only the exception *class*.

3. **Bundle §FIB-3: "An index that is not an int raises TypeError; this includes bool"**
   In Python `bool` is a subclass of `int`, so `isinstance(True, int)` returns `True`. The bundle states this must raise `TypeError` but does not prescribe the *order* in which the two type checks should appear. If a single check (`if not isinstance(n, int)`) were used first, `bool` would pass through silently. The module **checks for `bool` before checking for plain `int`**, which is the only way to make both tests pass without further machinery (e.g., `type(n) is not int`).

4. **Bundle §FIB-3: rejection of `float` with integral value such as `3.0`**
   The bundle says floats must raise `TypeError`, but Python does not distinguish "integral float" from other floats at the type level — both are just `float`. The module uses a blanket `isinstance(n, int)` check that rejects *all* non-int types uniformly (including `float`). This is correct per FIB-3 but means there is no attempt to be more lenient with `3.0`; the bundle's wording could have been read as implying floats should be accepted when integral, then contradicted itself.

5. **Bundle §Architecture: "allowed" vs. "depends_on"**
   Both sections say "nothing inside the package", but they are listed separately under different headings ("`allowed`, what `fibonacci` may import" and "`depends_on`, what this unit may import"). It is unclear whether these are redundant or represent two distinct constraints (e.g., intra-package vs. inter-package). The module **imports nothing at all**, which trivially satisfies either reading.

6. **Bundle §Public contract: `Raises` section says "If n is not an int, or is a bool"**
   Since `bool` *is* an `int` in Python's type hierarchy, saying "not an int, or is a bool" is technically contradictory — a `bool` satisfies the first clause. The module resolves this by treating them as two separate conditions checked independently (items 3 above), but the docstring wording mirrors the bundle's slightly confused formulation without calling attention to the subclass relationship.

7. **Bundle §FIB-1: "for every n >= 2"**
   The recurrence `fibonacci(n) == fibonacci(n-1) + fibonacci(n-2)` is stated for `n >= 2`. No upper bound on `n` is given, and no performance requirement beyond "fast" pace. The iterative algorithm is O(n) additions; for very large `n` (e.g., millions) this could be slow, but the bundle never specifies a maximum index or a time budget. The module makes **no attempt to optimise for huge indices** because none was requested.

8. **Bundle §Architecture: "convention: Python >= 3.13"**
   No feature specific to 3.13 is used (no `type` statement, no pattern-matching extension, etc.). The bundle sets a floor but the module does not exercise it. This is not an ambiguity per se, but a silence about *why* 3.13 is required — perhaps for typing syntax or for a future evaluation harness that isn't shown here.

9. **Bundle §Durable evaluations: test uses `type(fibonacci(200)) is int`**
   The test asserts the result's type is exactly `int`, not merely an instance of it (which would also accept subclasses). This is a stricter check than what FIB-2 states ("The result is an `int`"). The module satisfies this because Python's built-in integer arithmetic returns exact `int` objects, but the bundle never explicitly says "not a subclass of int" — that constraint only emerges from reading the test.

10. **Bundle §Architecture: "open choice: private helpers and their names"**
    The bundle lists private helpers as an open choice, implying there might be some (e.g., a helper for type checking). The module has **no private helpers** — all logic is inline in `fibonacci`. This is valid but the bundle's inclusion of this open choice hints that the author anticipated some factoring need (perhaps shared between `fibonacci` and `nth_prime`) that was not resolved here.

11. **Bundle §FIB-3 vs. §Durable evaluations: negative index raises `ValueError`, non-int raises `TypeError`**
    The bundle never specifies what happens when a *negative* value of an unexpected type is passed (e.g., `-1.0`). Should it raise `TypeError` or `ValueError`? The module checks type first, so `-1.0` would get a `TypeError`, which seems correct but was never explicitly stated in the bundle's ordering requirement.

12. **Bundle §Consumers: "`src/mathregen/__init__.py` (code): re-exports fibonacci"**
    The module file itself contains no `__all__` declaration and does not control what is re-exported by the package init. The bundle says the convention is "one module per function; the package `__init__` re-exports the public names" but never specifies whether that means an explicit `__all__` in this module or just a wildcard/attribute import elsewhere. The module relies entirely on the consumer to decide what to re-export, which is correct but silent about its own export surface.
