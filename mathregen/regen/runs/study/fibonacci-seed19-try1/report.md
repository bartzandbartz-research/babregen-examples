# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — open choice on algorithm**  
   The bundle lists "the algorithm (iteration or fast doubling; trial division or a sieve)" as an open choice but names no default or preference for `fibonacci`. The module chooses simple iteration with two running accumulators (`a, b`). This is O(n) additions. For very large indices (e.g. n ≈ 10⁶), fast doubling would be asymptotically faster; the bundle never states a performance floor that would force one over the other.

2. **Bundle section: Architecture — open choice on error message wording**  
   The bundle explicitly leaves "the wording of error messages" open. The module writes `"n must be an int, got {type(n).__name__!s}"` and `"n must be non-negative, got {n}"`. These strings are not tested by the durable evaluations (which only check exception types), so any wording passes; but a downstream consumer that parses or matches on message text would see no guarantee.

3. **Bundle section: Architecture — open choice on private helpers**  
   The bundle lists "private helpers and their names" as an open choice. The module defines none, inlining the loop directly into `fibonacci`. If the contract had required a specific helper (e.g., for reuse by another function), this would be a silent omission; here it is harmless because the public contract has exactly one function.

4. **Bundle section: Architecture vs. Durable evaluations — `type(x) is not int` rejects subclasses**  
   The bundle says "import nothing outside depends_on" and "`depends_on`: nothing inside the package," implying no ABC or protocol check. The module uses `type(n) is not int`, which also rejects any subclass of `int` (e.g., `IntEnum`). FIB-3's language ("an index that is not an `int`") does not clarify whether subclasses should be accepted. The evaluations do not test a subclass, so either choice passes; the module silently narrows acceptance to exactly `int`.

5. **Bundle section: Intent FIB-1 — "counted from 0" vs. Provenance indexing-conventions**  
   FIB-1 states the invariant as `fibonacci(0) == 0` and explains two conventions are in use. The Provenance section resolves this to index-from-zero. However, the *Public contract* docstring says "counted from ``fibonacci(0) == 0``" without explicitly mentioning that `fibonacci(-1)` is invalid (it only shows non-negative indices under Args). A reader who assumes 1-based indexing and passes a negative value gets a `ValueError`, but the docstring does not explain *why* negatives are rejected—it just says "not negative." The reasoning (that there is no F₋₁ in this convention) is left implicit.

6. **Bundle section: Durable evaluations — test uses `type(fibonacci(200)) is int`**  
   This test asserts the *exact* type identity, not just `isinstance`. The module returns a plain `int`, so it passes. But the bundle never explicitly states in prose that the return value must have type exactly `int` (not a subclass). If a future refactor returned an `IntSubclass`, this test would break; the contract text only says "an `int`."

7. **Bundle section: Intent FIB-3 — scope of TypeError**  
   FIB-3 lists examples of things that should raise `TypeError`: `bool`, `float` with integral value, and implicitly anything else non-int. It does not exhaustively enumerate which types are accepted vs. rejected (e.g., what about a numpy integer? a custom `__index__` object?). The module uses a strict identity check (`type(n) is not int`) that rejects everything except the exact built-in `int`. This is the narrowest possible interpretation; a more permissive contract ("accept anything with `__index__`") would also satisfy every evaluation but was never stated.

8. **Bundle section: Public contract — Examples block**  
   The docstring's example imports from `mathregen.fibonacci`, which requires the package to be installed or on the path. The bundle says "one module per function; the package `__init__` re-exports the public names," but the regeneration target is only this single file (`src/mathregen/fibonacci.py`). The import in the example will fail if the package structure isn't set up. The module reproduces the import verbatim from the contract, inheriting this dependency silently.

9. **Bundle section: Architecture — "convention: Python >= 3.13"**  
   No feature specific to 3.13 is used (the code would run on any Python ≥ 3.x). The bundle states a minimum version but provides no justification or constraint that affects this module's implementation choices. It is a silent convention with no observable effect here.

10. **Bundle section: Intent FIB-2 — "exact for every index, however large"**  
    The invariant says the result is exact "however large" the index, implying unbounded indices should work. Python integers are arbitrary precision, so iteration works in principle but takes O(n) time. For extremely large n (e.g., 10⁹), this would be impractically slow. The bundle never states a performance bound or maximum index; it only gives `fibonacci(200)` as a test value. The module's iterative approach silently assumes indices will remain in a range where O(n) is acceptable.

11. **Bundle section: Durable evaluations — negative-index tests use `-1, -2, -100`**  
    These are plain Python `int` values that happen to be negative. They test the `ValueError` path. But FIB-3 also says "An index that is not an `int` raises `TypeError`; this includes `bool`." The module checks type *before* value, so a negative `float` like `-1.0` would raise `TypeError`, not `ValueError`. This ordering (type check first) is never specified in the bundle but is the natural choice; if someone expected `fibonacci(-1.0)` to raise `ValueError` (because it's "negative"), they would be surprised.

12. **Bundle section: Architecture — "`allowed`, what `fibonacci` may import: nothing inside the package"**  
    This says no *intra-package* imports, but does not clarify whether *standard library* imports are permitted. The module imports nothing at all (no `from __future__`, no typing extensions), which is consistent with "nothing," but a future implementation might want to use `typing.Self` or similar. The silence means both interpretations pass; the module simply uses no imports.

13. **Bundle section: Public contract — docstring says "Raises TypeError: If `n` is not an ``int``, or is a ``bool``"**  
    Since `bool` *is* a subclass of `int` in Python, saying "not an int, or is a bool" is slightly contradictory unless the reader understands that the function uses identity-level type checking rather than `isinstance`. The docstring makes this explicit by naming `bool` separately, but the module's implementation (`type(n) is not int`) achieves both rejections with a single check—no separate `isinstance(n, bool)` guard. This works correctly but reveals that the docstring describes intent in terms of Python's type hierarchy while the code operates on exact type identity.
