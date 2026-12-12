# Ambiguity, silence, and contradiction report for `primes.py`

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle explicitly leaves open whether a primality-testing helper should exist, what it should be called, or how many there should be. The module introduces `_is_prime(n)` as a single private helper implementing trial division with 6k±1 wheel factorization. This is a reasonable choice but constrains future maintainers who might expect a different decomposition (e.e., an inline loop inside `nth_prime`, or multiple helpers such as `_sqrt` and `_divisible`).

2. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle lists four possible approaches (iteration vs. fast doubling, trial division vs. sieve) without prescribing any. The module chooses naive trial division inside a linear scan of candidates in `nth_prime`. This is correct for small indices but has O(n log n / ln n · √p) time complexity and will be very slow for large `n` (e.g., `nth_prime(100000)`). The bundle gives no performance bound or maximum expected index, so the choice may be wrong if callers need large primes.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   No prescribed message text is given. The module uses `"n must be an int, not {type(n).__name__!r}"` for `TypeError` and `"n must be at least 1"` for `ValueError`. These are reasonable but could differ from what downstream consumers or documentation expect; the durable evaluations only check exception types, so any wording passes.

4. **Bundle section: Intent PRI-3 — scope of TypeError**
   The intent says "An index that is not an `int` raises `TypeError`; this includes `bool`, and a `float` with an integral value such as `3.0`." It does not clarify whether the check should be `isinstance(n, int)` (which accepts subclasses like numpy integers) or `type(n) is int` (which rejects all non-exact-int types). The module uses `isinstance`, which means a subclass of `int` (e.g., from `numpy.int64` on some platforms, or a user-defined subclass) would be silently accepted. This could cause surprises if the caller passes such a type and expects strict rejection.

5. **Bundle section: Intent PRI-3 — bool check ordering**
   The intent says `bool` must raise `TypeError`. Since `isinstance(True, int)` is `True` in Python, the module must check for `bool` before checking for `int`. The module does this correctly (two separate `if` statements), but the bundle never specifies whether a single combined check or two separate checks are preferred. The choice of two sequential checks with identical error messages means the `TypeError` message is the same for both cases (`"n must be an int, not 'bool'"`), which is fine but loses any opportunity to give a more specific message for booleans.

6. **Bundle section: Intent PRI-3 — no upper-bound check**
   The intent specifies only that indices below 1 raise `ValueError`. It says nothing about unreasonably large indices or resource limits. The module imposes no upper bound and will happily attempt to compute, e.g., `nth_prime(10**9)`, which would run for an extremely long time with the trial-division algorithm. The bundle is silent on whether a guard should exist; the module provides none.

7. **Bundle section: Architecture — "allowed" vs. "depends_on"**
   Both are listed as "nothing inside the package." This means `primes.py` must not import from any other module in `mathregen`, including sibling modules like `fibonacci`. The module imports nothing, which satisfies this constraint trivially. However, the bundle's wording is slightly confusing: normally "allowed" would be a superset of what may be imported and "depends_on" the actual dependencies; here they are identical and both empty. This could mislead someone into thinking there is a distinction that matters.

8. **Bundle section: Architecture — "one module per function"**
   The convention says one module per function, yet the bundle's architecture also allows private helpers (open choice). If `_is_prime` were extracted to its own public module, it would violate this convention; as a private helper within `primes.py`, it does not. The boundary between "one module per function" and "private helpers are allowed" is never explicitly reconciled. The module resolves this by keeping the helper in the same file with an underscore prefix.

9. **Bundle section: Public contract — docstring `Raises` section**
   The public contract shows `TypeError: If n is not an int, or is a bool.` This phrasing ("or is a bool") could be read as implying that non-bool non-int types might be handled differently (e.g., coerced). In reality, the intent PRI-3 makes clear that all non-int types should raise `TypeError`. The module's implementation is consistent with the stricter reading.

10. **Bundle section: Public contract — Examples block**
    The example shows `[nth_prime(n) for n in range(1, 11)]` but never states what the expected output is (the actual list of primes). A reader or test harness relying on the docstring alone would not know whether the function is correct without running it. The bundle prescribes this as a "live" example block (executed by the documentation toolchain), so correctness is verified at build time, but the silence about expected values makes the docstring less self-documenting.

11. **Bundle section: Durable evaluations — `test_every_result_is_prime_and_no_prime_is_skipped`**
    This test checks indices 1 through 79 and verifies no prime is skipped between consecutive results. It implicitly validates the correctness of the search but does not test very large indices where performance could become a problem, nor does it test boundary conditions like `nth_prime(0)` being tested separately (it is covered by another test). The module passes these tests with its trial-division approach, but the bundle never states a maximum index that must be supported within any time bound.

12. **Bundle section: Architecture — "Python >= 3.13"**
    The convention specifies Python ≥ 3.13, which introduces features like `type` statement and lazy annotations that could simplify or change the implementation (e.g., using `assert type(n) is int` for strict checking). The module does not use any 3.13-specific features; it would also work on earlier Python versions. This is not a problem per se, but the bundle never clarifies whether newer language features should be adopted or whether backward compatibility with older versions matters.

13. **Bundle section: Consumers — `__init__.py` re-exports**
    The bundle says `__init__.py` re-exports `nth_prime`, implying that only this name is public from the module. The underscore-prefixed `_is_prime` would not be exported, which is correct. However, if future consumers expect additional public names (e.g., a `primes_up_to(n)` function), the bundle provides no forward-looking guidance. The module exports exactly one public name, matching the contract.

14. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant is stated as a property of the function's results, but it is not enforced by any runtime check inside `nth_prime` itself—it is a mathematical consequence of correct implementation. The module relies entirely on `_is_prime` being correct to satisfy this invariant; there is no defensive assertion or cross-check. The bundle never states whether such defensive checks are expected in production code.

15. **Bundle section: Architecture — "convention: Google-style docstring"**
    The convention says Google-style docstrings for every public function, but the module has only one public function (`nth_prime`). There is no guidance on whether private helpers should also have docstrings. The module gives `_is_prime` a full Google-style docstring (Args/Returns), which is good practice but not required by the bundle. If the convention were interpreted strictly as "only public functions need docstrings," the helper's docstring would be superfluous rather than wrong.
