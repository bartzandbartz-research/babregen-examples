# Ambiguity / silence / contradiction audit of `primes.py` against the bundle

Each item names the bundle section that is at fault, describes what is wrong or missing there, and records what the module chose to do about it.

---

**1. Bundle §"Architecture — open choice: private helpers and their names"**
The bundle declares this an *open choice* but never enumerates any candidate helpers. The module invents two private functions (`_is_prime`, `_next_prime`) with underscore-prefixed names, a specific split of responsibilities (primality test vs. search), and specific signatures (`n: int -> bool`, `after: int -> int`). None of this is dictated by the bundle; it is entirely the module's own decomposition.

**2. Bundle §"Architecture — open choice: the algorithm"**
The bundle says "the algorithm (iteration or fast doubling; trial division or a sieve)" is an open choice but does not constrain *which* part of the pipeline may use which technique. The module uses **two different algorithms in the same file**: `_is_prime` uses 6k±1 trial division, while `nth_prime` uses a Sieve of Eratosthenes for its fast path and falls back to repeated calls to `_next_prime` (which itself calls `_is_prime`) when the sieve bound is insufficient. The bundle never says whether mixing algorithms across private helpers is acceptable or even expected.

**3. Bundle §"Architecture — convention: no floating-point arithmetic"**
The convention states "arguments and results are Python ints; no floating-point arithmetic." Yet `nth_prime` calls `math.log(n)` and `math.log(ln_n)`, which return floats, and computes `int(limit**0.5)` for the sieve bound, where `limit**0.5` is a float power. The module interprets the convention as applying to *public* inputs and outputs only — internal floating-point arithmetic used solely to derive an integer upper bound is permitted. This is a judgment call the bundle does not settle.

**4. Bundle §"Architecture — convention: Google-style docstring with a live Examples block for every public function"**
The module provides a docstring with an `{python}` example block only on `nth_prime`, matching the contract. But the two private helpers also carry Google-style docstrings (with `Args` / `Returns` sections) that were never required by the bundle and whose inclusion or omission is not addressed anywhere. The module chose to document them; a different regeneration might not have.

**5. Bundle §"Architecture — open choice: error message wording"**
The bundle marks error-message wording as an open choice but gives no examples, templates, or constraints (e.g., must the message include the offending value? the type name?). The module uses f-strings that embed both `type(n).__name__` and the value of `n`. Another implementation might embed only one of these, use a different format, or use a completely different style.

**6. Bundle §"Intent PRI-3 — bool rejection"**
The intent says "An index that is not an `int` raises `TypeError`; this includes `bool`." The module implements the check as:

```python
if type(n) is bool or not isinstance(n, int):
```

This rejects `bool` but accepts any subclass of `int` (e.g., a hypothetical custom integer class). The bundle does not say whether subclasses of `int` should be accepted or rejected. A stricter reading ("must be exactly `int`, nothing else") would add `type(n) is not int` to the condition, which would also reject valid `int` subclasses.

**7. Bundle §"Intent PRI-3 / Public contract — upper bound on n"**
The bundle says nothing about a maximum value of `n`. The module must choose an implementation strategy that either works for arbitrarily large `n` or silently fails. It chooses a sieve with a computed upper bound and a fallback to incremental search, but the *fallback is never reached in practice* because the bound formula (`n(ln n + ln ln n)`) is mathematically valid for n ≥ 6. The bundle does not specify whether an arbitrary-precision approach is expected or whether a practical cutoff is acceptable.

**8. Bundle §"Intent PRI-2 — no prime lies between nth_prime(n) and nth_prime(n+1)"**
This invariant implies the function must be correct for *every* index, not just tested ones. The module addresses this with two strategies (sieve fast path + incremental fallback), but the bundle never specifies what to do if the sieve bound is wrong or if `n` is so large that memory is exhausted. The module's choice: trust the upper-bound formula and include a dead-code safety net.

**9. Bundle §"Public contract — signature"**
The contract shows exactly one public function, `nth_prime`. It does not show whether private helpers are allowed to exist at module level or whether they must be nested/closures. The module chooses two module-level private functions. A different implementation might inline everything into `nth_prime` or use a class.

**10. Bundle §"Architecture — convention: one module per function; the package __init__ re-exports the public names"**
The convention says "one module per function," yet the module under discussion contains two private helper functions in addition to the single public one. The bundle does not clarify whether "one module per function" means "one *public* function per module" (allowing private helpers) or literally one top-level callable. The module reads it as the former.

**11. Bundle §"Architecture — depends_on: nothing inside the package"**
The bundle says `depends_on` is empty and nothing inside the package may be imported. The module imports `math` from the standard library, which is consistent with "standard library only." However, the bundle also says "import nothing outside `depends_on`," and `depends_on` is empty — read literally this would forbid *all* imports including stdlib. The convention line about "Python >= 3.13, standard library only" resolves this, but the two statements are in tension. The module follows the convention (stdlib allowed) over the strict reading of `depends_on`.

**12. Bundle §"Durable evaluations — test_an_index_that_is_not_an_int_raises_type_error"**
The parametrize list includes `[1]` (a list). The module's check (`type(n) is bool or not isinstance(n, int)`) will indeed raise `TypeError` for a list because lists are not `int`. But the error message says "n must be an int" which is slightly misleading when the type name is `list` — the message is technically correct but does not guide the caller toward what went wrong. The bundle gives no guidance on whether error messages should differentiate between types.

**13. Bundle §"Intent PRI-1 — nth_prime(1000) == 7919"**
The evaluation asserts `nth_prime(1000) == 7919`. The module's sieve uses an upper bound of `int(n * (ln n + ln ln n)) + 2` for n ≥ 6. For n = 1000, this yields approximately 7918 by the formula; the actual 1000th prime is 7919. The module adds `+2` to the bound as a safety margin. The bundle does not specify how much margin the upper-bound estimate needs or whether the module should use a different (perhaps tighter or looser) bound. The choice of `+2` is arbitrary and undocumented in the bundle.

**14. Bundle §"Architecture — convention: arguments and results are Python ints"**
The module's `_is_prime` accepts "a positive integer to test for primality" but has no input validation (no type check, no range check). The bundle does not say whether private helpers should validate their inputs or may assume well-typed callers. The module assumes internal consistency: `nth_prime` validates before calling helpers.

**15. Bundle §"Intent PRI-3 — n < 1 raises ValueError"**
The intent says an index "below 1" raises `ValueError`. The module checks `if n < 1`, which catches 0, -1, and all negative integers. But the check is performed *after* the type check, so a float like `0.5` would hit the `TypeError` branch first (since it's not an `int`). The bundle does not specify the order of checks; if a caller passes `False` (which equals 0 and is also below 1), should they get `TypeError` or `ValueError`? The module always raises `TypeError` for bools regardless of value, which seems correct per PRI-3 but is an ordering choice.

**16. Bundle §"Public contract — docstring Raises section"**
The contract's docstring lists `TypeError` and `ValueError` in the `Raises` section but does not specify whether other exceptions (e.g., `MemoryError`, `OverflowError`) could be raised for extreme inputs. The module silently allows such exceptions to propagate without documenting them. The bundle is silent on whether undocumented exceptions are acceptable.

**17. Bundle §"Architecture — open choice: the algorithm (iteration or fast doubling)"**
The phrase "fast doubling" appears in the open-choice list but is a technique associated with Fibonacci computation, not prime finding. Its presence here is either a copy-paste error from the `fibonacci` unit's bundle or an intentional analogy that was never elaborated. The module ignores it entirely and uses trial division + sieve.

**18. Bundle §"Durable evaluations — has_divisor helper"**
The test file defines a brute-force `has_divisor(k)` that checks all divisors from 2 to k−1. This implies the tests will be run with relatively small primes (the loop goes up to n=79 in one test). The module must therefore work correctly for at least indices 1–80 and 1, 2, 100, 1000. The bundle does not specify a minimum supported range of `n`, leaving the implementation free to choose any algorithm that handles these values.

**19. Bundle §"Intent PRI-2 — strictly increasing"**
The invariant says results increase strictly with index. This is trivially satisfied by any correct prime enumeration, but the module's sieve-based approach does not guarantee this property *structurally* — it relies on the sieve being correct. The bundle does not say whether the function should use a monotonic search strategy (like `_next_prime` chaining) that makes the invariant true by construction, or whether relying on mathematical correctness is sufficient.

**20. Bundle §"Consumers — scripts/table.py"**
The consumers section mentions `scripts/table.py` which "prints the first values." The bundle does not specify how many values, what format, or what interface `nth_prime` must support for this consumer beyond being callable with successive integers. The module has no visibility into whether very large indices will be requested by this script.
