# Ambiguity / silence / contradiction register for `primes.py`

Each item names the bundle section, describes what is missing or contradictory, and states what the module chose to do about it.

---

**1. Architecture – "one module per function" vs. private helpers**

- **Bundle section:** *Architecture*, convention line "convention: one module per function."
- **Problem:** The module contains three functions (`_is_prime`, `_next_prime`, `nth_prime`). If read literally, the convention demands a separate file for each; two of them are private helpers.
- **Choice made:** The module treats the convention as applying to *public* API only and places both private helpers inside the single public module. This is consistent with the other open choice ("private helpers and their names") but contradicts the one-module-per-function rule if that rule were read unconditionally.

---

**2. Architecture – "open choice: the algorithm" vs. performance expectations**

- **Bundle section:** *Architecture* (algorithm left open) and *Purpose* ("Pace: fast").
- **Problem:** The bundle does not specify whether `nth_prime` should use incremental search, a sieve of Eratosthenes, or something more sophisticated, nor what "fast" means quantitatively. An implementation that generates primes one at a time is O(n · √p) in total; a segmented sieve would be faster for large n.
- **Choice made:** Incremental trial division via `_next_prime` and `_is_prime`. Simple and correct but not asymptotically optimal for very large indices.

---

**3. Architecture – "open choice: private helpers and their names"**

- **Bundle section:** *Architecture* (private helpers left open).
- **Problem:** The bundle does not say how many helpers exist, what they are called, or whether any of them should be public. An implementation might inline everything into `nth_prime`, use a sieve helper, cache results, etc.
- **Choice made:** Two private helpers (`_is_prime`, `_next_prime`) with underscore-prefixed names. No caching, no memoization, no module-level state.

---

**4. Architecture – "open choice: the wording of error messages"**

- **Bundle section:** *Architecture* (error-message wording left open) and *PRI-3*.
- **Problem:** PRI-3 mandates `TypeError` for non-int / bool and `ValueError` for n < 1, but says nothing about message content. The module could raise bare exceptions or include detail. Tests only check exception types, not messages.
- **Choice made:** Descriptive f-string messages that name the expected type and include the offending value (e.g., `"n must be an int, got {type(n).__name__!r}"`).

---

**5. PRI-3 / Durable evaluations – `bool` is a subclass of `int`; ordering of checks**

- **Bundle section:** *PRI-3* and the test `test_a_bool_index_raises_type_error`.
- **Problem:** In Python, `isinstance(True, int)` returns `True`. Any implementation that tests `isinstance(n, int)` before testing for `bool` will silently accept booleans. The bundle does not prescribe the order of the two type checks; it only states the requirement.
- **Choice made:** The `isinstance(n, bool)` check is placed *before* the `isinstance(n, int)` check, so that `True`/`False` are caught by the first guard and raise `TypeError`.

---

**6. Architecture – "allowed" says "nothing inside the package"; Purpose says "one public function without state"**

- **Bundle section:** *Architecture* (`allowed`) and *Purpose*.
- **Problem:** The bundle says the module may import nothing inside the package, yet also says `__init__.py` re-exports the public names. There is no circular-import risk here, but the silence about whether a module-level constant (e.g., a sieve bound) would count as "state" is ambiguous.
- **Choice made:** No module-level state or constants; everything is computed on demand inside function bodies.

---

**7. Silent – behaviour for `n = 0` vs. negative values of `n`**

- **Bundle section:** *PRI-3*.
- **Problem:** PRI-3 says "An index below 1 raises `ValueError`." The tests exercise `0`, `-1`, and `-100`. The bundle does not distinguish between 0 and negative values; it treats them identically. This is clear enough but worth noting because a reader might expect a different message or exception for 0 (a "boundary" value) vs. clearly invalid negatives.
- **Choice made:** A single `if n < 1: raise ValueError(...)` guard covers all three cases uniformly.

---

**8. Silent – no upper bound on `n` is specified or enforced**

- **Bundle section:** *PRI-3*, *Public contract*.
- **Problem:** The bundle never states whether there should be a maximum index (e.g., to prevent absurd computation). The docstring says "an ``int`` of at least 1" with no upper limit. An implementation could add a guard; another might not.
- **Choice made:** No upper bound is enforced. Any `n ≥ 1` is accepted, and the function will attempt to compute it (subject to Python's arbitrary-precision integers and available time/memory).

---

**9. Silent – no specification of what happens for extremely large `n`**

- **Bundle section:** *Purpose* ("Pace: fast"), *integers-only* provenance entry ("assumes: no caller needs an approximate value for a very large index").
- **Problem:** The bundle acknowledges that very large indices are not expected but never states whether the implementation should document or guard against them. A sieve-based approach would need to decide on a bound; trial division has no such problem but is slow.
- **Choice made:** No special handling for large `n`. The incremental trial-division approach scales as O(n · √(p_n)) in total, which becomes impractical well before n = 10⁶ but imposes no artificial limit.

---

**10. Silent – the `_is_prime` helper does not validate its argument type**

- **Bundle section:** *Architecture* (private helpers left open), *integers-only* provenance entry.
- **Problem:** The bundle says arguments and results are Python ints, but this applies to the public API. Private helpers could defensively check types or trust their caller. The module must decide whether `_is_prime` accepts only `int` or is permissive.
- **Choice made:** `_is_prime` does not perform any type checking; it trusts that its caller passes an `int`. This is safe because the only caller (`_next_prime`) receives its input from the already-validated `nth_prime`.

---

**11. Silent – no specification of thread safety or reentrancy**

- **Bundle section:** *Purpose* ("without state").
- **Problem:** "Without state" could mean "no module-level mutable data" (the module's interpretation) or "safe for concurrent use without locks." The bundle does not clarify which, though the first reading is more natural.
- **Choice made:** No shared state; every call to `nth_prime` recomputes from scratch. This makes the function trivially thread-safe and reentrant by construction.

---

**12. Silent – no caching or memoization of previously computed primes**

- **Bundle section:** *Purpose* ("without state"), *PRI-2*.
- **Problem:** The bundle does not say whether repeated calls should benefit from prior computation (e.g., via `functools.lru_cache` or a module-level list). "Without state" could be read as forbidding caching. An implementation with a cache would violate the stated purpose but might be faster for sequential access patterns.
- **Choice made:** No caching. Each call to `nth_prime(n)` iterates from 2 up to the n-th prime, performing `_next_prime` calls independently of any prior invocation.

---

**13. Silent – no specification of what "no floating-point arithmetic" forbids internally**

- **Bundle section:** *Architecture* convention ("arguments and results are Python ints; no floating-point arithmetic").
- **Problem:** The convention could be read as (a) the function must never use `float` at all, even in intermediate steps or error messages, or (b) only the interface is int-typed but internal implementation is unconstrained. A strict reading would forbid using `%` with a float divisor, or calling `math.sqrt`.
- **Choice made:** The module uses integer arithmetic exclusively (`%`, `*`, comparison). No floating-point values appear anywhere in the computation path.

---

**14. Silent – no specification of whether `_is_prime` should handle negative numbers or 0/1 gracefully vs. raising**

- **Bundle section:** *Architecture* (private helpers left open), *integers-only*.
- **Problem:** The public API validates that `n ≥ 1`, but the private helper `_is_prime` could receive arbitrary values if called by other code in the future. The bundle does not specify whether private helpers should be defensive or trusting.
- **Choice made:** `_is_prime` returns `False` for any value `< 2` (including negatives, 0, and 1) without raising. It is a total function on all integers, making it robust if reused.

---

**15. Silent – no specification of whether the module should export `__all__`**

- **Bundle section:** *Architecture* convention ("the package __init__ re-exports the public names"), *Consumers*.
- **Problem:** The bundle says `__init__.py` re-exports the public name but does not say whether this module should define `__all__`. Without it, `from mathregen.primes import *` would also export `_is_prime` and `_next_prime` (though underscore names are conventionally excluded by `import *`).
- **Choice made:** No `__all__` is defined. The private helpers use the leading-underscore convention to signal they are not part of the public API, relying on Python's default behaviour for wildcard imports.
