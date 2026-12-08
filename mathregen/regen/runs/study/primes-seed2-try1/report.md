# Ambiguities, silences, and contradictions in the bundle — choices made by `primes.py`

---

1. **Bundle: Architecture conventions — "no floating-point arithmetic" vs. Intent PRI-3 / integers-only**
   The architecture convention says *"arguments and results are Python ints; no floating-point arithmetic."* Yet PRI-3 requires rejecting a float such as `3.0`, and the integers-only provenance decision rejects algorithms whose intermediate values pass through floats for precision reasons. If the module must not perform *any* floating-point arithmetic, then `int(candidate**0.5)` — which computes a float power internally — is arguably forbidden. The bundle does not clarify whether this convention applies only to inputs/outputs (a type discipline) or also to internal computation steps.
   **Module's choice:** Uses `candidate**0.5` as an intermediate step, accepting that Python will compute it in floating-point, then immediately truncates back to `int`. This is pragmatic: the float is transient and never exposed to callers, but it does technically violate a strict reading of the convention. For very large candidates (beyond ~2⁵²) this could lose precision; the bundle sets no upper bound on `n`, so this is an unacknowledged risk.

2. **Bundle: Architecture — "open choice: the algorithm"**
   The bundle explicitly leaves the algorithm open ("iteration or fast doubling; trial division or a sieve"). This is not ambiguous per se, but it interacts with PRI-2 (no prime skipped) and the durable test `test_every_result_is_prime_and_no_prime_is_skipped`, which checks primality of results via brute-force trial division up to `k−1`. The bundle gives no performance target beyond "fast" in the regeneration pace sense.
   **Module's choice:** Uses simple trial division by odd numbers up to √candidate. No sieve, no wheel factorisation, no Miller–Rabin. Correct for all tested values; will be slow for very large `n` but that is not tested or required.

3. **Bundle: Architecture — "open choice: private helpers and their names"**
   The bundle allows any private helper the implementer wants. No constraint on name, number, or signature.
   **Module's choice:** Introduces one private function `_is_prime(candidate)` with no public exposure. The leading underscore signals privacy.

4. **Bundle: Architecture — "open choice: the wording of error messages"**
   The bundle leaves error message text open but requires specific exception types (PRI-3). No constraint on message content, format, or language.
   **Module's choice:** Uses f-string messages that include the offending value and its type where relevant, e.g. `"n must be an int, not bool (got {n!r})"` and `"n must be at least 1, got {n}"`. No structured error codes or message catalogue.

5. **Bundle: PRI-3 — "a float with an integral value such as `3.0`" raises TypeError**
   The intent says a float that happens to hold an integer value (e.g., `3.0`) must raise `TypeError`. But the public contract docstring says only *"If `n` is not an `int`, or is a `bool`."* It does not mention floats explicitly. A reader of the docstring alone might think `float(3)` would be coerced via `isinstance(n, int)` — which in Python returns `False`, so it *would* raise TypeError anyway. The bundle is explicit in PRI-3 but the contract docstring is silent on floats specifically.
   **Module's choice:** Uses `isinstance(n, bool)` check first (to reject bools), then `not isinstance(n, int)` to catch everything else including floats. This correctly rejects `3.0` because `isinstance(3.0, int)` is `False`.

6. **Bundle: PRI-3 — bool rejection mechanism**
   The bundle says `bool` must raise `TypeError`, noting that "Python accepts a `bool` wherever an `int` is expected unless the function refuses it." But no guidance is given on *how* to refuse it or whether there should be a distinct error message for bool vs. other non-int types.
   **Module's choice:** Checks `isinstance(n, bool)` before checking `isinstance(n, int)`, raising a separate TypeError with a different message that explicitly names "bool." This is more informative but the bundle does not require this distinction.

7. **Bundle: Architecture — "one module per function"**
   The convention says *"one module per function; the package `__init__` re-exports the public names."* Yet the module contains a private helper `_is_prime`. Is `_is_prime` considered a second "function" that deserves its own module? Or does "one module per function" mean one *public* function per module? The bundle is silent on whether private helpers are exempt from this convention.
   **Module's choice:** Places both `nth_prime` and the private `_is_prime` in the same file, treating the convention as applying only to public API surface.

8. **Bundle: Architecture — "the package `__init__` re-exports the public names"**
   The bundle says the package init should re-export public names, but gives no code for `__init__.py`. The Consumers section mentions it exists and does this, but its content is not specified beyond that fact. This module cannot control what `__init__.py` exports — it can only ensure its own public surface is correct.
   **Module's choice:** Exports exactly one public name (`nth_prime`) from the module. No `__all__` is defined; the convention for whether to define `__all__` is not stated in the bundle.

9. **Bundle: Public contract — absence of `__all__`**
   The contract shows no `__all__` in the public signature block. Whether the module should define one (to control wildcard imports) or leave it undefined is not addressed anywhere in the bundle.
   **Module's choice:** No `__all__` is defined. Only the leading-underscore convention distinguishes private from public names.

10. **Bundle: Architecture — "Python >= 3.13" but no use of any 3.12+ features**
    The bundle states Python ≥ 3.13 as a target, yet provides no guidance on whether to use newer language features (e.g., `type` statement for type aliases, PEP 695 syntax for generic classes, or other 3.12/3.13 additions). No constraint is given on which subset of the language to use.
    **Module's choice:** Uses only basic Python typing (`int`, `bool`) and no version-specific features. The code would work on any Python ≥ 3.10.

11. **Bundle: PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant is stated as a property of the *function*, but it is really a property of the prime sequence itself (it is true by definition). The bundle frames it as something the implementation must ensure, implying that a buggy implementation could skip primes. But no guidance is given on how to verify this at runtime or whether any internal consistency check should exist.
    **Module's choice:** No runtime verification. Correctness relies entirely on `_is_prime` being correct and the loop logic being sound.

12. **Bundle: Durable evaluations — `has_divisor` helper in tests**
    The test file defines a brute-force `has_divisor(k)` that checks all divisors from 2 to k−1. This is O(k) per call and is used for every prime up to the 79th (which is 409). No performance concern arises at this scale, but if someone extended the tests to large indices, it would be impractical. The bundle does not discuss test performance bounds.
    **Module's choice:** Not applicable — this is a test-side issue. The module simply provides `nth_prime` and trusts the tests as given.

13. **Bundle: Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function"**
    The convention requires an examples block, but gives no specification of what it must demonstrate beyond being present and executable. The contract shows one example using `range(1, 11)`. Should the module also show error cases (ValueError/TypeError)? Edge cases? Large values?
    **Module's choice:** Includes exactly the example shown in the public contract block — a list comprehension over `range(1, 11)`. No additional examples of error handling or large inputs.

14. **Bundle: Purpose — "The module is one public function without state"**
    The purpose section says "one public function." But the bundle also mentions in Consumers that `scripts/table.py` prints first values and `README.md` shows `nth_prime(10)`. No other public functions (like a generator, an iterator, or a sieve-based batch API) are specified. Should the module provide additional convenience APIs? The silence suggests no.
    **Module's choice:** Provides exactly one public function: `nth_prime(n) -> int`.

15. **Bundle: integers-only provenance — "no floating-point arithmetic" vs. the `_is_prime` implementation**
    Expanding on item 1: the provenance decision explicitly rejects *"the closed formula with the golden ratio for fibonacci"* because of floating-point imprecision at large values. The same reasoning could apply to `candidate**0.5` in trial division — for a candidate larger than 2⁵³, `float(candidate)` loses precision and `int(float_sqrt)` can be off by one, potentially causing an incorrect primality verdict (either missing a factor or testing too many divisors). The bundle's provenance section rejects float-based algorithms for fibonacci on exactly this ground but does not apply the same logic to primes.
    **Module's choice:** Uses `candidate**0.5` despite the spirit of the integers-only rule. For any value tested in the durable evaluations (max 7919), this is safe, but for hypothetical large inputs it could produce a wrong result. A strictly conforming implementation would use `math.isqrt(candidate)` or integer square root via Newton's method — neither of which the bundle forbids nor requires.

16. **Bundle: Public contract docstring — "Raises" section mentions TypeError and ValueError**
    The docstring lists both exception types but gives no error message specifications (the architecture says wording is open). However, there is a subtle question: should `TypeError` be raised for *all* non-int types, or only for specific ones? For example, what about a `numpy.int64` value? It passes `isinstance(x, int)` on some platforms. The bundle does not address numeric types from third-party libraries.
    **Module's choice:** Uses `isinstance(n, int)` which would accept any type that is a subclass of Python's `int`, including platform-specific or library-provided integer types if they inherit from `int`. This is the standard Python convention but could be surprising if someone passes a numpy integer on a system where it does not subclass `int`.

17. **Bundle: Architecture — "this unit may import: nothing inside the package"**
    The bundle says no imports from within the package, and also no imports outside it (since `[project].dependencies` stays empty). Yet it does not say whether standard-library imports are allowed for *this* module specifically. The convention says "standard library only" at the project level, but the architecture section for this unit says "may import: nothing inside the package" — it is silent on standard library.
    **Module's choice:** Imports nothing at all — no standard library modules are used. The `**0.5` operator and `%` modulo are built-in operations that require no imports.

18. **Bundle: PRI-1 — "nth_prime(1000) == 7919"**
    This is stated as a known value in the invariant. It serves as both a test oracle and an implicit performance requirement: the implementation must be able to compute (or at least reach) the 1000th prime within reasonable time. The bundle gives no explicit time limit, but the durable evaluation will hang if the algorithm is pathologically slow.
    **Module's choice:** Trial division with odd-divisor-only stepping up to √candidate. For n=1000 (the 1000th prime is 7919), this means testing ~1000 candidates, each requiring at most ~89 divisions. This completes in well under a second on any modern hardware.

19. **Bundle: Architecture — "convention: arguments and results are Python ints"**
    The convention says arguments are Python `int`, but PRI-3 requires *rejecting* non-int arguments at runtime. The type annotation `n: int` is a hint for static analysis, not enforcement. The bundle does not specify whether the module should also have runtime type-checking beyond what PRI-3 requires, or whether additional checks (e.g., on return values) are needed.
    **Module's choice:** Runtime checking only on input (`n`). No validation of internal state or return values beyond what is required by PRI-3.

20. **Bundle: Public contract — the `Examples` block uses a code fence with `{python}`**
    The docstring contains a live executable example using Sphinx/Quarto-style fenced code blocks (````{python}`). This requires specific tooling to render and execute. The bundle does not specify whether this is Quarto, Jupyter, Sphinx, or some other system. No configuration for doctest or pytest-examples is mentioned.
    **Module's choice:** Replicates the exact format from the contract block verbatim, assuming whatever rendering system the project uses will handle it.
