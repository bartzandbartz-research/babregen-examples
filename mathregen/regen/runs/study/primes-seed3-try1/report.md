# Ambiguities, silences, and contradictions in the bundle

---

1. **Bundle section: Architecture — "convention: one module per function"**

   The stated convention says *one module per function*, implying each public function lives in its own file (e.g., `primes.py` would contain only `nth_prime`). Yet the implementation contains a private helper `_is_prime`. The bundle never states whether private helpers may live inside the same module as their caller, or whether they must themselves occupy separate modules.

   **Module's choice:** Places `_is_prime` as a private function in the same `primes.py`, treating it as an internal detail rather than a "public function" that would trigger the one-module-per-function rule.

---

2. **Bundle section: Architecture — "open choice: the algorithm"**

   The bundle explicitly leaves the algorithm open but does not state any performance requirement, time bound, or asymptotic complexity constraint. The implementation uses trial division up to √n for every candidate, which is O(√n) per primality test and O(n log n / log²n) overall for `nth_prime(n)`. For large `n` this becomes very slow; a segmented sieve or other approach would be dramatically faster.

   **Module's choice:** Simple trial division with odd-only step. No performance guard is provided, so very large indices (e.g., 10⁶ or beyond) will take seconds to minutes.

---

3. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**

   The invariant states a property about consecutive outputs but says nothing about the *upper bound* of `n`. Does `nth_prime` accept arbitrarily large values? Is there an expected maximum index, or any memory/time ceiling?

   **Module's choice:** No upper bound is enforced. The function will attempt to compute any positive integer index given enough time and memory (which are unbounded in Python). Very large indices simply run very long.

---4. **Bundle section: Intent PRI-3 — bool check**

   The bundle says `bool` must raise `TypeError`, but does not specify whether the error message should differ from that for other non-int types, nor what the exact wording should be. (The architecture section says "open choice: the wording of error messages.")

   **Module's choice:** A single unified error message format (`f"n must be an int, not {type(n).__name__}"`) is used for both bool and other non-int types. The `isinstance(n, bool)` check is placed *before* the general `isinstance(n, int)` check so that bools are caught first (since `bool` is a subclass of `int`).

---

5. **Bundle section: Architecture — "convention: Google-style docstring with a live Examples block for every public function"**

   The convention says *every public function* must have an examples block, but the bundle does not say whether private helpers (like `_is_prime`) need one too. It also doesn't specify whether the `Examples` block in the contract's docstring is normative or merely illustrative — i.e., must the implementation reproduce it verbatim?

   **Module's choice:** The public function `nth_prime` carries a full Google-style docstring with an examples block matching the contract. The private helper `_is_prime` gets a minimal Google-style docstring without an examples block, since it is not "public."

---

6. **Bundle section: Architecture — "open choice: private helpers and their names"**

   No naming convention or constraint is given for private helpers beyond the leading-underscore Python convention. The bundle doesn't state whether a helper should be importable by other modules in the package (e.g., if `fibonacci.py` needed it), nor whether the module's `__all__` should suppress re-export of `_is_prime`.

   **Module's choice:** No `__all__` is defined. The underscore prefix on `_is_prime` signals privacy by convention, but nothing prevents an explicit import of it. The package `__init__.py` (mentioned in Consumers) presumably imports only `nth_prime`.

---

7. **Bundle section: Architecture — "this unit may import: nothing inside the package"**

   This is clear for imports *inside* the package, but the bundle never states whether standard-library imports are permitted. The architecture says "standard library only" under conventions, and the purpose says `[project].dependencies stays empty`, but no explicit list of allowed stdlib modules is given (e.g., could `sympy` sneak in? No — but what about `math.isqrt`?).

   **Module's choice:** No imports at all are used. The module relies solely on built-in arithmetic, which satisfies the constraint under any reading.

---

8. **Bundle section: Public contract — docstring says "Raises TypeError: If n is not an int, or is a bool"**

   The phrasing "or is a bool" is slightly ambiguous: it could mean "a bool is a special case of non-int that must also be rejected," or it could imply that bools are somehow *not* ints in this context. In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` is `True`. The bundle doesn't specify the implementation technique (check for bool first? use `type(n) is not int`?).

   **Module's choice:** Two separate checks — first `isinstance(n, bool)` then `not isinstance(n, int)` — both raising `TypeError`. This ensures bools are caught before the general int check would let them through.

---

9. **Bundle section: Durable evaluations — `test_an_index_that_is_not_an_int_raises_type_error`**

   The test parametrizes over `[1.0, 2.5, "3", None, [1]]`. This implies that *any* non-int type raises `TypeError`, but the bundle never explicitly addresses whether a subclass of `int` (e.g., a custom class inheriting from `int`) should be accepted or rejected. The test doesn't cover this case either.

   **Module's choice:** Uses `isinstance(n, int)`, which would accept any `int` subclass (other than `bool`). This is the more permissive reading; a stricter implementation could use `type(n) is not int`.

---

10. **Bundle section: Purpose — "The module is one public function without state"**

    The purpose says "one public function," but the bundle also states that the package `__init__.py` re-exports public names (plural). This implies there *could* be more than one public name in the future, or that other modules contribute. It's unclear whether the module should define `__all__` to explicitly list its public API surface.

    **Module's choice:** No `__all__` is defined. The single public function `nth_prime` is implicitly exported; consumers import it by name from `mathregen.primes`.
