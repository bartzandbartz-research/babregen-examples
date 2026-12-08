# Ambiguity / silence / contradiction audit of `primes.py` against the bundle

---

1. **Bundle § Architecture — "open choice: private helpers and their names"**
 The bundle declares this choice open, so any name is valid. The module introduces `_is_prime(n)` as a private trial-division helper. No constraint was violated; noted for completeness because it is a decision the bundle left to the implementer.

2. **Bundle § Architecture — "open choice: the algorithm"**
 The bundle allows any correct algorithm (trial division, sieve, etc.). The module uses simple trial division with a 6k ± 1 optimisation in `_is_prime`. This is adequate for the test suite's range but has no caching or memoisation across calls to `nth_prime`, so each call re-scans from 2.

3. **Bundle § Architecture — "open choice: the wording of error messages"**
 The bundle leaves message text free. The module uses `"n must be an int, not {type(n).__name__}"` for `TypeError` and `"Index must be at least 1"` for `ValueError`. These are reasonable but arbitrary; a different implementation could use any other wording.

4. **Bundle § Intent PRI-3 — upper-bound silence**
 The intent specifies that an index below 1 raises `ValueError`, and that non-int types raise `TypeError`. It says nothing about an *upper* bound on the index. The module imposes no upper limit, so arbitrarily large indices are accepted (and will block indefinitely for very large values). This is consistent with the bundle's silence but could surprise a caller expecting a cap.

5. **Bundle § Intent PRI-3 / test — `bool` is a subclass of `int` in Python**
 The bundle requires that `bool` raises `TypeError`, and the test confirms this for both `True` and `False`. Because `isinstance(True, int)` is `True` in Python, a naive `if not isinstance(n, int)` check would pass booleans through. The module handles this by checking `isinstance(n, bool)` *before* checking `isinstance(n, int)`, which is correct but subtle; the ordering matters and is not obvious from the bundle alone.

6. **Bundle § Intent PRI-3 / test — `float` with integral value (e.g. `3.0`) must raise `TypeError`**
 The intent text explicitly mentions this case, and a test parameterises it (`1.0`). The module's generic `isinstance(n, int)` check correctly rejects all floats, but the bundle does not discuss whether `int` subclasses other than `bool` (e.g. custom integer-like types) should also be rejected or accepted. The module uses strict `isinstance`, which accepts only actual `int` instances and their non-`bool` subclasses — a choice the bundle neither mandates nor forbids.

7. **Bundle § Intent PRI-3 / test — string `"3"` must raise `TypeError`**
 The test includes `"3"` as a non-int input. The bundle's intent text says "An index that is not an `int` raises `TypeError`", which covers this, but it does not discuss whether duck-typed objects with `__index__` or `__int__` should be accepted. The module rejects them via strict `isinstance`, which is the safest reading but narrows the interface beyond what Python's own protocol would allow (e.g. `numpy.int64`).

8. **Bundle § Architecture — "convention: one module per function"**
 This convention says each public function lives in its own module. The bundle names the file `primes.py` and it contains only `nth_prime`. However, the module also defines `_is_prime`, which is arguably a second (private) function that could deserve its own file under a strict reading of "one module per function." The bundle's convention most naturally applies to *public* functions, so this is not a violation, but the boundary is implicit.

9. **Bundle § Public contract — docstring import path `from mathregen.primes import nth_prime`**
 The Examples block in the public contract uses the fully qualified package path. This implies the package structure (`mathregen/primes.py`) and that `__init__.py` re-exports the name. The module's file is named `primes.py` at the top level (not inside a `mathregen/` directory), so the import path in the docstring example will not work unless the caller has installed the package correctly. This is a packaging concern, not a code bug, but it highlights that the bundle assumes a project layout the module file alone does not establish.

10. **Bundle § Architecture — "convention: Python >= 3.13"**
 The bundle specifies Python 3.13+, yet the module uses no features specific to any version above 3.x (no `type` statement, no pattern matching on dataclass fields, etc.). The type annotation `n: int` works in all Python 3 versions. This is not a problem but means the module could run on older Pythons despite the stated convention — the bundle's floor is not enforced by the code itself.

11. **Bundle § Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
 The invariant states that no prime is skipped, but this is a property of the *sequence*, not something the function can enforce per-call. The module satisfies it implicitly by scanning every integer from 2 upward and testing each for primality — if `_is_prime` is correct, PRI-2 holds automatically. The bundle does not discuss what happens if the caller passes an enormous `n`; the linear scan will eventually complete but may take a very long time (no early termination or upper-bound estimation via e.g. the prime number theorem).

12. **Bundle § Provenance — "integers-only" provenance entry mentions Fibonacci**
 The provenance section discusses both `fibonacci` and `nth_prime`, referencing files for each. This is a cross-cutting concern that belongs to a broader package specification. For this module alone, the relevant decision is simply: reject non-int inputs. No contradiction, but the provenance text could confuse a reader into thinking `primes.py` must also contain or import from `fibonacci.py`.

13. **Bundle § Consumers — `scripts/table.py` "prints the first values"**
 The bundle lists this consumer but gives no detail about how many values it prints or what interface it expects beyond calling `nth_prime(n)`. The module provides exactly one public function, which is sufficient for any such script, so there is no issue — but the vagueness of the consumer description means a different implementation could add extra convenience functions (e.g. `prime_table`) that this bundle neither requires nor forbids.

14. **Bundle § Architecture — "import nothing outside depends_on" and "`[project].dependencies` stays empty"**
 The module imports nothing at all, which satisfies the constraint trivially. No issue here; noted for completeness since it is a hard constraint from the bundle.
