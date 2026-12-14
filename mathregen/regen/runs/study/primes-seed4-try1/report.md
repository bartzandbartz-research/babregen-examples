# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — "one module per function"**

   The convention says *"one module per function"*, yet the implementation introduces a private helper `_is_prime`. If the convention were taken literally, no second function—public or private—would exist anywhere. The module's choice is to treat the convention as applying only to **public** functions: `nth_prime` gets its own module (`primes.py`), while `_is_prime` lives alongside it as a private implementation detail.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**

   The bundle explicitly leaves open whether there should be any private helper, what it does, and what it is called. The module introduces exactly one: `_is_prime(n)`, performing trial division up to √n with a 6k ± 1 optimisation. No other helper (e.g. a sieve or an `is_odd` predicate) appears.

3. **Bundle section: Architecture — "open choice: the algorithm"**

   The bundle lists four possible strategies (iteration, fast doubling, trial division, a sieve) without committing to one. The module chooses **trial division with 6k ± 1 wheel factorisation**: candidates step through 2 → 3 → skip evens and multiples of 3, then advance by 6 checking `i` and `i + 2`.

4. **Bundle section: Architecture — "open choice: the wording of error messages"**

   The bundle does not specify what the `TypeError` or `ValueError` messages should say. The module chooses to embed both the expected type and the actual type name in the `TypeError` message (`f"n must be an int, got {type(n).__name__}"`) and the minimum value together with the offending argument in the `ValueError` message (`f"n must be at least 1, got {n}"`).

5. **Bundle section: Architecture — "allowed / depends_on: nothing inside the package"**

   Both the architecture bullet and the convention line state that this module may import nothing from inside the package. This is unambiguous for imports but leaves open whether `__init__.py` should re-export `nth_prime`. The bundle's Consumers section confirms it does, so no choice is made here—the module simply exposes `nth_prime` as a top-level name and expects `__init__.py` to pick it up.

6. **Bundle section: Intent PRI-3 / Provenance — "integers-only" vs. `bool`**

   The provenance decision says *"The functions accept an int and refuse everything else with TypeError, also a bool."* Because Python's type hierarchy makes `isinstance(True, int)` return `True`, the bundle never spells out the ordering of checks needed to reject `bool`. The module places the `isinstance(n, bool)` check **before** the general `isinstance(n, int)` check so that booleans are caught first.

7. **Bundle section: Intent PRI-3 — float with integral value (`3.0`)**

   The intent explicitly mentions that a `float` with an integral value such as `3.0` must raise `TypeError`. This is handled naturally by the single `not isinstance(n, int)` check (since `isinstance(3.0, int)` is `False`). No special-case float logic is needed, but the bundle could have been clearer that a simple type check suffices—instead it reads as though floats might need dedicated handling alongside `bool`.

8. **Bundle section: Public contract — Examples block**

   The example in the docstring prints a list of ten primes via `[nth_prime(n) for n in range(1, 11)]` but never shows the expected output. A reader (or an automated doctest runner) cannot verify correctness from the block alone. The module leaves the example exactly as given, trusting that the evaluation tests cover correctness.

9. **Bundle section: Architecture — "Pace: fast"**

   The word *fast* is ambiguous. It could mean runtime performance of `nth_prime` for large indices, or it could refer to the pace of the regeneration process itself (i.e., write quickly). The module does not add any caching, memoisation, or sieve-based approach that would favour throughput over simplicity; it uses a straightforward incremental scan with trial division.

10. **Bundle section: Intent PRI-2 — "no prime lies between `nth_prime(n)` and `nth_prime(n + 1)`"**

    This invariant is stated as an *invariant* of the function, but it is actually a property that emerges from correct sequential enumeration. The bundle never says whether the implementation should guarantee this through its search strategy (e.g., by enumerating every integer in order) or merely assert it post-hoc. The module's choice is to enumerate candidates sequentially starting at 2 and incrementing by 1, which naturally satisfies the invariant without any additional check.

11. **Bundle section: Intent PRI-3 — error for `n < 1`**

    The intent says "An index below 1 raises `ValueError`." This covers 0, negative integers, but is silent on whether extremely large values of `n` should be accepted or rejected (e.g., a memory/time concern). The module imposes no upper bound: it will attempt to compute the n-th prime for any positive integer `n`, which may hang or exhaust memory for very large `n`.

12. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**

    This convention is stated globally but only applies to this module's own arithmetic. The bundle does not discuss whether the *evaluation* helpers (e.g., `has_divisor` in the test file) also follow it, or whether external callers might pass numpy integers that satisfy `isinstance(x, int)` on some platforms. The module uses a strict `isinstance(n, int)` check, which would reject `numpy.int64` on most Python installations (since `numpy.int64` is not a subclass of the builtin `int`).

13. **Bundle section: Public contract — docstring says "Raises: TypeError"**

    The contract's docstring lists two separate conditions for `TypeError`: *"If `n` is not an `int`, or is a `bool`."* This phrasing could be read as though the bool case were distinct from (and additional to) the general non-int case, rather than being a special sub-case that requires an earlier check. The module treats them as two branches of the same validation: first reject `bool`, then reject any other non-`int`.

14. **Bundle section: Architecture — "open choice" list completeness**

    The bundle lists three open choices (algorithm, private helpers, error wording) but does not mention several decisions that an implementer must make: whether to use a cache or sieve for repeated calls, whether the function should be pure/stateless across invocations, and what time complexity is acceptable. The module chooses **statelessness** (no caching between calls), consistent with the Purpose section's *"one public function without state."*
