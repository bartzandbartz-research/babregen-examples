# Ambiguity / silence / contradiction report for `primes.py`

---

1. **Architecture – "no floating-point arithmetic" vs. the sieve bound**
   The bundle says *"arguments and results are Python ints; no floating-point arithmetic."* Yet computing an upper bound for the Sieve of Eratosthenes from the prime number theorem requires logarithms, which in Python are inherently float operations (`math.log`). The module resolves this by using `math.log` to compute a rough upper bound but then immediately converting back to an `int` with `int(...)`. All *prime-finding* arithmetic (the sieve itself, trial division) uses only integers. The convention is honoured in spirit — no result depends on floating-point precision — but the module does use float arithmetic internally as a stepping stone.

2. **Architecture – open choice: algorithm**
   The bundle leaves the algorithm entirely open ("iteration or fast doubling; trial division or a sieve"). The module chooses two private helpers: `_sieve_of_eratosthenes` for bulk enumeration and `_is_prime` for single-value testing. Notably, `_is_prime` is **never called** by any other function in the module — it is dead code. This may be intentional (a public-adjacent utility or a leftover from an earlier design), but the bundle does not ask for it.

3. **Architecture – open choice: private helpers and their names**
   The bundle says this is an open choice. The module introduces `_sieve_of_eratosthenes` and `_is_prime`. Neither name appears in any contract, test, or consumer specification. This is within the stated freedom but worth noting that one of them (`_is_prime`) serves no purpose at runtime.

4. **Architecture – "one module per function"**
   The convention says *"one module per function"*, implying a single public function per file. The module complies: `primes.py` exports exactly one public name, `nth_prime`. However, it contains two private helpers in the same file rather than in separate private modules. Whether "one module per function" means literally one *public* function or strictly one *function of any kind* is ambiguous; the module takes the natural reading (one public API surface).

5. **PRI-3 / Architecture – bool rejection mechanism**
   The bundle requires that `bool` raises `TypeError`. In Python, `isinstance(True, int)` is `True`, so a naive `isinstance(n, int)` check would accept booleans. The module uses `type(n) is not int`, which rejects `bool` (since `type(True)` is `bool`, not `int`) but also rejects any **subclass of `int`** — for example, an `IntEnum` or a custom integer-like class. The bundle does not say whether subclasses should be accepted; the strict identity check may be over-restrictive for callers who pass a valid integer subclass.

6. **Bundle silence – upper bound on n / practical range**
   No intent item states how large `n` must get to work correctly or efficiently. The module computes a sieve limit using the formula $p_n < n(\ln n + \ln\ln n)$, which involves floats and will lose precision for very large `n`. The bundle's "no floating-point arithmetic" convention conflicts with this approach at extreme scales, but no test exercises that regime.

7. **Bundle silence – error message wording**
   Listed as an open choice in the architecture section. The module produces:
   - `TypeError`: `"nth_prime() argument must be an int, not 'bool'"` (the type name is interpolated).
   - `ValueError`: `"nth_prime() index must be at least 1"`.
   These are reasonable but arbitrary; no contract constrains them.

8. **Bundle silence – return value for the Examples block**
   The public contract's docstring shows an example that prints a list comprehension but does not show the expected output line (the comment `# [2, 3, 5, ...]` is absent from the contract). The module adds this comment in its own docstring. This is cosmetic but represents information the module invented rather than received.

9. **Bundle silence – behaviour for n = 1 through 5 vs. large n**
   The sieve-bound formula $n(\ln n + \ln\ln n)$ requires $\ln\ln n > 0$, i.e., $n > e$. For small `n` (1–5) the module hard-codes `limit = 15`. The bundle does not specify this threshold or any special-case handling for small indices; the module chose it to avoid a domain error from `math.log(math.log(1))`.

10. **Bundle silence – memory / time complexity expectations**
    The bundle says "Pace: fast" but gives no performance budget (no maximum `n`, no wall-clock constraint). The sieve approach is O(n log log n) in time and O(n) in memory for the bound, which is efficient for moderate indices but would fail for very large ones. No alternative strategy (segmented sieve, incremental prime generation) is mandated or discussed.

11. **Bundle silence – thread safety / statelessness**
    The bundle says "The module is one public function without state." The module complies: `nth_prime` has no globals, no caches, no mutable default arguments. This is not ambiguous but is a positive confirmation that the implementation honours the stated architecture.

12. **Bundle silence – `_is_prime` purpose**
    The helper `_is_prime` implements 6k±1 trial division correctly, but nothing in the bundle's intent items, tests, or consumers requires a standalone primality test. It appears to be dead code — either an artefact of the generator considering multiple strategies or a speculative addition. The bundle neither asks for nor forbids extra private helpers beyond what is needed.

13. **Bundle silence – `import math` placement**
    The module imports `math` inside the function body (conditionally, only when `n >= 6`). This avoids a top-level import but means the first call with `n < 6` never triggers it. The bundle says "this unit may import: nothing inside the package" — standard library imports are implicitly allowed by the convention line ("standard library only"), but the lazy-import style is an implementation choice not dictated by the bundle.

14. **Bundle silence – sieve initialisation idiom**
    The module uses `bytearray([1]) * (limit + 1)` to create a byte array of all-ones. This works correctly (`[1]` is coerced to a length-1 bytearray, then multiplied). An alternative idiom like `bytearray(b'\x01') * (limit + 1)` or `bytearray(limit + 1)` followed by explicit setting would also work. The bundle does not constrain this; it is purely a stylistic choice.
