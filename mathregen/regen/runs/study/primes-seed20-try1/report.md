# Ambiguities, silences, and contradictions in the bundle vs. the module

---

1. **Bundle: Architecture — "one module per function" / Convention**  
   The architecture section states "convention: one module per function," yet the bundle also permits private helpers ("open choice: private helpers and their names"). A strict reading of "one module per function" would forbid a helper like `_is_prime` entirely; a looser reading treats it as "one *public* function per module."  
   **Module's choice:** Introduces a private helper `_is_prime`, interpreting the convention as governing only public API surface.

2. **Bundle: Architecture — open choice on algorithm**  
   The bundle explicitly leaves the algorithm open ("trial division or a sieve," "iteration or fast doubling"). No constraint is given on time complexity, memory usage, or maximum supported `n`.  
   **Module's choice:** Uses trial division with 6k±2 wheel factorisation (`_is_prime`), and linearly scans candidates in `nth_prime`. This is the simplest correct approach but has no explicit bound on how large `n` may be before performance becomes unacceptable.

3. **Bundle: Architecture — open choice on error message wording**  
   The bundle marks the wording of error messages as an "open choice."  
   **Module's choice:** Uses descriptive f-strings (`f"n must be an int, not {type(n).__name__}"`, `f"n must be at least 1, got {n}"`). No further constraint is imposed by the bundle.

4. **Bundle: PRI-3 — upper bound on `n`**  
   The invariant specifies that indices below 1 raise `ValueError` and non-int types raise `TypeError`, but says nothing about an upper bound or a maximum representable index. The algorithm in `nth_prime` loops indefinitely (`while True`) with no safeguard. For very large `n` this will hang rather than fail gracefully.  
   **Module's choice:** No upper-bound check is performed; the function trusts that the caller provides a feasible index.

5. **Bundle: PRI-3 — `bool` rejection mechanism**  
   The bundle says `bool` must raise `TypeError`, but does not specify *how* this should be implemented relative to other type checks (e.g., whether a separate check is needed or whether a single guard suffices).  
   **Module's choice:** Two explicit `isinstance` guards: one for `bool` and one for the general `int` case. This is technically redundant because `bool` is a subclass of `int`, so a single combined guard would also work; the module separates them for clarity.

6. **Bundle: Public contract — absence of `from __future__ import annotations`**  
   The bundle's signature block does not include `from __future__ import annotations`. On Python ≥ 3.13 this is unnecessary but some projects adopt it by convention. The silence leaves the choice open.  
   **Module's choice:** No future-import; type hints are evaluated at runtime (harmless on modern Python).

7. **Bundle: Public contract — docstring code block import path**  
   The Examples block in the contract uses `from mathregen.primes import nth_prime`. The bundle does not state whether this should be a relative or absolute import, nor whether the package will always be installed under that exact name during testing.  
   **Module's choice:** Uses the absolute path exactly as shown in the contract (`mathregen.primes`).

8. **Bundle: Architecture — "standard library only" / no imports**  
   The bundle says the module may import nothing inside the package and lists `[project].dependencies` as empty. It is silent on whether *any* standard-library import (e.g., `itertools`, `math`) is acceptable.  
   **Module's choice:** Imports nothing at all, relying solely on built-in operators (`%`, `<`). This satisfies every reading of the constraint.

9. **Bundle: Architecture — return type guarantee for non-int inputs**  
   The bundle states that floats with integral values (e.g., `3.0`) must raise `TypeError`. However, it does not address whether a caller subclassing `int` (beyond `bool`) should be accepted or rejected.  
   **Module's choice:** Uses `isinstance(n, int)`, which accepts any `int` subclass except the explicitly excluded `bool`. Other subclasses of `int` would pass through silently.

10. **Bundle: PRI-2 — performance / termination for large indices**  
    The invariant guarantees correctness ("no prime is skipped") but places no constraint on time or space complexity. For an index like 1,000,000 the linear scan with trial division would be extremely slow; the bundle does not flag this as a concern.  
    **Module's choice:** No performance optimisation (sieve, segmented sieve, Miller–Rabin) is applied. The implementation favours simplicity and correctness over speed for large `n`.

11. **Bundle: Consumers — `__init__.py` re-export**  
    The bundle lists `src/mathregen/__init__.py` as a consumer that "re-exports nth_prime," but provides no specification of *how* (star import, explicit import, `__all__`).  
    **Module's choice:** The module itself defines only the public name `nth_prime`; the re-export mechanism is left to `__init__.py`, which is outside this file.

12. **Bundle: Durable evaluations — test for `has_divisor` with small values**  
    The evaluation helper `has_divisor(k)` iterates from 2 to k−1 and returns `False` for `k < 2`. This implicitly assumes the function will never receive a value below 2 (which is correct, since all returned primes are ≥ 2), but the bundle does not state this precondition explicitly.  
    **Module's choice:** Not applicable to the module itself; noted here because it reveals an implicit assumption in the test suite that could break if the indexing convention ever changed.
