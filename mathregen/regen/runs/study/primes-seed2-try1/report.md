# Ambiguities, silences, and contradictions in the regeneration bundle for `mathregen.primes`

---

1. **Bundle section: Architecture — "no floating-point arithmetic" vs. algorithm choice.**
   The convention says *"arguments and results are Python ints; no floating-point arithmetic"*, yet the algorithm is left as an open choice. A sieve of Eratosthenes needs a numeric upper bound for the sieve array, and any formula producing that bound (e.g., $p_n < n(\ln n + \ln\ln n)$) requires computing $\ln$, which returns a `float`. The module resolves this by using `math.log(n)` to size the sieve array when $n > 6$, treating the resulting float as an internal implementation detail that never reaches the return value. This is a pragmatic reading of "no floating-point arithmetic" as meaning *no floating point in results or in the mathematical computation path*, not as a prohibition on any use of `float` anywhere in the function body.

2. **Bundle section: Architecture — open choice: algorithm.**
   The bundle says *"open choice: the algorithm (iteration or fast doubling; trial division or a sieve)"*. The module chooses a segmented-style Sieve of Eratosthenes with a single flat `bytearray`. No other candidate was considered in the code.

3. **Bundle section: Architecture — open choice: private helpers and their names.**
   The bundle leaves this open. The module defines no private helpers; all logic lives inside `nth_prime` itself. This is consistent with the convention "one module per function" but means there are zero reusable internal building blocks for future modules that might need primality testing.

4. **Bundle section: Architecture — open choice: error message wording.**
   The bundle says this is an open choice. The module uses f-strings like `"n must be an int, not {type(n).__name__}"` and `"n must be at least 1, got {n}"`. No specification constrains these strings; tests only check the exception *type*, not the message text.

5. **Bundle section: Intent PRI-3 — `bool` rejection vs. Python's type hierarchy.**
   The intent says *"An index that is not an int raises TypeError; this includes bool"*. In Python, `isinstance(True, int)` returns `True`, so a naive `isinstance(n, int)` check would accept booleans. The module handles this by checking `isinstance(n, bool)` *before* the general `isinstance(n, int)` check, raising `TypeError` for both cases with identical message text. The two checks are separate `if` statements rather than a single combined condition; the first catches `bool`, the second catches everything else that is not an `int`.

6. **Bundle section: Intent PRI-3 — `float` rejection.**
   The intent explicitly says *"a float with an integral value such as 3.0"* must raise `TypeError`. The module's `isinstance(n, int)` check naturally rejects all non-int types including floats. No special handling is needed beyond the general type guard; the bundle could have been clearer that a single `not isinstance(n, int)` suffices for both bool and float rejection (given the bool pre-check).

7. **Bundle section: Intent PRI-3 — silent on upper-bound index.**
   The intent says nothing about an upper limit on `n`. There is no mention of what should happen for extremely large indices (e.g., $10^{12}$). The module silently imposes a practical ceiling determined by the sieve bound formula; if the formula underestimates, it raises `ValueError("sieve bound too small")` — an error type and message that appear nowhere in the bundle's specification.

8. **Bundle section: Intent PRI-3 — silent on whether `n` can be a subclass of `int`.**
   Python allows subclasses of `int` (e.g., `enum.IntEnum`). The module uses `isinstance(n, int)` which would accept such values. The bundle does not specify whether strict type checking (`type(n) is int`) or duck-type-friendly isinstance checks are intended for the non-bool case.

9. **Bundle section: Architecture — "convention: one module per function".**
   This convention implies each public function gets its own file, yet no rationale is given for why a single module might later grow more functions (e.g., `is_prime`, `prime_count`). The module's docstring says simply `"""Prime numbers."""` and contains exactly one function. If the bundle intended to allow future expansion within this module, it should have said so; as written, the convention seems to prohibit it.

10. **Bundle section: Architecture — "the package \_\_init\_\_ re-exports the public names" but nothing is imported here.**
    The module imports only `math` (conditionally) and defines one function. There is no `__all__` declaration. The bundle says the convention is that `\_\_init\_\_.py` re-exports, but does not specify whether this module should declare its own public API via `__all__`. The module omits it, relying on the parent package to control visibility.

11. **Bundle section: Durable evaluations — test coverage gap for very large `n`.**
    The tests check up to `nth_prime(1000) == 7919`. There is no test that would catch a sieve-bound formula that is too small for moderate-to-large $n$ values beyond what the tests exercise. The module's bound formula `int(n * (ln_n + ln_ln_n)) + 2` is mathematically justified for $n \geq 6$, but the bundle provides no evaluation to validate it at scale.

12. **Bundle section: Architecture — "Python >= 3.13" vs. compatibility.**
    The convention says Python ≥ 3.13, but the module uses only features available since Python 3.x (f-strings, `bytearray`, slice assignment). Nothing in the code actually requires 3.13+. The bundle does not explain *why* 3.13 is the floor; if it's for other modules in the package, that constraint leaks here without justification.

13. **Bundle section: Architecture — "depends_on" says nothing inside the package.**
    This is stated twice (as `allowed` and as `depends_on`) with identical content: *"nothing inside the package"*. The duplication suggests either a copy-paste error in the bundle or an intentional emphasis. The module imports only `math` from the standard library, consistent with this constraint, but the redundancy is unexplained.

14. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)" as a correctness guarantee.**
    This invariant describes a property of the *sequence*, not of any single call. The module cannot enforce this within one invocation; it relies on the sieve being large enough to find all primes up to the $n$-th one. The bundle frames it as an "invariant" at the function level, but it is really a system-level property that only manifests when multiple calls are compared.

15. **Bundle section: Silent — no specification of time or space complexity.**
    The bundle says *"Pace: fast"* and references durable evaluations, but gives no Big-O requirement. A trial-division implementation would pass all the listed tests (which go up to $n = 1000$) yet be impractical for large indices. The module chooses a sieve with an $O(n \log \log n)$ upper-bound estimate, which is efficient, but the bundle does not require this; it only requires correctness on small inputs.

16. **Bundle section: Silent — no specification of thread safety or reentrancy.**
    The module uses only local variables and no global state, making it inherently thread-safe. The bundle says *"The module is one public function without state"* but does not explicitly require thread safety; the absence of shared mutable state is incidental to the algorithm choice rather than a stated requirement.

17. **Bundle section: Silent — `import math` placement.**
    The module places `import math` inside the `else` branch (when $n > 6$), making it a lazy import that only executes for large inputs. This is unusual style; most Python code places imports at the top of the file or function. The bundle says nothing about import style, so this choice is entirely undocumented and could surprise readers.

18. **Bundle section: Silent — the `raise ValueError("sieve bound too small")` fallback.**
    If the sieve array happens to be too small (the formula underestimates for some $n$), the function raises a `ValueError` with this message. This error condition is not specified anywhere in the bundle's Raises section of the public contract. A caller would see an undocumented exception type and message. In practice, the formula should never underestimate for $n \geq 6$, but no proof or test guarantees it for all possible inputs.

19. **Bundle section: Silent — the special-case threshold `n <= 6`.**
    The module hard-codes a cutoff at $n = 6$ where it switches from a fixed limit of 15 to the logarithmic formula. No justification is given in the bundle for this specific number. The choice appears to be that $\ln(\ln(n))$ is undefined or negative for small $n$ (e.g., $n = 1$ gives $\ln(1) = 0$, and $\ln(0)$ is undefined), so a hand-picked bound avoids the issue. But the bundle does not state this reasoning, and the module's comment only says "Small n get a safe hand-picked bound."

20. **Bundle section: Public contract docstring — `Raises` section mentions TypeError for bool but not ValueError for bool.**
    The contract says *"TypeError: If n is not an int, or is a bool"* and *"ValueError: If n is smaller than 1"*. This implies that `nth_prime(0)` raises `ValueError` and `nth_prime(True)` raises `TypeError`, even though `True == 1` would be a valid index if booleans were accepted as ints. The module enforces this by checking bool before the value check, so `False` (which equals 0) raises `TypeError` rather than `ValueError`. The bundle's tests confirm both `(True, False)` raise `TypeError`, but one could argue `False` should raise `ValueError` since its integer value is below 1. The module's choice to always reject bools with `TypeError` regardless of their numeric value is consistent with the tests but involves a priority decision not explicitly stated in the bundle.

21. **Bundle section: Silent — no mention of `__all__`, type stubs, or `py.typed`.**
    The convention says "Google-style docstring" and the contract provides a typed signature (`n: int -> int`), but the bundle does not specify whether inline type annotations should use `from __future__ import annotations`, whether a `py.typed` marker is needed, or whether `__all__` should be defined. The module omits all of these.
