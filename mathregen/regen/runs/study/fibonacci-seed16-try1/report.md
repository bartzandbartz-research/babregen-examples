# Ambiguities, silences and contradictions in the regeneration bundle

---

1. **Architecture — "allowed" vs. "depends_on"**
   *Bundle section:* Architecture, first two bullets.
   *Problem:* Two separate import-scope lines are given: `allowed` ("nothing inside the package") and `depends_on` ("nothing inside the package"). The purpose line says to keep every public name and signature; the convention bullet says "the package `__init__` re-exports the public names." It is unclear whether `allowed` refers to imports *from within this module* or from the `__init__.py`, and whether the two lines are redundant, contradictory, or serve different audiences.
   *Module's choice:* The module imports nothing at all — no intra-package imports, no stdlib imports. This satisfies both readings simultaneously but does not resolve which line governs what.

2. **Architecture — "open choice: the algorithm"**
   *Bundle section:* Architecture, open-choice bullet listing "iteration or fast doubling."
   *Problem:* The bundle explicitly leaves the algorithm undecided. No performance requirement beyond "fast" pace is stated; no asymptotic complexity target appears in any intent item. The durable evaluations exercise indices up to 200, both of which are trivially served by either algorithm.
   *Module's choice:* Simple iterative accumulation (`a, b = 0, 1` with a loop). This is the most readable and maintainable option but is O(n); fast doubling (O(log n)) was silently discarded without any recorded rationale.

3. **Architecture — "open choice: private helpers"**
   *Bundle section:* Architecture, open-choice bullet.
   *Problem:* The bundle says private helpers are an open choice but never constrains their names or whether they may exist at all. A future reader cannot tell whether the absence of helpers is intentional or accidental.
   *Module's choice:* No private helper exists; the entire computation lives in `fibonacci`. This is consistent with the "one module per function" convention but forecloses any shared helper that a sibling module might want to reuse.

4. **Architecture — "open choice: error messages"**
   *Bundle section:* Architecture, open-choice bullet.
   *Problem:* The wording of `TypeError` and `ValueError` messages is left open. No intent item or evaluation constrains them (the tests use bare `pytest.raises(ValueError)` / `pytest.raises(TypeError)` with no message matching). If downstream code ever parses error strings, the choice becomes a breaking change.
   *Module's choice:* The module invents its own message wording (`"expected an int, got …"` and `"index must be non-negative, got …"`). These are plausible but ungrounded; any other regeneration would likely produce different strings, creating a silent divergence between copies of the same contract.

5. **Intent FIB-3 — `bool` rejection mechanism**
   *Bundle section:* Intent FIB-3; Provenance "integers-only."
   *Problem:* The bundle states that `bool` must raise `TypeError`, but Python's type hierarchy makes `isinstance(True, int)` return `True`. Neither the intent nor the provenance specifies whether to use `type(n) is not int`, `isinstance` with an explicit `bool` guard, or some other mechanism. The choice matters for subclasses of `int` (e.g., `enum.IntEnum`).
   *Module's choice:* Uses `type(n) is not int`, which rejects every non-exact-type value including `bool`, but also silently rejects any legitimate `int` subclass that a caller might pass (e.g., a numpy integer, an enum member). The bundle never says whether subclasses should be accepted.

6. **Public contract docstring vs. intent — `TypeError` wording**
   *Bundle section:* Public contract (signatures and docstrings); Intent FIB-3.
   *Problem:* The public-contract docstring says `"If n is not an int, or is a bool."` This phrasing implies that "is not an int" already excludes `bool`, making the second clause redundant — or it implies that `bool` is somehow *not* an `int`, which contradicts Python's type model. The intent item FIB-3 is clearer: it simply lists `bool` as a value to reject.
   *Module's choice:* The module copies the docstring verbatim from the public contract, preserving the slightly confusing double specification without resolving it.

7. **Durable evaluations — no test for `int` subclass acceptance**
   *Bundle section:* Durable evaluations; Intent FIB-3.
   *Problem:* The tests check that non-int types (`float`, `str`, `None`, `list`) and `bool` raise `TypeError`. No test checks whether a custom `int` subclass (e.g., `enum.IntEnum`, or a hypothetical `class MyInt(int): pass`) should be accepted. The bundle's intent says "an index that is not an `int` raises `TypeError`," which could mean either exact type or `isinstance`.
   *Module's choice:* By using `type(n) is not int`, the module rejects all subclasses. This is stricter than most Python APIs (which use `isinstance`) but matches a literal reading of "is not an `int`."

8. **Architecture — convention "one module per function; package `__init__` re-exports"**
   *Bundle section:* Architecture, third convention bullet; Consumers section.
   *Problem:* The bundle says the package `__init__.py` re-exports public names and lists it as a consumer that must keep working, but gives no detail about how (star import? explicit list?) or what other modules exist in the package. This module cannot verify its own compatibility with `__init__.py`.
   *Module's choice:* The module simply defines one public name (`fibonacci`) and assumes the `__init__.py` exists elsewhere and will handle re-export. No attempt is made to validate this assumption.

9. **Consumers — `scripts/table.py`**
   *Bundle section:* Consumers, third bullet.
   *Problem:* The bundle lists a consumer script that "prints the first values" but provides no specification of how many values it prints, what format it uses, or whether it imports from `mathregen.fibonacci` directly or through `__init__`. This is entirely opaque to this module.
   *Module's choice:* Nothing — the module is unaware of this consumer beyond the fact that its public signature must not change.

10. **Consumers — `README.md` "shows fibonacci(10)"**
    *Bundle section:* Consumers, third bullet.
    *Problem:* The README is said to state the index convention and show `fibonacci(10)`, but no expected value is given in the bundle for that call. A reader of this module alone cannot verify whether the README's example will be correct after regeneration.
    *Module's choice:* The module produces `fibonacci(10) == 55` (the zero-indexed convention). This matches FIB-1 and the evaluations but is not cross-checked against any concrete value stated in the bundle for this specific call site.

11. **FIB-1 — scope of the recurrence invariant**
    *Bundle section:* Intent FIB-1.
    *Problem:* The invariant states `fibonacci(n) == fibonacci(n - 1) + fibonacci(n - 2)` "for every n >= 2." It does not say whether this should hold for arbitrarily large `n` or only within the range tested by the evaluations (up to 199). For very large indices, an incorrect algorithm could still pass all tests.
    *Module's choice:* The iterative approach is correct for all non-negative integers in principle (Python ints are unbounded), but no performance guard exists for extremely large `n`.

12. **FIB-2 — "exact for every index, however large"**
    *Bundle section:* Intent FIB-2; Provenance "integers-only."
    *Problem:* The invariant says the result is exact "however large," but no upper bound on `n` is specified, and no evaluation tests beyond 200. An O(n) iterative algorithm will eventually become impractically slow for very large indices (e.g., n = 10^7), while fast doubling would handle them much faster. The bundle's "open choice" of algorithm leaves this performance cliff unaddressed.
    *Module's choice:* Linear iteration is used with no guard or warning for large `n`. The module is correct but potentially slow; the bundle never states whether speed at scale matters.

13. **Purpose — "fast pace"**
    *Bundle section:* Purpose, second paragraph.
    *Problem:* "Fast" is described as a development-pace indicator ("the durable evaluations … and a clean babregen check"), not a runtime-performance requirement. It is ambiguous whether it also implies the algorithm should be computationally fast (e.g., O(log n) via fast doubling). The word appears only once and could be misread.
    *Module's choice:* Interpreted as development pace, not algorithmic complexity. The module uses the simplest correct approach rather than the most efficient one.
