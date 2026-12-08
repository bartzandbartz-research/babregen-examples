# Ambiguities, silences and contradictions in the bundle

---

**1. Architecture — open choice: algorithm**

The bundle lists "the algorithm (iteration or fast doubling; trial division or a sieve)" as an open choice but names no default or criterion for deciding it. The module chooses **iterative addition**, which is O(n) additions of big integers and the simplest correct approach, but will be slow for very large indices compared to fast doubling.

---

**2. Architecture — convention "one module per function"**

The bundle states the convention that each public function lives in its own module, yet `fibonacci.py` defines exactly one function. This is consistent but raises a latent question: if a second Fibonacci variant were ever added (e.g., Lucas numbers), would it go into this module or a new one? The bundle does not say.

The module keeps the convention literally: one public function, one module.

---

**3. Architecture — "the package `__init__` re-exports the public names"**

The bundle says the `__init__.py` re-exports public names, but the bundle never specifies *which* names are public or what mechanism to use (`from .fibonacci import fibonacci`, `__all__`, etc.). The module file itself does not control this; it is an obligation on a different file that the generator would also have to write.

The module exports exactly one name: `fibonacci`.

---

**4. Intent FIB-3 vs. Architecture — open choice: error message wording**

FIB-3 specifies *which* exception types are raised for which inputs but never prescribes the message text. The bundle explicitly marks "the wording of error messages" as an open choice, yet no guideline (Google style? project convention?) is given either.

The module chooses f-string messages that name the offending type and value:
- `TypeError`: `"n must be an int, not {type(n).__name__!r}"`
- `ValueError`: `"n must be non-negative, got {n}"`

---

**5. Intent FIB-3 — silent on error *ordering***

The bundle requires that a negative integer raises `ValueError` and that a non-int (including `bool`) raises `TypeError`, but it never specifies which check fires first when both conditions could theoretically apply. In practice, a value is either an int or not, so the checks are mutually exclusive; however, if Python's type system were extended (e.g., a negative integer-like object from a custom class), ordering would matter.

The module checks `isinstance(n, bool)` first, then `isinstance(n, int)`, then `n < 0`. This means a `bool` is caught before the general int check, and both type checks precede the value check.

---

**6. Intent FIB-3 — silent on subclasses of `int`**

The bundle says "an index that is not an `int` raises `TypeError`; this includes `bool`." It explicitly calls out `bool` (a subclass of `int`) but is silent about other hypothetical or user-defined subclasses of `int`. The module uses `isinstance(n, int)`, which accepts any subclass of `int` except that `bool` is rejected by the prior check.

The module's choice: accept all `int` instances and reject all non-`int` instances, with a special case for `bool`. Subclasses other than `bool` pass through silently.

---

**7. Public contract / Intent — silent on negative-index Fibonacci convention (F(−1), F(−2), …)**

The well-known extension of the Fibonacci sequence to negative indices satisfies F(−n) = (−1)^(n+1) · F(n). The bundle only says "a negative index raises `ValueError`" but does not state whether this is a deliberate mathematical choice or merely a simplification. A caller who needs the extended sequence gets no service and no hint about why.

The module raises `ValueError` for all negative indices, matching the tests exactly.

---

**8. Architecture — "Python >= 3.13" convention vs. absence of runtime guard**

The bundle states a project-wide convention of Python ≥ 3.13 but does not require any runtime version check (e.g., `sys.version_info`). The module contains no such guard, which is consistent with the convention being enforced externally (by build tooling or CI). However, if someone runs this on Python < 3.10, nothing fails until a syntax-level feature is used — and none are used here, so it would actually work on much older versions too.

The module adds no runtime version check; it relies on external enforcement.

---

**9. Architecture — "standard library only" constraint vs. absence of imports**

The bundle says the module may import nothing inside the package and that project dependencies stay empty. The module indeed imports nothing at all, which satisfies every reading of this constraint. However, the bundle never states whether importing from the standard library (e.g., `functools`, `sys`) is allowed or merely unnecessary; it could matter if a future implementation chose fast doubling with memoisation.

The module imports nothing — not even from the standard library.

---

**10. Intent FIB-2 — silent on upper bound of n**

FIB-2 promises exactness "for every index, however large" and tests up to 200, but no maximum is stated or enforced. The iterative algorithm has O(n) time complexity with big-integer addition; for very large `n` (e.g., 10^7) the caller would wait a long time. The bundle never mentions performance expectations or an upper bound.

The module accepts any non-negative integer without restriction and computes in O(n) additions.

---

**11. Intent FIB-3 — silent on `float` with integral value (`3.0`) at runtime vs. tests**

FIB-3 explicitly names "a `float` with an integral value such as `3.0`" as something that must raise `TypeError`. The test file does include `1.0` and `2.5` in its parametrize list, but the docstring's `Raises` section says only "If `n` is not an `int`, or is a `bool`." A reader of the docstring alone might not realise that `3.0` (which looks like an integer) is also rejected. The bundle does not ask for this clarification in the docstring, and the module's docstring matches the contract verbatim without adding emphasis on this case.

The module rejects all non-`int` values via a single `isinstance(n, int)` check, which covers floats naturally but is not called out more prominently than any other type in the error message.

---

**12. Architecture — open choice: private helpers and their names**

The bundle lists this as an open choice. The module chooses **no private helpers**; all logic lives inside `fibonacci` itself. This is the minimal approach but means that if a second function needed the same iteration, it would either duplicate code or introduce a helper later.

---

**13. Consumers — silent on whether `fibonacci` should be importable from `mathregen` directly**

The Consumers section says `__init__.py` re-exports `fibonacci`, but the bundle does not specify the re-export mechanism (star import, named import, `__all__`). The module file is agnostic; however, if `__init__.py` uses `from .fibonacci import fibonacci` vs. `from .fibonacci import *`, and no `__all__` is defined in this module, the set of re-exported names could differ.

The module defines no `__all__`; it relies on the consumer (`__init__.py`) to know which name to pick up.
