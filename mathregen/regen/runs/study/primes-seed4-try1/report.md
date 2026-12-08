# Ambiguities, silences, and contradictions in the bundle for `primes.py`

---

1. **Bundle section: Architecture – "one module per function"**
   The convention says one module per *public* function, but `_is_prime` is a private helper extracted into its own function (albeit in the same file). The bundle's architecture section lists trial division and sieve as open choices without prescribing how internal decomposition should work. If the convention were read literally ("one module per function"), every helper—even private—would need its own file, which contradicts the single-file layout shown in the Public Contract. **Module choice:** Treats "one module per function" as one module per *public* function; `_is_prime` is a private helper kept in `primes.py`.

2. **Bundle section: Architecture – "open choice: the algorithm"**
   The bundle explicitly leaves the algorithm open (trial division, sieve, fast doubling). No bound on time or space complexity is given. A naive trial-division approach works for the test values but would be impractical for large indices; a segmented sieve or wheel factorisation would scale better. **Module choice:** Simple trial division with odd-divisor stepping (`_is_prime`), which is adequate for the tested range but not optimised for very large `n`.

3. **Bundle section: Architecture – "open choice: private helpers and their names"**
   The bundle does not prescribe whether a primality-test helper should exist, what it should be called, or even that one is needed. An implementation could inline the test inside the loop in `nth_prime`. **Module choice:** Introduces `_is_prime(candidate)` as a private module-level function, following the convention of extracting reusable logic behind an underscore-prefixed name.

4. **Bundle section: Architecture – "open choice: the wording of error messages"**
   The bundle specifies that `TypeError` and `ValueError` must be raised but says nothing about message text. **Module choice:** Uses `"n must be an int, got {type(n).__name__!s}"` for `TypeError` and `"n must be at least 1, got {n}"` for `ValueError`.

5. **Bundle section: Intent PRI-3 / Provenance "integers-only" – type checking of `bool`**
   The intent says that a `bool` index raises `TypeError`, but the mechanism is not prescribed. In Python, `bool` is a subclass of `int`, so `isinstance(n, int)` returns `True` for both `True` and `False`. A naive `isinstance` check would accept booleans silently. The bundle does not specify *how* to reject them—whether by checking `type(n) is bool`, by checking the type name, or by some other means. **Module choice:** Uses a compound guard: `if type(n) is bool or not isinstance(n, int)` — first rejects exact booleans via identity check on the type object, then rejects everything that is not an `int` at all.

6. **Bundle section: Intent PRI-3 – subclasses of `int`**
   The bundle says "an index that is not an `int` raises `TypeError`" but does not address whether subclasses of `int` (e.g., `enum.IntEnum`) should be accepted or rejected. Python's type hierarchy makes `IntEnum` members pass `isinstance(x, int)`. **Module choice:** Accepts any subclass of `int` (the check is `not isinstance(n, int)`), rejecting only exact booleans via the separate `type(n) is bool` guard. This means an `IntEnum` value would be accepted silently.

7. **Bundle section: Intent PRI-3 – very large or unbounded indices**
   The bundle specifies no upper bound on `n`. For a linear scan, `nth_prime(10^9)` would take impractical time (the 10^9-th prime is around 22 × 10^9). No performance guarantee, timeout, or overflow guard is stated. **Module choice:** Places no limit on `n`; the function will attempt to compute any value but may run for an unacceptably long time for large indices due to the O(n log n)-ish linear scan with trial division.

8. **Bundle section: Intent PRI-3 – negative and zero values**
   The bundle says "an index below 1 raises `ValueError`" but does not discuss whether `n = 0` or negative values should be caught before or after the type check. If a caller passes `-1`, both checks could fire; the order matters for which exception is raised first. **Module choice:** Type check runs first, then value check. A negative integer like `-1` gets `ValueError`; a float like `-1.0` gets `TypeError`. This ordering is not prescribed by the bundle but follows naturally from the code structure.

9. **Bundle section: Public Contract – Examples block**
   The docstring example uses `from mathregen.primes import nth_prime`, which requires the package to be installed or on `sys.path`. No fallback (e.g., a relative import or a bare `import primes`) is provided, and no expected output is shown. **Module choice:** Reproduced the import path verbatim from the contract; did not add an output comment because the contract itself omits one.

10. **Bundle section: Architecture – "convention: Google-style docstring"**
    The bundle requires a Google-style docstring with a live `{python}` Examples block but does not specify whether the module-level docstring should follow any particular style, nor whether `Raises:` sections use backtick or double-backtick formatting for names. **Module choice:** Followed the Public Contract template exactly (backtick-quoted type names in `Raises:`, double-backtick inline literals in prose).

11. **Bundle section: Architecture – "import nothing outside depends_on" / "standard library only"**
    The bundle says no imports from inside the package and no external dependencies, but does not clarify whether *any* standard-library import is allowed (e.g., `math.isqrt`, `itertools`). A sieve implementation using a `bytearray` or trial division using `math.isqrt` would both be valid. **Module choice:** Imports nothing at all; the primality test uses only integer arithmetic and comparison operators, avoiding any import.

12. **Bundle section: Durable evaluations – `test_every_result_is_prime_and_no_prime_is_skipped`**
    The test checks that no prime is skipped between consecutive outputs for indices 1–79, but says nothing about whether the function should handle non-contiguous or out-of-order calls (e.g., calling `nth_prime(50)` then `nth_prime(3)`). This could matter if a caching or memoisation strategy were used. **Module choice:** No state is kept between calls; every invocation starts from scratch. The bundle's "one public function without state" confirms this, but the test file does not exercise it directly.

13. **Bundle section: Provenance – "integers-only" – `float` with integral value**
    The provenance decision says floats (even integral ones like `3.0`) must raise `TypeError`, and PRI-3 confirms this. However, the mechanism is not specified: one could use `isinstance(n, int)` (which rejects all non-int types including float), or one could check `type(n) is not int` (which would also reject subclasses). The bundle does not distinguish between these two checks. **Module choice:** Uses `not isinstance(n, int)` for the general type rejection, which happens to reject floats correctly but would accept `int` subclasses (see item 6 above).

14. **Bundle section: Architecture – "Pace: fast"**
    The bundle mentions pace as "fast" but does not define what this means—wall-clock time, lines of code, or development speed. If it refers to runtime performance, the trial-division approach is slow for large `n`. If it refers to development pace (simple algorithm), then trial division fits. **Module choice:** Interprets "fast" as a project-management signal (quick to implement and verify) rather than a runtime-performance requirement; chooses the simplest correct algorithm.

15. **Bundle section: Consumers – "`scripts/table.py` prints the first values"**
    The bundle lists `table.py` as a consumer but provides no information about what range of indices it requests, whether it imports from the package or the module directly, or whether it relies on any other public name. If `table.py` were to call `nth_prime(0)` expecting a zeroth prime, the function would raise `ValueError`. **Module choice:** Assumes `table.py` uses only valid indices (≥ 1) and imports via the package's `__init__.py` re-export; no special accommodation is made.

16. **Bundle section: Architecture – "convention: arguments and results are Python ints; no floating-point arithmetic"**
    The convention says no floating-point arithmetic, but does not say what should happen if a caller somehow passes a float that could be converted to int (e.g., `3.0`). PRI-3 resolves this by requiring `TypeError`, but the Architecture section alone would allow silent coercion via `int(n)`. **Module choice:** Follows PRI-3 strictly: floats are rejected with `TypeError` before any conversion is attempted.

17. **Bundle section: Public Contract – type annotation**
    The signature says `n: int`, which by Python convention implies that non-int types are the caller's responsibility and may raise whatever they want at runtime. The bundle goes further than the annotation suggests by mandating explicit `TypeError` for booleans, floats, etc., but does not say whether this should be enforced via a decorator, an explicit guard, or some other mechanism. **Module choice:** Uses an explicit two-part guard (`type(n) is bool or not isinstance(n, int)`) at the top of the function body; no decorator or metaclass trickery.
