# Ambiguities, silences, and contradictions in the bundle

---

1. **Architecture — "one module per function" vs. `__init__.py` re-export**
   *Bundle section:* Architecture conventions.
   *Problem:* The convention says "one module per function," but also that "`__init__.py` re-exports the public names." With only one function in this unit, there is no ambiguity about which names to re-export here, so the module itself does nothing wrong; however, the convention implies a package structure whose `__init__.py` content is never shown. The module cannot know whether `__init__.py` uses `from .fibonacci import fibonacci` or `import mathregen.fibonacci`.
   *Module's choice:* Exports only the function itself at module level; leaves `__init__.py` to whoever writes it.

2. **Architecture — "the algorithm (iteration or fast doubling)" left as an open choice**
   *Bundle section:* Architecture, open choices.
   *Problem:* The bundle explicitly lists iteration vs. fast-doubling as an open choice but gives no guidance on when each is preferred, no performance target for large indices, and no memory constraint. A caller of `fibonacci(1_000_000)` would have vastly different experience under the two algorithms.
   *Module's choice:* Iteration (linear loop). Simplest correct approach; O(n) time, O(1) space with big-integer addition.

3. **Architecture — "private helpers and their names" left as an open choice**
   *Bundle section:* Architecture, open choices.
   *Problem:* The bundle says private helpers are an open choice but does not say whether any are expected or what they might do (e.g., input validation, a fast-doubling helper).
   *Module's choice:* No private helpers; all logic is inline in `fibonacci`.

4. **Architecture — "the wording of error messages" left as an open choice**
   *Bundle section:* Architecture, open choices.
   *Problem:* Error message text is explicitly called out as unconstrained, yet tests only check the exception *type*, not the message. If a consumer ever matches on message content (e.g., `scripts/table.py`), there is no contract to rely on.
   *Module's choice:* Free-form f-string messages that name the offending type or value; no prefix convention beyond readability.

5. **FIB-3 / integers-only — rejection of `bool` relies on a special case before the general `isinstance` check**
   *Bundle section:* FIB-3, Provenance "integers-only."
   *Problem:* The bundle says `bool` must raise `TypeError`, but in Python `bool` is a subclass of `int`, so `isinstance(True, int)` is `True`. The bundle never specifies the implementation technique (separate check first, exclusion list, type-identity check). A naive implementation that only checks `isinstance(n, int)` would silently accept `True` and `False`.
   *Module's choice:* Checks `isinstance(n, bool)` explicitly *before* checking `isinstance(n, int)`, raising `TypeError` with a message that names "bool."

6. **FIB-3 / integers-only — rejection of integral floats like `3.0`**
   *Bundle section:* FIB-3, Provenance "integers-only."
   *Problem:* The bundle says a float with an integral value such as `3.0` must raise `TypeError`. It does not discuss whether `numpy.int64`, `decimal.Decimal`, or other numeric types that can be losslessly converted to `int` should also be rejected, nor whether the rejection is based on exact type identity (`type(n) is int`) or on a broader check (e.g., "not an instance of `numbers.Integral`").
   *Module's choice:* Uses `isinstance(n, int)` after the bool guard, which rejects all non-`int` types including `3.0`, but would also accept any hypothetical subclass of `int` other than `bool`.

7. **FIB-1 — index convention stated in two places with slightly different framing**
   *Bundle section:* FIB-1, Provenance "indexing-conventions."
   *Problem:* FIB-1 gives the invariant as `fibonacci(0) == 0` and `fibonacci(1) == 1`. The provenance record explains both conventions exist in the literature and says this function picks the OEIS convention. These are consistent but redundant; a reader might wonder whether there is an option to switch, or whether negative indices could mean "count from the end" (as Python slicing does).
   *Module's choice:* Hard-codes `fibonacci(0) == 0`; no mechanism for alternative indexing.

8. **FIB-2 — "exact for every index, however large": no upper bound on `n` specified**
   *Bundle section:* FIB-2.
   *Problem:* The invariant says the result is exact "however large" but gives no maximum index or resource limit. An iteration-based implementation will take exponential time in the number of digits for very large `n`. The bundle does not say whether a caller should expect O(n), O(log n) (fast doubling), or O(1) (closed form, rejected) performance.
   *Module's choice:* Accepts any non-negative `int` without an upper bound; uses O(n)-addition iteration with no optimisation for large indices.

9. **Public contract docstring — the example block has no visible output**
   *Bundle section:* Public contract (signatures and docstrings).
   *Problem:* The `{python}` code fence in the Examples block calls `print([fibonacci(n) for n in range(10)])` but does not show expected output. If this is rendered by a documentation tool that executes it, the output is implicit; if not, there is no way to verify correctness from the docstring alone.
   *Module's choice:* Reproduced exactly as given in the contract; relies on live execution or external tests for verification.

10. **Public contract — `Raises` section lists `TypeError` before `ValueError`; order of checks matters**
    *Bundle section:* Public contract, FIB-3.
    *Problem:* The docstring lists `TypeError` first and `ValueError` second. If a caller passes a negative `bool` (impossible in Python since `False == 0`), or if the implementation checked `n < 0` before checking type, the wrong exception could fire for a hypothetical value that is both non-int and negative. The bundle does not specify which check should take priority when multiple error conditions are violated simultaneously.
    *Module's choice:* Type checks (`bool`, then general `int`) come before the negativity check, matching the docstring order: `TypeError` takes precedence over `ValueError`.

11. **Consumers — `scripts/table.py` and `README.md` referenced but not provided**
    *Bundle section:* Consumers.
    *Problem:* The bundle lists `scripts/table.py` (prints first values) and `README.md` (states index convention, shows `fibonacci(10)`) as consumers that must keep working, but neither file is included. The module cannot verify what indices or formatting those consumers expect, nor whether they import from `mathregen.fibonacci` directly or through `__init__.py`.
    *Module's choice:* Exports the function under its canonical name with the canonical signature; trusts that consumers will use the documented public API.

12. **Architecture — "Python >= 3.13" stated but no feature used**
    *Bundle section:* Architecture conventions.
    *Problem:* The bundle pins Python ≥ 3.13, which enables features like `type` statement (PEP 695), lazy annotations, and improved error messages. It is unclear whether the implementation should exploit any of these or merely tolerate them. For example, a `type` alias for the parameter type, or `@override`, could appear but would tie the module to 3.13+.
    *Module's choice:* Uses no 3.13-specific syntax; the code is compatible with earlier Python 3 versions that support type annotations (≥ 3.9).

13. **Architecture — "standard library only" and "`[project].dependencies` stays empty"**
    *Bundle section:* Architecture conventions.
    *Problem:* The bundle says no imports outside `depends_on`, and the architecture notes say nothing inside the package may be imported, but there is no explicit list of allowed standard-library modules (there are none needed here, but the silence could matter for future functions in the same package). For this module specifically it is moot since only builtins are used.
    *Module's choice:* Imports nothing; uses only Python built-in operations (`isinstance`, `range`, integer arithmetic).

14. **FIB-3 — "a `float` with an integral value such as `3.0`" singled out, but what about `complex(3, 0)`?**
    *Bundle section:* FIB-3.
    *Problem:* The intent explicitly names floats and bools as things to reject, but is silent on other numeric types that could be argued to represent an integer index: `complex`, `decimal.Decimal`, `fractions.Fraction`, `numpy.integer`. A caller might reasonably expect all "integer-valued" inputs to be accepted or all non-`int` inputs to be rejected.
    *Module's choice:* Rejects everything that is not an `isinstance(n, int)` (after the bool guard), which covers floats but also rejects `Decimal`, `Fraction`, etc. uniformly.

15. **Provenance "integers-only" — "Python treats a bool as an int and converts between int and float in many places without a warning"**
    *Bundle section:* Provenance integers-only, driver text.
    *Problem:* The driver acknowledges Python's coercion behaviour but does not specify whether the function should use `type(n) is not int` (strict identity check, rejecting all subclasses of `int`) or an exclusion-based approach. A subclass of `int` other than `bool` (e.g., from a third-party library) would be treated differently under each strategy.
    *Module's choice:* Uses `isinstance` with a special-case for `bool`, which accepts any non-`bool` subclass of `int`.
