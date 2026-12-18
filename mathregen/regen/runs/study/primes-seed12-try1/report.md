# Ambiguity, silence, and contradiction audit for `primes.py`

Below is every place where the bundle left a decision to the implementer—through ambiguity, silence, or internal tension—and what choice the generated module made.

---

1. **Bundle § Architecture – "convention: arguments and results are Python ints; no floating-point arithmetic"**
 vs. **Bundle § Architecture – "open choice: the algorithm"** combined with the natural approach of using a sieve whose upper bound requires logarithms.**

   The bundle declares that all computation must use integers only, yet any practical method for finding the *n*-th prime (e.g., an Eratosthenes sieve) needs to estimate where to stop sieving. The tightest classical bound involves `ln(n)` and `ln(ln(n))`, which are inherently floating-point operations. The bundle says "no floating-point arithmetic" but also leaves the algorithm open.

   **Module's choice:** The module uses `math.log` (a float) inside `_ln()` to compute a sieve upper bound, then truncates to `int`. It argues in the docstring that the float is used *only to size a sieve bound, never as a result*. This is a pragmatic violation of the letter of the "no floating-point arithmetic" convention; the final returned value is always an exact Python `int`, but intermediate computation does touch floats.

2. **Bundle § Architecture – "open choice: private helpers and their names"**

   The bundle explicitly leaves helper functions to the implementer's discretion. It says nothing about *how many* helpers there should be, what they are called, or whether any exist at all (e.g., a one-liner using `sympy` is ruled out by "standard library only," but even within stdlib there are multiple possible decompositions).

   **Module's choice:** Three private helpers: `_sieve_upper_bound`, `_ln`, and `_sieve`. No public names beyond the contract.

3. **Bundle § Architecture – "open choice: the wording of error messages"**

   The bundle specifies *which* exception types are raised but not their message text. It is silent on whether messages should be terse or verbose, what they should contain, or even whether they should exist at all.

   **Module's choice:** Descriptive f-string messages that include the offending type name or value (e.g., `"n must be an int, not a bool; got {type(n).__name__}"`, `"Index must be at least 1, but got {n}."`). The `TypeError` for `bool` gets its own distinct message rather than sharing with the generic non-int path.

4. **Bundle § Intent PRI-3 – "An index that is not an int raises TypeError; this includes bool"**
 vs. **Python semantics where `isinstance(True, int)` is True.**

   The bundle requires rejecting `bool` but does not specify *how* the check should be implemented (e.g., `type(n) is bool`, `isinstance`, checking `n.__class__`). Different approaches have different behaviour with subclasses of `int` or exotic metaclasses.

   **Module's choice:** Uses `type(n) is bool` and then `type(n) is not int`. This rejects any non-exact-`int` type (including subclasses like `IntEnum`) but does *not* use `isinstance`, so it is stricter than the bundle strictly requires (the tests only pass plain types).

5. **Bundle § Intent PRI-2 – "no prime lies between nth_prime(n) and nth_prime(n+1)"**
 vs. **the absence of any specification for large *n*.**

   The invariant implies correctness for all valid inputs, but the bundle never states a maximum expected index or performance requirement beyond `nth_prime(1000)` in tests. A sieve-based approach has unbounded memory cost; the bundle is silent on whether the implementation should handle arbitrarily large indices gracefully or only up to some practical limit.

   **Module's choice:** No guard against very large *n*. The sieve allocates memory proportional to the upper bound, which grows as O(n log n). For extremely large inputs this will exhaust memory; no explicit cap is imposed.

6. **Bundle § Public contract – docstring example imports `from mathregen.primes import nth_prime`**
 vs. **Bundle § Architecture – "allowed: nothing inside the package" / "depends_on: nothing inside the package".**

   The bundle says this module may not import anything *inside* the package, yet the canonical import path in the docstring example is `mathregen.primes`. This is about how a *caller* imports the function, not about what the module itself imports—but it creates ambiguity about whether the module should also define or re-export from `__init__.py`, and whether the module's own internal structure matters.

   **Module's choice:** The module defines only `nth_prime` as public; no `__all__` is declared, relying on the package `__init__.py` (not written here) to re-export it. Internal helpers are underscore-prefixed by convention.

7. **Bundle § Architecture – "convention: one module per function"**
 vs. **the presence of three private helpers in a single file.**

   The bundle says "one module per function," which could be read as "one public function per module" (satisfied) or literally "each callable gets its own `.py` file." The intent is clearly the former given the context, but it is not stated explicitly.

   **Module's choice:** All helpers live in the same `primes.py` file. Only one *public* function (`nth_prime`) is defined; private helpers are implementation details co-located with their sole consumer.

8. **Bundle § Intent PRI-1 – specific values tested: nth_prime(100) == 541, nth_prime(1000) == 7919**
 vs. **no specification of how the sieve bound should behave for small *n* (e.g., n = 1).**

   The upper-bound formula `p_n < n*(ln(n)+ln(ln(n)))` is only valid for sufficiently large *n*. For `n=1`, `ln(1)=0` and `ln(ln(1))` is undefined (log of zero or negative). The bundle does not specify a lower threshold at which the formula becomes safe, nor how to handle edge cases.

   **Module's choice:** A hard-coded return of 15 for any `n < 6`, sidestepping the log-of-non-positive issue entirely. For `n >= 6` the formula is applied.

9. **Bundle § Durable evaluations – test file does not test for memory/performance**
 vs. **the bundle's "Pace: fast" note.**

   The word "fast" could mean (a) fast to regenerate (developer productivity), or (b) the implementation should be computationally efficient, or both. It is ambiguous which reading applies and whether any runtime constraint on `nth_prime` itself exists.

   **Module's choice:** Interpreted as a development-process note (quick turnaround). The sieve is O(n log log n) in time, which is efficient for moderate *n*, but no explicit performance guarantee or benchmark is targeted.
