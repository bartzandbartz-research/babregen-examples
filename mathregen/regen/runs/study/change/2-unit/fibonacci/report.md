# Ambiguity, silence, and contradiction audit for `fibonacci.py`

Each item identifies a place where the bundle was ambiguous, silent, or contradictory, followed by the choice the module makes.

---

1. **Bundle section: Architecture – "open choice: private helpers and their names"**
   **Problem:** The bundle declares this as an open choice but never resolves it. There is no guidance on whether helper functions are expected (e.g., a fast-doubling helper), what they should be named, or even whether the function must remain a single monolithic body.
   **Module's choice:** No private helpers are defined; all logic lives in the single `fibonacci` function using an iterative loop.

2. **Bundle section: Architecture – "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)"**
   **Problem:** The bundle lists iteration vs. fast doubling as an open choice without stating any performance threshold, time complexity requirement, or preference. FIB-4 only requires that `fibonacci(5000)` not raise `RecursionError`, which both algorithms satisfy easily. The mention of "trial division or a sieve" appears to be boilerplate from a different unit (primes) and is irrelevant here, adding noise.
   **Module's choice:** Simple iterative accumulation (`a, b = 0, 1` then loop). This satisfies every stated evaluation without unnecessary complexity.

3. **Bundle section: Architecture – "open choice: the wording of error messages"**
   **Problem:** The bundle explicitly marks error message text as an open choice but provides no template, style guide, or examples for how `TypeError` and `ValueError` messages should be phrased. The tests check only the exception type, not the message string, so any wording passes—but a future consumer might depend on exact strings.
   **Module's choice:** `TypeError` uses `"n must be an int, got {type(n).__name__!r}"`; `ValueError` uses `"n must be non-negative, got {n}"`. Both follow a consistent "must be …, got …" pattern but this is entirely the generator's invention.

4. **Bundle section: FIB-3 / integers-only decision – bool rejection**
   **Problem:** The bundle says to reject `bool` with `TypeError`, noting that "Python treats a bool as an int." However, it never specifies *how* to detect and reject `bool`. In Python, `type(True) is not int` evaluates to `True` (because `type(True)` is `bool`, not `int`), so a simple `type(n) is not int` check handles this. But the bundle could have been explicit that the rejection mechanism should use identity-based type checking rather than `isinstance`, and it leaves unclear whether subclasses of `int` (e.g., from libraries like `numpy.int64`) should also be rejected or accepted.
   **Module's choice:** Uses `type(n) is not int`, which rejects all non-exact-`int` types including `bool`, `float`, `str`, etc. It also rejects any subclass of `int` (e.g., `numpy.int64`), though the bundle never states whether that is desired.

5. **Bundle section: FIB-3 – silence on integer subclass acceptance**
   **Problem:** The bundle says "An index that is not an `int` raises `TypeError`" but never addresses whether `isinstance(n, int)` semantics (which would accept subclasses) or strict `type(n) is int` semantics (which rejects them) is intended. This matters for any caller passing a value from a library that subclasses `int`.
   **Module's choice:** Strict identity check (`type(n) is not int`), rejecting all subclasses of `int`.

6. **Bundle section: Architecture – "allowed, what fibonacci may import: nothing inside the package" vs. "depends_on … nothing inside the package"**
   **Problem:** The bundle lists both `allowed` and `depends_on` as empty ("nothing inside the package"), but uses slightly different language for each (`allowed` says "may import," `depends_on` says "may import"). It is unclear whether these are meant to be the same constraint stated twice or two distinct scopes. For a single-function module this makes no practical difference, but the redundancy and near-identical wording without explanation is ambiguous.
   **Module's choice:** The module imports nothing—no standard library, no third-party, no intra-package. This satisfies both constraints trivially.

7. **Bundle section: Architecture – "convention: Python >= 3.13"**
   **Problem:** The bundle states a minimum of Python 3.13 but the module uses no feature that requires any version beyond Python 3.0 (type hints, f-strings, tuple unpacking in assignment). It is unclear whether the generator should use newer syntax features available in 3.13 (e.g., `type` statement, pattern matching, etc.) or whether the convention merely sets a floor for testing purposes.
   **Module's choice:** Uses only syntax available since Python 3.x broadly; no 3.13-specific features are employed.

8. **Bundle section: Architecture – "convention: Google-style docstring with a live ```{python} Examples block"**
   **Problem:** The bundle requires a "live" example block, implying it should actually execute and produce correct output when rendered (e.g., by Quarto or similar). However, the public contract's example block prints a list comprehension result but does not show expected output. It is ambiguous whether "live" means the block must be self-verifying (include an assertion) or merely syntactically valid Python that produces sensible output.
   **Module's choice:** The docstring reproduces the contract's example verbatim: it imports and prints a list comprehension but includes no assertions or expected-output comment.

9. **Bundle section: FIB-1 – "decisions: indexing-conventions" vs. Provenance**
   **Problem:** FIB-1 lists `indexing-conventions` as a decision tag, and the Provenance section resolves it (count from 0). However, FIB-1's reason text says "Two conventions are in use … An implementation that picks the other one is off by one index for every caller." This reads as though the bundle is *warning* about ambiguity rather than *resolving* it. The resolution only appears later in Provenance. A reader encountering FIB-1 alone might not know which convention to pick without reading further.
   **Module's choice:** Follows the Provenance decision: counts from 0 with `fibonacci(0) == 0`.

10. **Bundle section: Architecture – "convention: one module per function; the package __init__ re-exports the public names"**
    **Problem:** The bundle states this convention but provides no information about what `src/mathregen/__init__.py` should contain, how it imports from this module, or whether there are other sibling modules. The generator writes only `fibonacci.py`, so this is out of scope—but the mention creates an expectation that the current file might need to export something beyond the function itself (e.g., a `__all__` list).
    **Module's choice:** No `__all__` is defined; no re-export logic is included. The module exposes exactly one public name: `fibonacci`.

11. **Bundle section: Durable evaluations – test_a_large_index_needs_no_deep_recursion**
    **Problem:** The test asserts `fibonacci(5000) % 1_000_000 == 863125`, which verifies a specific numeric result. However, the bundle never states how this expected value was computed or verified independently. If the iterative algorithm has an off-by-one error in its loop, this test would catch it—but the bundle provides no derivation or cross-check for `863125`. This is not an ambiguity per se but a silent trust assumption: the test's constant must be correct.
    **Module's choice:** The module trusts that `863125` is correct and implements the algorithm straightforwardly enough that it should produce the right answer for any index where Python integers suffice.

12. **Bundle section: FIB-2 – "fibonacci(100) == 354224848179261915075"**
    **Problem:** The bundle hard-codes specific large expected values (FIB-2, tests). These are treated as ground truth with no derivation shown. If any were wrong, the module would be "correct" but fail tests. This is a silent trust dependency rather than an ambiguity in the specification itself.
    **Module's choice:** The module makes no attempt to verify these constants; it simply implements the recurrence and trusts that Python's arbitrary-precision integers produce exact results.

13. **Bundle section: Public contract – `Raises` section mentions TypeError for bool**
    **Problem:** The docstring in the public contract says "TypeError: If `n` is not an `int`, or is a `bool`." This phrasing ("or is a `bool`") is redundant because `bool` is technically a subclass of `int`—so saying "not an `int`" already covers it from the caller's perspective. A careful reader might wonder whether this implies `isinstance` semantics (where `bool` *is* an `int`) and therefore requires special-case handling, or whether it is just emphasis. The module must decide on a detection mechanism without explicit guidance.
    **Module's choice:** Uses `type(n) is not int`, which naturally rejects `bool` because `type(True)` returns `bool`, not `int`. No separate bool check is needed; the single type-identity test handles it.
