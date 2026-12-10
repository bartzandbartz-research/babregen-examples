# Ambiguity / silence / contradiction audit of `primes.py` against the bundle

---

1. **Architecture – import rules are self-contradictory.**
   *Bundle section:* Architecture, bullet 1 ("allowed … nothing inside the package") vs. bullet 2 ("depends_on … nothing inside the package").
   *Problem:* Both bullets say "nothing inside the package", but they describe two different concepts (`allowed` = what `primes` may import; `depends_on` = external dependencies). If both literally mean "no imports at all", then the convention that "`__init__.py` re-exports the public names" cannot be satisfied by anything in this module's control, and the distinction between the two bullets is lost. It is unclear whether the module should avoid *all* imports or merely avoid intra-package ones.
   *Module's choice:* The module imports nothing — no standard-library import, no intra-package import. This satisfies every reading of both bullets simultaneously.

2. **Architecture – "one module per function" vs. a private helper.**
   *Bundle section:* Architecture, bullet 5 ("convention: one module per function") and open choice ("private helpers and their names").
   *Problem:* The convention says one public function per module, but the bundle also leaves it as an open choice whether to use private helpers at all. If a helper is added (as the module does with `_is_prime`), does "one module per function" mean one *public* function per module (helper allowed) or literally one function total? The convention and the open choice are in mild tension.
   *Module's choice:* One public function (`nth_prime`) plus a private helper (`_is_prime`) in the same file, reading the convention as governing only the public surface.

3. **Architecture – algorithm is an open choice with no guidance on performance expectations.**
   *Bundle section:* Architecture, open choice ("the algorithm") and Purpose ("Pace: fast").
   *Problem:* The bundle lists trial division vs. sieve etc. as open but simultaneously states "fast" as the pace. For very large `n` (e.g., beyond 10⁶), naive O(n√p) trial division is extremely slow. The bundle does not specify any performance bound, so it is ambiguous how much optimisation is expected.
   *Module's choice:* Simple trial division with a 2-3 wheel and the `i*i <= n` loop-bound check — correct for all inputs Python can represent as an int, but no better than O(n√p) overall.

4. **Public contract – upper bound on `n` is unspecified.**
   *Bundle section:* Public contract (docstring says "an ``int`` of at least 1") and Intent PRI-3 (only lower-bound validation).
   *Problem:* The bundle never states whether there should be an upper limit on `n`, nor what error to raise if the caller passes an absurdly large index that would cause the function to run for centuries. This is silent rather than contradictory, but a reader could reasonably expect some guard or at least a note about complexity.
   *Module's choice:* No upper bound; the function will loop as long as necessary (or until memory/time runs out).

5. **Intent PRI-3 – type-checking strategy: `type(n) is bool` vs. `isinstance`.**
   *Bundle section:* Intent PRI-3 ("this includes `bool`, and a `float` with an integral value such as `3.0`") and Provenance (integers-only decision).
   *Problem:* The bundle requires rejecting `bool` and all non-int types, but does not specify the checking mechanism. A subclass of `int` (e.g., from a library like `numpy.int64` or a user-defined class) would pass `isinstance(n, int)` but fail `type(n) is int`. The bundle is silent on whether subclasses should be accepted or rejected.
   *Module's choice:* Uses `type(n) is bool or not isinstance(n, int)` — this rejects `bool` (because `type(True) is bool`) and accepts any `int` subclass that is not a `bool`, but also accepts exotic `int` subclasses the caller might consider invalid.

6. **Intent PRI-3 – error message wording.**
   *Bundle section:* Architecture, open choice ("the wording of error messages").
   *Problem:* Explicitly left as an open choice; no template or format is given. The module must invent its own wording for both `TypeError` and `ValueError`.
   *Module's choice:* `f"n must be an int, got {type(n).__name__}"` and `f"n must be at least 1, got {n}"`.

7. **Purpose – "The module is one public function without state."**
   *Bundle section:* Purpose paragraph.
   *Problem:* This says the module contains exactly one public function, but does not say whether private helpers are permitted in the same file or must live elsewhere. The architecture convention ("one module per function") could be read as forbidding any extra code in the file.
   *Module's choice:* Places `_is_prime` in the same file as a private (underscore-prefixed) helper, treating "one public function" as the operative constraint.

8. **Public contract – `__init__.py` re-export is assumed but not shown.**
   *Bundle section:* Architecture bullet 5 ("the package __init__ re-exports the public names") and Consumers (`src/mathregen/__init__.py`).
   *Problem:* The bundle says `__init__.py` should re-export `nth_prime`, but provides no code for it. It is ambiguous whether this module should do anything to facilitate that (e.g., define `__all__`) or whether the package maintainer handles it separately.
   *Module's choice:* Defines no `__all__`; relies on the package author writing the appropriate import in `__init__.py`.

9. **Convention – Python >= 3.13 is stated but never exercised.**
   *Bundle section:* Architecture bullet 3 ("Python >= 3.13").
   *Problem:* The bundle specifies a minimum version that supports features like `type` statement, pattern matching improvements, etc., but gives no guidance on whether the implementation should use any 3.13-specific syntax or features (e.g., `type` aliases for annotations). It is unclear if this constraint merely sets a floor or also implies certain style choices.
   *Module's choice:* Uses only long-stable Python features (basic control flow, f-strings); nothing version-gated beyond what any modern Python supports.

10. **Intent PRI-2 – "no prime lies between nth_prime(n) and nth_prime(n+1)" is stated as an invariant but no mechanism enforces it at the type level.**
    *Bundle section:* Intent PRI-2.
    *Problem:* The invariant describes a mathematical property of the function's output sequence, not something checkable at runtime within a single call. It is ambiguous whether this should be enforced by caching/continuation (impractical for unbounded indices) or merely guaranteed by correctness of the algorithm.
    *Module's choice:* Relies on the correctness of `_is_prime` and the counting loop; no runtime enforcement beyond what falls out naturally from scanning candidates in order.

11. **Public contract – the Examples block imports `from mathregen.primes import nth_prime`.**
    *Bundle section:* Public contract (Examples block).
    *Problem:* The example assumes the package is installed and importable by its canonical name, but does not show how to run the example or whether a fallback local import should be provided. If someone runs the file directly (`python primes.py`), the import will fail.
    *Module's choice:* Reproduces the import path verbatim from the contract; no fallback is added.

12. **Durable evaluations – `test_every_result_is_prime_and_no_prime_is_skipped` assumes strict ordering.**
    *Bundle section:* Durable evaluations, test function body: `assert prime > last`.
    *Problem:* The test implicitly requires that consecutive calls to `nth_prime` with increasing arguments return strictly increasing values. This is a consequence of PRI-2 but is not stated as an explicit contract requirement on the function itself (the docstring only says "Return the n-th prime number"). If the implementation cached or had any state, reordering could matter — though the bundle says "without state."
    *Module's choice:* The stateless scanning approach naturally produces strictly increasing results for increasing `n`; no special mechanism is needed.

13. **Architecture – "convention: arguments and results are Python ints; no floating-point arithmetic" vs. internal implementation.**
    *Bundle section:* Architecture bullet 4 and Provenance (integers-only).
    *Problem:* The convention says "no floating-point arithmetic," but the module uses `i * i <= n` as a loop condition, which is integer multiplication — fine. However, if someone were to implement a sieve using `math.isqrt` or `int(n**0.5)`, that would involve floating point. The bundle does not clarify whether this convention applies only to inputs/outputs or also to internal computation strategies.
    *Module's choice:* All arithmetic is integer-only; the loop bound uses `i * i <= n` rather than any floating-point square root.
