# Ambiguity, silence, and contradiction report for `fibonacci.py`

Below is every place where the bundle was ambiguous, silent, or contradictory, together with the choice the module makes.

---

## 1. Architecture: what may be imported (contradictory labels)

- **Bundle section:** *Architecture* — the two bullet points read "`allowed`, … nothing inside the package" and "`depends_on`, … nothing inside the package".
- **Problem:** The bundle introduces `allowed` as "what `fibonacci` may import" but then says it imports nothing. At the same time, a convention bullet states "the package `__init__` re-exports the public names", which implies the function lives inside the package and its `__init__.py` will do `from .fibonacci import fibonacci`. The labels `allowed` vs. `depends_on` are not defined anywhere else in the bundle, so their semantic distinction is opaque.
- **Module's choice:** Imports nothing — no intra-package or external imports. This satisfies both readings simultaneously but leaves the ambiguity unresolved for future units that might need real dependencies.

## 2. Algorithm: open choice left to implementer (ambiguous)

- **Bundle section:** *Architecture* — "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)".
- **Problem:** The bundle explicitly leaves the algorithm unspecified. For large indices, naive iteration is O(n) additions; fast doubling achieves O(log n). No performance bound is stated, so either choice passes evaluations but they differ enormously in asymptotic cost.
- **Module's choice:** Simple iterative loop (`for _ in range(n)`), which is O(n). Correct for all tested values (up to index 200) but would be slow for very large indices where fast doubling would shine.

## 3. Private helpers and their names: open choice left blank (ambiguous)

- **Bundle section:** *Architecture* — "open choice: private helpers and their names".
- **Problem:** The bundle acknowledges that private helpers may or may not exist, but gives no guidance on when they are warranted. For a single-function module this is a vacuous open choice unless the implementer decides to decompose the algorithm.
- **Module's choice:** No private helpers; everything lives in `fibonacci()` itself.

## 4. Error message wording: open choice left blank (ambiguous)

- **Bundle section:** *Architecture* — "open choice: the wording of error messages".
- **Problem:** The bundle says nothing about what the error messages should say, only that they must be raised. Tests check exception types but not message text, so any wording passes evaluations. Downstream consumers that match on message content (e.g., `str(excinfo.value)`) would break if the wording changes between regenerations.
- **Module's choice:** `"n must be an int, got {type(n).__name__!r}"` for TypeError and `"n must be non-negative, got {n}"` for ValueError. These are reasonable but arbitrary; a different regeneration could produce completely different strings.

## 5. `bool` rejection: mechanism is silent (silent)

- **Bundle section:** *Intent FIB-3* — "An index that is not an `int` raises `TypeError`; this includes `bool`".
- **Problem:** The bundle mandates rejecting `bool` but does not specify the mechanism. Since `isinstance(True, int)` is `True`, a naive `isinstance(n, int)` check would accept booleans. The implementer must independently realize that `type()` identity checking (or an explicit exclusion) is needed.
- **Module's choice:** Uses `if type(n) is not int` rather than `isinstance`. This rejects both `bool` and any hypothetical `int` subclass, but it also rejects valid subclasses of `int` (e.g., from third-party numeric libraries), which the bundle never addresses.

## 6. Rejection strategy for non-`int` types: strict identity vs. duck-typing (ambiguous)

- **Bundle section:** *Intent FIB-3* and *Provenance integers-only* — "The functions accept an int and refuse everything else with TypeError".
- **Problem:** The bundle says "refuse everything else" but does not distinguish between `type(n) is not int` (rejects subclasses) and `not isinstance(n, int)` followed by a bool check. If Python ever gained an `int` subclass that callers legitimately use, the strict type check would break them. The bundle gives no guidance on whether subclassing should be tolerated.
- **Module's choice:** Strict identity (`type(n) is not int`). This is the simplest way to reject `bool`, but it silently also rejects all `int` subclasses — a side effect never discussed in the bundle.

## 7. Upper bound on `n`: completely silent (silent)

- **Bundle section:** *Intent* (all items), *Durable evaluations*.
- **Problem:** No intent item, evaluation, or provenance entry discusses an upper bound for `n`. The tests go up to index 200. A caller passing `fibonacci(10**9)` would cause the module to hang in a long loop with no feedback. Whether this is acceptable (Python's arbitrary-precision integers handle it eventually) or whether a guard should exist is never stated.
- **Module's choice:** No upper bound is enforced. The function will attempt to compute any non-negative `n` the caller provides, however large.

## 8. Return value for index 0: implicit (silent but unambiguous from evaluations)

- **Bundle section:** *Intent FIB-1* — "`fibonacci(0) == 0`".
- **Problem:** The invariant is stated clearly, but the implementation detail of how `n=0` falls through is not specified. An implementer could use a recursive approach where `fibonacci(0)` is a base case or an iterative one where it's the initial state. Different approaches might handle edge cases differently.
- **Module's choice:** The iterative loop runs zero times when `n=0`, returning the initial value of `a` (which is 0). This is correct but relies on the reader understanding that `range(0)` is empty.

## 9. Package `__init__.py` re-export: module is silent about its own packaging (silent)

- **Bundle section:** *Architecture* — "the package `__init__.py` re-exports the public names"; *Consumers* — "`src/mathregen/__init__.py` (code): re-exports fibonacci".
- **Problem:** The bundle says an `__init__.py` will re-export this module's public name, but provides no specification of what that file should contain or whether it already exists. The module itself cannot control this; it can only ensure its public API is stable. If the regeneration also regenerates `__init__.py`, a mismatch in import paths could break consumers.
- **Module's choice:** Nothing — the module simply defines `fibonacci` as a top-level function. It trusts that packaging will be handled elsewhere.

## 10. Docstring example: untested output (silent)

- **Bundle section:** *Public contract* and *Architecture convention* — "a live ```{python} Examples block for every public function".
- **Problem:** The docstring contains an executable code block (`print([fibonacci(n) for n in range(10)])`), but no evaluation verifies that the example actually produces correct output. If a regeneration introduced a bug that happened to pass all durable evaluations (unlikely but conceivable with off-by-one errors), the example would be the only visible artifact — and it is never asserted against.
- **Module's choice:** The module reproduces the docstring verbatim from the public contract, including the example block. The import path `from mathregen.fibonacci import fibonacci` assumes the package will be installed under that name.

## 11. Import path in docstring example assumes package layout (ambiguous)

- **Bundle section:** *Public contract* — `from mathregen.fibonacci import fibonacci`.
- **Problem:** The bundle says to write `src/mathregen/fibonacci.py`, but the import path in the example (`mathregen.fibonacci`) assumes the package is installed or on the path under that name. If a regeneration places the file elsewhere, the example breaks silently (it only runs during doc-building, not during tests).
- **Module's choice:** Uses `from mathregen.fibonacci import fibonacci` exactly as given in the contract, trusting the packaging layout to match.

## 12. Pace: "fast" — no quantitative performance target (ambiguous)

- **Bundle section:** *Purpose* — "Pace: fast (the durable evaluations … and a clean babregen check)".
- **Problem:** "Fast" is not defined quantitatively. It could mean wall-clock time for the test suite, algorithmic complexity of the function itself, or development turnaround speed. The module's O(n) iteration passes all tests but would be impractically slow for indices in the millions. No performance evaluation exists to catch this.
- **Module's choice:** Prioritizes simplicity and correctness over asymptotic performance by using a naive iterative loop.
