# Ambiguity / silence / contradiction register for `fibonacci.py`

1. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle explicitly leaves iteration vs. fast doubling open. The module chooses simple iterative accumulation (`for _ in range(n): a, b = b, a + b`). This is O(n) additions; for very large `n` (e.g. n > 10⁶) it would be slow compared to fast doubling, but the bundle gives no performance requirement beyond "fast pace" for regeneration, so simplicity wins.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The module chooses *no* private helper at all; everything lives in one function body. This is consistent with "one module per function" but means there is no reusable low-level primitive for a future `fibonacci_mod` or similar.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle does not prescribe message text. The module uses `"n must be an int, got {type(n).__name__}"` for both `TypeError` branches and `"n must be non-negative, got {n}"` for `ValueError`. These are invented; any other wording would also satisfy the contract.

4. **Bundle section: FIB-3 / Provenance "integers-only" — `bool` rejection**
   The bundle says bools must raise `TypeError`, but does not say whether a subclass of `int` (e.g. an `IntEnum`) should be accepted or rejected. The module uses `isinstance(n, int)` for the non-bool check, which *accepts* `int` subclasses; only the exact-type `bool` is excluded by the separate guard. This means `IntEnum(3)` would silently pass as a valid index.

5. **Bundle section: FIB-3 — two-step type-check order**
   The bundle does not prescribe whether to check for `bool` before or after checking for `int`. Since `isinstance(True, int)` is `True`, the module must check `bool` first; if it checked `int` first, every bool would pass. This ordering constraint is implicit in FIB-3 but nowhere stated as a design note. The module gets it right by checking `isinstance(n, bool)` before `not isinstance(n, int)`.

6. **Bundle section: Public contract — docstring vs. implementation duplication**
   The bundle supplies the full public-contract docstring (including the Examples block). The module copies it verbatim. There is no ambiguity per se, but it means any drift between a regenerated docstring and the canonical one would be invisible unless a linter compares them.

7. **Bundle section: Durable evaluations — `type(fibonacci(200)) is int`**
   The test asserts identity with `int`, not `isinstance`. This forbids returning an `IntSubclass` even accidentally (e.g. via a library that returns `numpy.int64`). The bundle does not discuss this distinction, but the module's pure-Python integer arithmetic naturally satisfies it.

8. **Bundle section: Architecture — "convention: Python >= 3.13"**
   No feature from 3.13 (e.g. `type` statement, lazy annotations) is used or mentioned. The bundle does not clarify whether the convention merely means a minimum runtime or that specific 3.12+/3.13+ idioms should be adopted. The module uses nothing beyond what has been stable since Python 3.0 (tuple unpacking in `for` loops, f-strings).

9. **Bundle section: Architecture — "convention: one module per function; the package __init__ re-exports the public names"**
   The bundle states this convention but does not provide or constrain the content of `__init__.py`. The module under discussion (`fibonacci.py`) cannot verify that the re-export exists. If it doesn't, every consumer breaks silently at import time.

10. **Bundle section: Consumers — `scripts/table.py`**
    Listed as a consumer but its interface expectation (does it call `fibonacci(n)` positionally? keyword?) is not specified beyond what the signature implies. The module exposes exactly one positional parameter named `n`, matching the contract; any caller using `fibonacci(n=...)` also works.

11. **Bundle section: FIB-2 — "exact for every index, however large"**
    Python integers are unbounded, so this is trivially satisfied by iterative addition. However, the bundle does not discuss whether a performance guard (e.g. rejecting absurd indices to avoid denial-of-service) should exist. The module imposes no upper bound on `n`; calling `fibonacci(10**9)` would run for minutes or hours.

12. **Bundle section: FIB-3 — negative index and the sequence's extension to negative indices**
    Mathematically, Fibonacci numbers extend to negative indices via `F(-n) = (-1)^n · F(n)`. The bundle does not mention this; it simply says "a negative index raises ValueError." The module raises `ValueError` as required. If a future caller wants the extended sequence, they must write a separate function.

13. **Bundle section: Architecture — "import nothing outside depends_on" / "depends_on stays empty"**
    The bundle is unambiguous here: zero imports of any kind (not even `__future__`). The module indeed imports nothing. This is straightforward but worth noting because it constrains the implementation to built-in operations only (no `functools`, no `sys`).

14. **Bundle section: FIB-3 — float with integral value (`3.0`)**
    The bundle explicitly calls out that a float like `3.0` must raise `TypeError`. The module's `not isinstance(n, int)` check catches this correctly. However, the bundle is silent on whether a `decimal.Decimal(3)` or a `fractions.Fraction(3, 1)` should also be rejected — they would be caught by the same `isinstance` check, but only because they are not subclasses of `int`.

15. **Bundle section: Public contract — Examples block**
    The example prints `[fibonacci(n) for n in range(10)]`, which produces a list of 10 values starting at index 0. This is illustrative but the bundle does not specify whether the example must be *run* during doc-generation (the triple-backtick `{python}` syntax suggests Quartod / mkknit-style live execution). The module simply provides the code; whether it executes depends on external tooling.
