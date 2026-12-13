# Ambiguity / silence / contradiction report for `fibonacci.py`

---

1. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle explicitly leaves the algorithm unspecified (iteration vs. fast doubling). The module chooses a simple iterative loop (`for _ in range(n): a, b = b, a + b`). This is correct and exact for all indices Python can represent, but it is O(n) additions; for very large `n` (millions), a fast-doubling algorithm would be asymptotically faster. The bundle gives no performance target beyond "fast" pace, so this choice is safe but not optimal for extreme inputs.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The module defines no private helpers; the entire computation lives in `fibonacci`. This is a valid choice given that there is only one public function and no obvious need to decompose, but it means any future companion function (e.g., a Lucas sequence variant) would have nothing reusable.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle leaves error message text open. The module raises `TypeError(f"Index must be an int, got {type(n).__name__}.")` and `ValueError(f"Index must be non-negative, got {n}.")`. These are reasonable but arbitrary; any other wording would also satisfy the contract.

4. **Bundle section: Architecture — "allowed" vs. "depends_on"**
   The bundle lists both `allowed` (what `fibonacci` may import) and `depends_on` (what this unit may import), each set to "nothing inside the package." These are semantically distinct concepts (the first might refer to intra-package imports for the function itself; the second to external dependencies of the whole unit). The module treats them identically: it imports nothing at all. If they were meant to differ, the distinction is lost.

5. **Bundle section: Intent FIB-3 / Durable evaluations — `bool` handling and Python's `isinstance` hierarchy**
   FIB-3 says a `bool` raises `TypeError`, and an evaluation test confirms this. Because `isinstance(True, int)` is `True` in Python, the module must check for `bool` *before* checking for `int`. The module does this correctly (two separate `if` statements with `bool` first). However, the bundle never explains *why* two checks are needed or warns about the subclass relationship; a naive implementer could write only `isinstance(n, int)` and silently accept booleans.

6. **Bundle section: Intent FIB-3 — "a `float` with an integral value such as `3.0`"**
   The intent text mentions floats explicitly. The module handles this implicitly via the general `not isinstance(n, int)` check—no special float logic exists. This is correct but means that a hypothetical subclass of `int` (e.g., from a numeric library) would also be accepted, which the bundle neither forbids nor encourages.

7. **Bundle section: Public contract — type annotation vs. runtime validation**
   The signature annotates `n: int`, yet the function raises `TypeError` at runtime for non-int inputs including booleans. Python's type annotations are not enforced at runtime; the module adds explicit runtime checks. This is consistent with FIB-3 but creates a subtle documentation tension: the annotation promises `int`, while the docstring and body enforce something stricter (not-a-bool, not-float-with-integral-value).

8. **Bundle section: Purpose — "one public function without state"**
   The module defines exactly one public name (`fibonacci`) and uses no module-level mutable state. This is unambiguous but worth noting: the implementation relies on local variables only, satisfying the "without state" requirement trivially.

9. **Bundle section: Intent FIB-2 — exactness for every index**
   The intent says results are exact for every index, however large. Python's arbitrary-precision integers make this true automatically when using integer addition. The module exploits this with no upper-bound check on `n`. If a caller passes an astronomically large `n`, the function will eventually exhaust memory or time, but that is not a correctness issue—only a resource one.

10. **Bundle section: Durable evaluations — test for `fibonacci(200)`**
    The evaluation hard-codes `fibonacci(200) == 280571172992510140037611932413038677189525`. This is a very specific expected value that the module must reproduce exactly. The iterative approach satisfies this trivially, but an alternative algorithm (e.g., matrix exponentiation or fast doubling) would also need to match it bit-for-bit.

11. **Bundle section: Consumers — `__init__.py` re-exports**
    The bundle states that `src/mathregen/__init__.py` re-exports the public names, but the module file itself contains no `__all__`. Whether the package's `__init__.py` uses `from .fibonacci import fibonacci` or relies on some other mechanism is not the module's concern, but the absence of `__all__` in this module means a future `from mathregen.fibonacci import *` would export only `fibonacci` (the sole non-underscore name), which happens to be correct by accident rather than by explicit declaration.

12. **Bundle section: Convention — "Google-style docstring with a live ```{python} Examples block"**
    The module includes an Examples block that imports from `mathregen.fibonacci`. This is a forward reference: the example will only execute correctly once the package is installed and importable under that name. During development or testing in isolation, this could fail if the package structure isn't set up yet.

13. **Bundle section: Convention — "Python >= 3.13"**
    The module uses no syntax or features specific to Python 3.13 (no `type` statement, no pattern matching extensions, etc.). It would run on any Python 3.x version that supports type annotations (3.5+). This is not a problem per se, but the bundle's convention implies access to 3.13-specific features or guarantees that go unused here.

14. **Bundle section: Intent FIB-1 — "reason" mentions two conventions**
    The reason text explains why an implementation might pick the wrong indexing. This is meta-commentary rather than a specification requirement; it doesn't affect the module's behavior but could confuse someone reading both the bundle and the code, wondering if there are alternative behaviors to implement or configure.

15. **Bundle section: Architecture — "convention: one module per function"**
    The convention states one module per function, implying that each public function gets its own file. The module follows this (it contains only `fibonacci`). However, the bundle also mentions `nth_prime` in passing (in the provenance and consumers sections), suggesting a sibling module exists or will exist. The architecture of how these are composed is not specified here.
