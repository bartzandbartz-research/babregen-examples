# Ambiguities, silences, and contradictions in the regeneration bundle for `mathregen.primes`

---

1. **Bundle section: Architecture — open choice on algorithm.**
   The bundle says "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)" but mentions *fast doubling*, which is an algorithm specific to Fibonacci numbers and has no meaning for primes. This appears to be copy-pasted from a sibling unit's bundle. The module chooses the Sieve of Eratosthenes with a dynamically computed upper bound, which is a reasonable reading of "a sieve" but leaves the reader guessing whether the mention of fast doubling signals an intended (mis)feature or is simply boilerplate error.

2. **Bundle section: Architecture — convention "no floating-point arithmetic."**
   The bundle states "arguments and results are Python ints; no floating-point arithmetic" as a convention. The module's comments extensively discuss Rosser & Schoenfeld bounds that involve `ln(n)` (natural logarithm), which is inherently floating-point, then repeatedly abandons those ideas in favour of integer-only heuristics based on `bit_length`. The final upper-bound formula `max(15, n * (log2n + log2n // 4 + 1))` uses no floats and satisfies the convention, but the bundle does not specify how to compute a tight enough sieve bound without floating-point arithmetic. The module invents its own heuristic; there is no guarantee it will hold for all possible `n` values (see item 6).

3. **Bundle section: Architecture — open choice on private helpers and their names.**
   The bundle says this is an "open choice," yet the module defines zero private helpers. A sieve implementation could reasonably have extracted a helper such as `_sieve_upper_bound(n)` or `_is_prime(k)`. The silence here means any downstream test that might probe for private helpers (none does in the durable evaluations, but future ones might) has no contract to rely on.

4. **Bundle section: Architecture — open choice on error message wording.**
   The bundle says "open choice: the wording of error messages." The module uses `"n must be an int, got {type(n).__name__!r}"` and `"n must be >= 1, got {n}"`. These are perfectly reasonable but entirely un-contracted; a consumer that parses or tests for specific message text would have no guarantee.

5. **Bundle section: Intent PRI-3 — `bool` rejection.**
   The intent says an index that is not an `int` raises `TypeError`, "this includes `bool`." Python's `isinstance(True, int)` returns `True`, so a naive type check would accept booleans. The module uses `type(n) is not int` which correctly rejects `bool`. However, this also rejects any legitimate subclass of `int` (e.g., an `IntSubclass`). The bundle never discusses whether subclasses should be accepted or rejected; the choice to use strict identity checking (`type(n) is not int`) rather than `isinstance` is implicit and undocumented.

6. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)."**
   The intent demands that no prime is skipped for *any* index, but the bundle provides no upper bound on `n`. The module's heuristic upper limit for the sieve (`max(15, n * (log2n + log2n // 4 + 1))`) may in principle be insufficient for very large `n` because it is not a proven bound — it relies on the rough observation that `bit_length(n)` approximates `log₂(n)`. The module acknowledges this risk with a `RuntimeError("Upper bound was insufficient; this should never happen.")`, but the bundle's intent PRI-2 demands an absolute guarantee. The bundle is silent on what maximum index must be supported, so no algorithm can truly satisfy PRI-2 without an explicit bound on `n` or a provably correct upper-limit formula.

7. **Bundle section: Durable evaluations — test coverage gap.**
   The durable tests check indices 1–10, 100, 1000, and a range up to 80. They never test very large values of `n`. This means the sieve-bound heuristic is never stress-tested against the PRI-2 invariant for extreme inputs. The bundle does not specify a maximum supported index, so the module has no way to know whether its bound formula is adequate.

8. **Bundle section: Public contract — Examples block.**
   The public contract's example prints `[nth_prime(n) for n in range(1, 11)]` but shows no expected output (the code block body ends with `print(...)` and a closing fence). The module's docstring adds the comment `# [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]` which is correct but was invented by the module author; the bundle gave no expected output to match against.

9. **Bundle section: Architecture — "one module per function."**
   The convention says "one module per function," implying that if a second public function were added (e.g., `is_prime`, `prime_counting_function`), it would live in its own file. This is stated as an architectural constraint but has no bearing on the current single-function module; however, it constrains future expansion and is never illustrated with an example for this unit specifically.

10. **Bundle section: Architecture — "allowed" vs "depends_on".**
    The bundle lists both `allowed` (what `primes` may import) and `depends_on` (what this unit may import), each saying "nothing inside the package." These two fields appear redundant for a leaf module, creating ambiguity about whether they serve different purposes in other modules or are simply duplicated. The module imports only `math` from the standard library (inside the function body), which is consistent with either reading but highlights that the bundle never clarifies the distinction between the two fields.

11. **Bundle section: Architecture — "convention: Python >= 3.13, standard library only."**
    The module uses `int.bit_length()` and `math.isqrt`, both available since well before 3.13 (respectively Python 3.1 and 3.8). It does not use any feature specific to 3.13+. The bundle's version floor is therefore untested by this module, creating ambiguity about whether the constraint is a hard requirement or merely aspirational documentation.

12. **Bundle section: Intent PRI-3 — rejection of non-int types.**
    The intent says "a `float` with an integral value such as `3.0`" must raise `TypeError`. The module's check `type(n) is not int` handles this correctly, but the bundle also implies that a `numpy.int64` or similar integer-like type should be rejected (since it is not a Python `int`). The durable tests parametrize with `[1.0, 2.5, "3", None, [1]]` and `(True, False)` for bools but never test numpy integers or other numeric types that might duck-type as int. The module's strict check handles these correctly by accident of the implementation strategy; the bundle does not enumerate which non-`int` types must be rejected beyond the listed examples.

13. **Bundle section: Provenance — "integers-only" decision.**
    The provenance record says "The functions accept an int and refuse everything else with TypeError, also a bool and a float with an integral value." This is clear about rejection but silent about whether `__index__` protocol types (e.g., objects that implement `__index__`) should be accepted or rejected. The module's strict `type(n) is not int` check rejects them; the bundle does not state this explicitly.

14. **Bundle section: Architecture — "open choice: the algorithm" mentions "trial division."**
    Trial division is listed as a viable approach alongside sieve, but trial division would be extremely slow for large `n` (e.g., `nth_prime(1000) == 7919`). The bundle does not discuss performance requirements or maximum supported index size. The module chooses the sieve approach, which is faster, but there was no explicit requirement forcing this choice — a trial-division implementation would also satisfy the durable tests (which only go up to n=1000).

15. **Bundle section: Architecture — "Pace: fast."**
    The bundle says "Pace: fast" and references "durable evaluations" and "clean babregen check," but provides no performance benchmark, timing requirement, or maximum input size. The module's sieve approach is efficient for moderate `n` but uses O(upper) memory where `upper ≈ n * log₂(n)`, which could be problematic for very large `n`. The bundle gives no guidance on whether space complexity matters.

16. **Bundle section: Consumers — `scripts/table.py`.**
    The bundle lists `scripts/table.py` as a consumer that "prints the first values," but provides no specification of what "first values" means, how many to print, or in what format. This is entirely outside the module's contract but represents an unspecified dependency on the function's behaviour for small inputs.

17. **Bundle section: Module docstring — import path.**
    The module's docstring example uses `from mathregen.primes import nth_prime`, which assumes the package is installed as `mathregen`. The bundle says "Write `src/mathregen/primes.py`" but does not specify whether the package name in imports should be `mathregen` or something else during development. The module follows the contract's example verbatim, so this is consistent but relies on the package being properly installed.
