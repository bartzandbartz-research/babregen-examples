# Ambiguities, silences and contradictions in the bundle, and the choices made in `primes.py`

---

**1. Architecture — "no floating-point arithmetic" vs. the Rosser–Schoenfeld bound**

*Bundle section:* Convention under Architecture (`arguments and results are Python ints; no floating-point arithmetic`).
*Problem:* The convention says "no floating-point arithmetic", but any upper-bound estimate for p_n that involves `ln(n)` necessarily uses a transcendental function. `math.log` returns a float, so computing the Rosser–Schoenfeld bound introduces float intermediate values. The module resolves this by treating the convention as applying to *arguments and results* (the public interface) but allowing internal float arithmetic in the private helper `_upper_bound`, then converting back to int via `int(...)`.

---

**2. Architecture — "no floating-point arithmetic" vs. `candidate**0.5` in the fallback loop**

*Bundle section:* Same convention; also PRI-2 (every result is a prime).
*Problem:* The trial-division fallback in `nth_prime` computes `int(candidate**0.5) + 1` to get the integer square root of a candidate. This uses floating-point exponentiation, which can be off by one for large perfect squares due to IEEE 754 rounding. The module accepts this risk silently rather than using `math.isqrt`, which would avoid floats entirely but was not mentioned in the bundle either.

---

**3. Architecture — "one module per function" vs. two private helpers**

*Bundle section:* Convention (`one module per function`).
*Problem:* The convention says one module per *public* function, but the bundle is silent on whether private helpers must live in separate modules or may co-locate with their caller. The module places both `_upper_bound` and `_sieve` as private functions inside `primes.py`, treating them as implementation details of `nth_prime`.

---

**4. Architecture — open choice: algorithm**

*Bundle section:* Open choices (`the algorithm (iteration or fast doubling; trial division or a sieve)`).
*Problem:* The bundle explicitly leaves the algorithm open but hints at "fast doubling" (which is relevant to Fibonacci, not primes) and "trial division or a sieve". No guidance on which approach is preferred for performance or correctness. The module chooses a Sieve of Eratosthenes with an upper-bound estimate, plus a trial-division fallback if the bound turns out to be too low.

---

**5. Architecture — open choice: private helper names**

*Bundle section:* Open choices (`private helpers and their names`).
*Problem:* The bundle does not specify what private helpers exist or how they are named. The module introduces `_upper_bound` and `_sieve`. A different regeneration could have chosen completely different decomposition (e.g., a single function, or a class-based approach).

---

**6. Architecture — open choice: error message wording**

*Bundle section:* Open choices (`the wording of error messages`).
*Problem:* The bundle does not prescribe the text of exception messages. The module uses f-strings like `"n must be an int, got bool"` and `"n must be at least 1, got {n}"`. Different regenerations could produce different (or no) messages; tests only check the exception type.

---

**7. PRI-3 — `bool` rejection mechanism is unspecified**

*Bundle section:* Intent PRI-3 (`this includes bool`).
*Problem:* The bundle requires that `bool` raises `TypeError` but does not specify *how*. Since `bool` is a subclass of `int`, `isinstance(True, int)` returns `True`. The module uses `type(n) is bool` to catch this before the general `isinstance(n, int)` check. An alternative approach would be `type(n) is not int`, which rejects all subclasses (including potential `IntSubclass` types). The choice of exact-type checking for `bool` only, and isinstance-checking for everything else, is an implicit decision.

---

**8. PRI-3 — `float` with integral value (`3.0`) rejection is implied but the boundary is unclear**

*Bundle section:* Intent PRI-3 (`a float with an integral value such as 3.0`).
*Problem:* The bundle says floats raise TypeError, including those with integral values. But what about a hypothetical numeric type that subclasses `int`? Or a numpy integer? The module's check is: reject `bool` first (via `type(n) is bool`), then accept anything where `isinstance(n, int)` is true, reject everything else. This means any subclass of `int` other than `bool` would be accepted silently. The bundle does not address this edge case.

---

**9. Architecture — "nothing inside the package" vs. the import path in the example**

*Bundle section:* Architecture (`allowed, what primes may import: nothing inside the package`) and Public contract (the docstring example uses `from mathregen.primes import nth_prime`).
*Problem:* The architecture constraint says the module may not import anything from inside the package. But the docstring example imports `mathregen.primes`, which implies the package exists and is importable. This isn't a contradiction per se (the example shows *user-facing* usage, not an internal import), but it creates a tension: the module itself cannot rely on being imported as part of a working package during development/testing without the `__init__.py` re-export existing first.

---

**10. Architecture — "Python >= 3.13" vs. type-hint syntax**

*Bundle section:* Convention (`Python >= 3.13`).
*Problem:* The bundle says Python ≥ 3.13, but doesn't specify whether to use modern type-hint syntax (e.g., `list[int]` in annotations at runtime) or the older `typing.List[int]`. The module uses `list[int]` as a return annotation on `_sieve`, which is valid in Python 3.9+. Since the target is 3.13, this is fine, but the bundle doesn't explicitly state which syntax era to use (e.g., whether to use `X | Y` union syntax, `type` statements, etc.).

---

**11. Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)" vs. implementation correctness for large n**

*Bundle section:* Intent PRI-2.
*Problem:* The invariant states a mathematical property that any correct implementation must satisfy, but doesn't specify *how far* the guarantee extends or what happens at the boundary of floating-point precision in `_upper_bound`. For very large `n`, could `math.log(n)` lose enough precision that `int(n * (ln_n + ln_ln_n))` underestimates? The module adds `+ 1` to the bound and has a fallback, but doesn't document why this is safe for all representable `n`.

---

**12. Silent — no specification of what `_upper_bound` returns for n=0 or negative values**

*Bundle section:* (Silent.)
*Problem:* The private helper `_upper_bound` has a branch for `n == 1` and `n < 6`, but the public function guards against `n < 1` before calling it. The bundle doesn't specify whether private helpers should be independently testable or whether they have their own input validation contract. The module relies on the caller (`nth_prime`) to ensure `n >= 1`.

---

**13. Silent — no specification of memory/time complexity requirements**

*Bundle section:* (Silent, except "Pace: fast".)
*Problem:* The bundle says "fast" but gives no performance target or constraint on space usage. A Sieve of Eratosthenes for a large `n` requires O(p_n) bytes of memory. For n = 10^9, the upper bound is ~2.3 × 10^10, which would need ~23 GB. The module has no guard against this. The bundle's "open choice: the algorithm" leaves room for a segmented sieve or other approach that uses less memory, but doesn't mandate one.

---

**14. Silent — the `n <= 6` hard-coded lookup table in `nth_prime`**

*Bundle section:* (Silent.)
*Problem:* The module contains a hard-coded list `[2, 3, 5, 7, 11, 13]` for indices 1–6. This is an optimization choice not specified by the bundle. It also creates a subtle inconsistency: `_upper_bound` returns `max(15, n * 4)` for `n < 6`, but this path is never reached because `nth_prime` short-circuits at `n <= 6`. The dead code in `_upper_bound` for small values is harmless but unnecessary.

---

**15. Silent — whether the fallback trial-division loop can ever be reached**

*Bundle section:* (Silent.)
*Problem:* The Rosser–Schoenfeld bound `p_n < n*(ln(n) + ln(ln(n)))` holds for all n ≥ 6, so the sieve should always produce at least `n` primes when called with that upper bound. The fallback loop in `nth_prime` (extending by trial division from `upper+1`) is therefore dead code under correct mathematics. However, due to floating-point rounding in `_upper_bound`, it might theoretically be reachable for some very large `n`. The bundle doesn't specify whether defensive fallbacks are acceptable or whether the implementation should trust its bound unconditionally.

---

**16. Silent — no upper limit on `n` is specified**

*Bundle section:* (Silent.)
*Problem:* The bundle never states a maximum supported index. For large enough `n`, `_upper_bound` could return a value that exceeds available memory when passed to `_sieve`. The module has no guard, and the bundle provides no guidance on whether such a guard is needed or what error to raise.

---

**17. Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function" vs. private helpers**

*Bundle section:* Convention (Google-style docstrings).
*Problem:* The convention says "every public function" must have a Google-style docstring, but doesn't say whether private functions should also have docstrings or type annotations. The module provides full Google-style docstrings for both private helpers (`_upper_bound`, `_sieve`), which is more than required but could be seen as over-documentation of internal API.

---

**18. Silent — the relationship between `import math` placement and "no floating-point arithmetic"**

*Bundle section:* Convention; Architecture open choices.
*Problem:* The module places `import math` inside `_upper_bound` rather than at the top of the file. This is an unusual style choice (lazy import). The bundle doesn't specify whether imports should be at the top or bottom, nor does it address whether lazy imports are acceptable for performance reasons.

---

**19. Silent — `bytearray(b"\x01") * (limit + 1)` as sieve initialization**

*Bundle section:* (Silent.)
*Problem:* The module initializes the sieve with a repeated bytearray of all-ones bytes. This is an implementation choice not specified by the bundle. An alternative would be `bytearray([1]) * (limit + 1)` or using the `bitarray` from the standard library (available in Python 3.x). The memory layout and initialization strategy are entirely at the implementer's discretion per the open algorithm choice, but could affect performance for very large sieves.

---

**20. Silent — whether `_sieve` should be a generator or return a list**

*Bundle section:* Open choices (private helpers and their names).
*Problem:* The bundle doesn't specify whether internal data structures should be lazy or eager. The module's `_sieve` returns a full `list[int]`, consuming all memory for the sieve at once. For large upper bounds this could be problematic, but the bundle gives no guidance on streaming vs. batch processing of intermediate results.
