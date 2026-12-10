# Ambiguities, silences, and contradictions in the bundle

---

1. **Architecture — "allowed" vs. "depends_on"**
   *Bundle section:* Architecture (compilation target), first two bullets.
   *Problem:* Both `allowed` and `depends_on` say "nothing inside the package," which is redundant and leaves unclear whether they are meant to be different categories with different scopes or are simply restating the same constraint. The module cannot tell if importing something outside the package (e.g., from the standard library) was intended to be allowed in one category but not the other.
   *Module's choice:* Imports nothing at all, treating both constraints as a blanket prohibition on any import beyond what is already defined in the module itself.

2. **Architecture — open choice: algorithm**
   *Bundle section:* Architecture, "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)."
   *Problem:* The bundle offers two algorithms for Fibonacci (iteration vs. fast doubling) and two for a different function (trial division vs. sieve). There is no guidance on which to pick or under what conditions one is preferred. The mention of "trial division or a sieve" appears irrelevant to Fibonacci at all, suggesting the bullet was copied from a template covering multiple functions.
   *Module's choice:* Iteration with two running variables (`a`, `b`), chosen for simplicity and clarity over fast doubling's asymptotic advantage.

3. **Architecture — open choice: private helpers**
   *Bundle section:* Architecture, "open choice: private helpers and their names."
   *Problem:* The bundle invites the implementer to introduce private helpers but gives no name conventions, no examples of what such helpers might look like, and no guidance on whether they are expected or discouraged. It is unclear whether the absence of a helper would be considered a failure to satisfy an intent item.
   *Module's choice:* No private helpers; all logic lives inside `fibonacci` itself.

4. **Architecture — open choice: error message wording**
   *Bundle section:* Architecture, "open choice: the wording of error messages."
   *Problem:* The bundle declares this as an open choice but provides no style guide, examples from sibling modules, or any constraint beyond the exception type (which is pinned by FIB-3). Different regenerations will produce different message strings with no way to reconcile them.
   *Module's choice:* `TypeError` message: `"expected an int, got {type(n).__name__!r}"`. `ValueError` message: `"n must be non-negative, got {n}"`.

5. **FIB-3 — bool rejection strategy**
   *Bundle section:* Intent FIB-3; Provenance "integers-only."
   *Problem:* The bundle requires that a `bool` raises `TypeError`, but Python treats `bool` as a subclass of `int`. The idiomatic Python approach (`isinstance(n, int)`) would accept `True` and `False` without error. The module must actively reject `bool` while still accepting every other `int`. The bundle does not prescribe *how* to distinguish them — it only states the outcome.
   *Module's choice:* Uses `type(n) is not int`, which rejects any non-exact type match including `bool`, but also rejects any `int` subclass a caller might define. This is stricter than necessary for subclasses of `int` that are not `bool`.

6. **Public contract — import path in the Examples block**
   *Bundle section:* Public contract, docstring example: `from mathregen.fibonacci import fibonacci`.
   *Problem:* The bundle instructs writing the file at `src/mathregen/fibonacci.py`, but the module is not inside a package directory structure here (no `__init__.py` is shown). Whether the import path works depends on packaging configuration that the bundle assumes exists but never shows. The implementer must decide whether to reproduce the import as-is or adjust it.
   *Module's choice:* Reproduces the import path verbatim from the public contract, trusting that the package layout will be assembled correctly by external tooling.

7. **Public contract — `Raises` section says "is a bool" but not how**
   *Bundle section:* Public contract docstring: `TypeError: If n is not an int, or is a bool.`
   *Problem:* The phrase "or is a bool" reads as though `bool` is separate from `int`, which contradicts Python's type hierarchy. A reader of the docstring might expect `isinstance`-based checking that explicitly excludes `bool`, but the implementation detail (exact-type check vs. subclass-aware exclusion) is left to the implementer.
   *Module's choice:* Implements the rejection via exact type identity (`type(n) is not int`), which handles `bool` as a side effect of rejecting all non-exact types rather than through an explicit bool guard.

8. **FIB-3 — float with integral value**
   *Bundle section:* Intent FIB-3: "a float with an integral value such as 3.0" raises TypeError.
   *Problem:* The intent item calls this out explicitly, but the durable evaluation test for TypeError is parametrized over `[1.0, 2.5, "3", None, [1]]` — only `1.0` exercises a float with an integral value; the others are obviously non-int types. The bundle does not clarify whether `float` subclasses or other numeric types (e.g., `decimal.Decimal`, `fractions.Fraction`) should also be rejected.
   *Module's choice:* Rejects everything that is not exactly `int`, which covers floats, strings, None, lists, and any other type by the same mechanism — no special handling for specific "obvious" rejects.

9. **FIB-2 — exactness guarantee scope**
   *Bundle section:* Intent FIB-2: "The result is an int and is exact for every index, however large."
   *Problem:* The bundle says "however large," but the evaluation only tests `fibonacci(100)` and `fibonacci(200)`. There is no upper bound stated or tested. It is unclear whether performance at very large indices (e.g., n = 1,000,000) matters, which would favour fast doubling over naive iteration.
   *Module's choice:* Uses simple O(n) iteration with no attempt to optimize for very large indices, trusting that the evaluation suite only tests modest values.

10. **Consumers — `__init__.py` re-export**
    *Bundle section:* Consumers: "src/mathregen/__init__.py (code): re-exports fibonacci."
    *Problem:* The bundle says the consumer must keep working but does not show what `__init__.py` currently contains or whether it uses `from .fibonacci import fibonacci`, `import mathregen.fibonacci`, or some other pattern. The module implementer cannot verify compatibility without seeing the consumer.
    *Module's choice:* Defines `fibonacci` as a top-level public name in the module, matching whatever simple re-export pattern is most likely (`from .fibonacci import fibonacci`).

11. **Consumers — `scripts/table.py`**
    *Bundle section:* Consumers: "scripts/table.py (code): prints the first values."
    *Problem:* The bundle lists this as a consumer but shows no code, no expected output format, and no interface contract beyond calling `fibonacci(n)`. It is unclear whether it calls with specific indices or uses any attribute of the module.
    *Module's choice:* Exposes only the function signature from the public contract; assumes `table.py` calls `fibonacci(n)` for small non-negative `n`.

12. **Consumers — README.md**
    *Bundle section:* Consumers: "README.md (doc): states the index convention and shows fibonacci(10)."
    *Problem:* The bundle says the README must keep working but does not show its current content or what output it expects for `fibonacci(10)`. If a different indexing convention were chosen, the README would break silently.
    *Module's choice:* Follows the provenance decision (count from 0), so `fibonacci(10)` returns 55, matching the OEIS A000045 sequence shown in the evaluation tests.

13. **Durable evaluations — no test for large-index performance**
    *Bundle section:* Durable evaluations.
    *Problem:* The evaluation suite tests `fibonacci(200)` but nothing beyond that. If a future caller needs `fibonacci(1_000_000)`, the naive iteration would be too slow, and fast doubling would be needed. The bundle provides no performance bound or time-complexity requirement.
    *Module's choice:* Uses O(n) iteration; does not anticipate very large indices beyond what is tested.

14. **Durable evaluations — `type(fibonacci(200)) is int` vs. `isinstance`**
    *Bundle section:* Durable evaluation `test_a_large_value_is_an_exact_int`: `assert type(fibonacci(200)) is int`.
    *Problem:* The test uses exact type identity (`type(...) is int`) rather than `isinstance`, implying the return value must be exactly `int` and not a subclass. This is stricter than most Python conventions but is consistent with the module's own input validation approach.
    *Module's choice:* Returns plain `int` (Python integers are always exact type `int` unless explicitly subclassed), satisfying this test naturally.

15. **FIB-3 — "An index that is not an int raises TypeError" vs. Python duck typing**
    *Bundle section:* Intent FIB-3; Provenance "integers-only."
    *Problem:* The bundle's rationale says "Python accepts both wherever an int is expected unless the function refuses them," framing this as a defensive measure. But it does not address whether objects implementing `__index__` (like NumPy integers) should be accepted or rejected. The strict type check rejects them; a more permissive approach would accept anything with `__index__`.
    *Module's choice:* Rejects everything that is not exactly `int`, including potential duck-typed integer types, following the strictest reading of FIB-3.
