# Ambiguities, Silences, and Contradictions in the Regeneration Bundle

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle leaves it open whether any private helper is needed at all. The module introduces `_is_prime(n)`, a trial-division primality test that is not part of the public contract, not listed in the architecture constraints, and has no signature prescribed by the bundle. **Choice:** The module defines `_is_prime` as a standalone module-level function with its own Google-style docstring. This is consistent with the "open choice" declaration but adds a name (`_is_prime`) that no evaluation or contract ever references.

2. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle lists four possible strategies (iteration, fast doubling, trial division, sieve) and calls the choice open. The module chooses naive trial division with 6k±1 wheel factorisation inside `_is_prime`, called once per candidate from a simple incrementing loop in `nth_prime`. **Choice:** No algorithmic optimisation is applied at the level of `nth_prime` itself; every integer from 2 upward is tested individually. For large indices this is slow, but the bundle says nothing about performance targets beyond "fast" pace for regeneration evaluation.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle does not prescribe error message text. The module writes two distinct messages: `"n must be an int, not {type(n).__name__}"` for both `bool` and non-`int`, and `"n must be at least 1, got {n}"` for `ValueError`. **Choice:** The wording is invented; no evaluation checks message content.

4. **Bundle section: Intent PRI-3 vs. module — bool rejection order**
   PRI-3 says "An index that is not an `int` raises `TypeError`; this includes `bool`." Because `isinstance(True, int)` returns `True` in Python, the module must check for `bool` *before* checking for `int`. The module does so with two separate `if` statements. **Choice:** The ordering is correct but implicit; if the checks were swapped the bool test would silently pass through to the `int` branch and never raise.

5. **Bundle section: Intent PRI-3 — negative indices**
   PRI-3 says "An index below 1 raises `ValueError`." The evaluation tests `(0, -1, -100)`. The module raises `ValueError` for any `n < 1`, which covers all three. However, the bundle never discusses whether a *very large* index should be rejected or time-limited; the function will attempt to compute arbitrarily large primes with no bound. **Choice:** No upper-bound check is imposed.

6. **Bundle section: Public contract — Examples block**
   The contract's docstring shows an example that prints the first 10 primes but does not include the expected output line (`# [2, 3, 5, ...]`). The module adds a comment with the expected output. **Choice:** The module fills in what the contract omits; this is cosmetic but was not specified by the bundle.

7. **Bundle section: Architecture — "one module per function"**
   This convention says one module per *public* function, yet the module contains two functions (`_is_prime` and `nth_prime`). The bundle does not clarify whether private helpers count toward this rule or are exempt. **Choice:** `_is_prime` is treated as a private implementation detail that lives in the same file; the convention is interpreted to apply only to public names.

8. **Bundle section: Architecture — "allowed, what primes may import: nothing inside the package"**
   This reads as though `primes.py` *may* import something from inside the package (the word "allowed" suggests permission), while "nothing inside the package" contradicts it by saying there is nothing to allow. The phrasing is ambiguous about whether importing from inside the package is forbidden or merely empty. **Choice:** The module imports nothing at all, treating both `allowed` and `depends_on` as empty.

9. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
   This invariant is stated but the bundle does not explain how to *enforce* it structurally (e.g., via a sieve that guarantees completeness). The module relies on the correctness of `_is_prime` for every candidate. **Choice:** Completeness is guaranteed by exhaustive trial division rather than by a sieve with an upper bound; no structural guarantee beyond `_is_prime`'s correctness exists.

10. **Bundle section: Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function"**
    The bundle says *every* public function needs an example, but the module only has one public function (`nth_prime`). If `_is_prime` were considered public (it is not prefixed in the contract), it would need its own example. **Choice:** `_is_prime` is treated as private (prefixed with `_`) and receives a docstring without an Examples block.

11. **Bundle section: Intent PRI-3 — float rejection**
    The intent says "a `float` with an integral value such as `3.0`" must raise `TypeError`. The evaluation tests this with `1.0`. The module's check (`not isinstance(n, int)`) correctly rejects all floats because `isinstance(3.0, int)` is `False`. However, the bundle never discusses whether a *subclass* of `int` (e.g., from `enum.IntEnum`) should be accepted or rejected. **Choice:** The module uses `isinstance`, so any `int` subclass would be silently accepted; no explicit rejection of subclasses occurs.

12. **Bundle section: Architecture — "convention: Python >= 3.13"**
    The bundle targets Python 3.13+, but the module uses only features available since Python 3.x (type hints, f-strings). No 3.13-specific feature is used. It is unclear whether the convention implies the code should *use* new 3.13 features or merely that 3.13 is the minimum runtime. **Choice:** The module uses no version-specific features; it would run on any Python ≥ 3.5 with type-hint support.

13. **Bundle section: Durable evaluations — `test_every_result_is_prime_and_no_prime_is_skipped`**
    This test checks indices 1–79 using a brute-force `has_divisor`. The bundle does not specify whether the module should be tested only against these small values or also handle large ones efficiently. **Choice:** No performance optimisation is made for large indices; the naive approach handles the evaluation range trivially but would be impractical beyond ~10⁵.

14. **Bundle section: Consumers — `scripts/table.py`**
    The bundle lists a consumer script that "prints the first values" but gives no details about how many values, their format, or whether it calls `nth_prime` in a loop or expects an iterator/generator. **Choice:** The module provides only the function; the consumer's needs are not addressed by this module.

15. **Bundle section: Consumers — `README.md`**
    The bundle says the README "states the index convention and shows nth_prime(10)." No template or content for the README is provided in the bundle, so no decision about its contents falls on this module. **Choice:** Not applicable to `primes.py`; noted here only because the bundle references it as evidence.

16. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
    The convention is stated but the module does not guard against integer overflow (Python's `int` is unbounded, so this is a non-issue in practice) or document why floats cannot arise. The constraint is satisfied trivially by using only integer operations. **Choice:** No explicit documentation of this invariant beyond the type annotation and docstring.
