# Ambiguities, silences, and contradictions in the bundle, and choices made by `primes.py`

---

1. **Bundle § Architecture – "open choice: private helpers and their names"**  
   **Problem:** The module defines two private helpers (`_is_prime`, `_next_prime`) but the bundle says nothing about whether they should exist, how many there should be, or what they do. An implementation could use a sieve, memoization, or inline everything into `nth_prime`.  
   **Choice:** The module introduces `_is_prime` (trial division up to √n) and `_next_prime` (increment-and-test). Neither is called from public code; in fact `_next_prime` is never called at all.

2. **Bundle § Architecture – "open choice: the algorithm"**  
   **Problem:** The bundle leaves the primality / prime-searching algorithm entirely open, yet different algorithms have very different performance characteristics for large indices (e.g., `nth_prime(1000)` must work). A sieve of Eratosthenes with a dynamic bound would be asymptotically better than repeated trial division.  
   **Choice:** The module uses naive trial division in `_is_prime` and linear scanning in `nth_prime`. This is correct but slow for large n; the bundle's "fast" pace remark does not constrain this choice.

3. **Bundle § Architecture – "open choice: the wording of error messages"**  
   **Problem:** The bundle specifies that a non-int raises `TypeError` and an index < 1 raises `ValueError`, but says nothing about the message text. Tests only check the exception type, not the message.  
   **Choice:** The module writes its own ad-hoc f-string messages (e.g., `"n must be an int, not bool (got {n!r})"`). No style convention is established beyond this single function.

---

4. **Bundle § PRI-3 – upper bound on `n`**  
   **Problem:** The bundle does not state whether very large values of `n` are in scope or what the expected performance ceiling is. A caller passing `nth_prime(10_000_000)` would stall with the current algorithm. There is no documented maximum index.  
   **Choice:** No upper-bound check is added; any positive `int` is accepted, and performance degrades as O(n · √p) where p is the n-th prime.

---

5. **Bundle § PRI-3 – non-finite floats (`float('inf')`, `float('nan')`)**  
   **Problem:** The bundle says a float with an integral value such as `3.0` must raise `TypeError`. It does not discuss NaN or infinity, which are floats but have no meaningful integer comparison. In Python, `float('inf') < 1` is `False`, so if the type guard were ever removed these values would silently enter the algorithm.  
   **Choice:** The module rejects every non-`int` (including all floats) via a single `isinstance(n, int)` check after the bool guard. This incidentally covers NaN and infinity but the bundle never mentions them.

---

6. **Bundle § PRI-3 – subclasses of `int`**  
   **Problem:** The bundle says "an index that is not an `int` raises `TypeError`" but does not clarify whether `int` *subclasses* (e.g., a custom class inheriting from `int`, or NumPy's `numpy.int64`) should be accepted. The test suite uses only built-in types.  
   **Choice:** The module uses `isinstance(n, int)`, which accepts subclasses of `int`. This is the standard Python convention but was never stated in the bundle.

---

7. **Bundle § Public contract – negative infinity or unbounded index**  
   **Problem:** The docstring says "an ``int`` of at least 1" but there is no documented behaviour for astronomically large indices. The function will hang, not raise. The bundle does not discuss whether this should be treated as an error or a performance limitation.  
   **Choice:** No guard is added; the function simply runs until it finds the n-th prime, which may take unbounded time and memory.

---

8. **Bundle § Architecture – "convention: one module per function"**  
   **Problem:** The bundle says "one module per function" yet the module contains three functions (`nth_prime`, `_is_prime`, `_next_prime`). Presumably private helpers are exempt, but this is never stated explicitly. If the convention were strict, each helper would live in its own file.  
   **Choice:** Private helpers co-locate with the public function. The bundle's convention is interpreted as "one *public* function per module."

---

9. **Bundle § Architecture – `__init__.py` re-export**  
   **Problem:** The bundle says "the package `__init__` re-exports the public names" and lists `src/mathregen/__init__.py` as a consumer, but this file is not part of the module under regeneration. It is unclear whether the regenerated code should create or update it.  
   **Choice:** The module does nothing about `__init__.py`; that responsibility lies elsewhere.

---

10. **Bundle – no mention of thread safety, caching, or memoization**  
    **Problem:** The bundle says "the module is one public function without state," but doesn't discuss whether a cache (e.g., an LRU or a growing list) would be acceptable for performance. A caller invoking `nth_prime` repeatedly with increasing indices could benefit from incremental computation.  
    **Choice:** No caching; every call starts the search from scratch.

---

11. **Bundle § Architecture – "Python >= 3.13"**  
    **Problem:** The bundle pins Python ≥ 3.13 but the module uses no features specific to that version (no `type` statement, no pattern matching on data classes, etc.). It would run identically on Python 3.9+. The bundle does not clarify which new-features are expected or whether any should be used.  
    **Choice:** The module uses only syntax and semantics available since Python 3.x in general (type hints in signatures, f-strings). No version-specific feature is leveraged.

---

12. **Bundle – `__all__` not specified**  
    **Problem:** The bundle says the package re-exports public names but does not specify whether the module itself should define `__all__`. Without it, `from mathregen.primes import *` would export all non-underscore names (only `nth_prime`, which happens to be correct by accident).  
    **Choice:** No `__all__` is defined in the module.

---

13. **Bundle § Architecture – "import nothing outside depends_on" / "`[project].dependencies stays empty"`**  
    **Problem:** The bundle says no external dependencies, but does not clarify whether standard-library imports are allowed (e.g., `math.isqrt` for a faster trial-division bound). It only forbids *package* imports and third-party packages.  
    **Choice:** The module imports nothing at all—not even from the standard library—avoiding any ambiguity about what "nothing" means.

---

14. **Bundle – no specification of behaviour when `n` is a valid int but computation overflows or exhausts memory**  
    **Problem:** For very large `n`, the search loop runs indefinitely. The bundle does not specify whether an implementation should impose a timeout, raise after a certain number of iterations, or simply trust that the caller will not pass absurd values.  
    **Choice:** No guard; the function trusts the caller and loops until it finds the answer.

---

15. **Dead code in `_next_prime`**  
    **Problem:** The bundle says nothing about dead code or unreachable branches. The function `_next_prime` contains a guard (`if candidate == 4: return 2 if False else 3`) that is both unreachable (candidate starts at `after + 1`, and when `after = 3`, candidate is 4, but the branch returns 3—which is *not* greater than `after`) and nonsensical. Furthermore, `_next_prime` is never called from any other function in the module.  
    **Choice:** The module includes this dead code with a comment calling it "unreachable." It appears to be an artefact of generation rather than a deliberate design decision mandated by the bundle.

---

16. **Bundle § PRI-2 – no specification of efficiency for large indices**  
    **Problem:** PRI-2 requires correctness (every result is prime, strictly increasing, no gap) but the test suite only checks up to `nth_prime(79)` and `nth_prime(1000)`. The bundle's "Pace: fast" remark refers to developer productivity, not runtime performance. There is no stated performance requirement for end users.  
    **Choice:** No optimisation beyond the trivial even-number skip in `_is_prime`. The algorithm is O(n · √p_n), which is acceptable for the tested range but poor for large n.

---

17. **Bundle – docstring Examples block has no expected output**  
    **Problem:** The public contract's docstring includes a `{python}` example block that prints a list comprehension, but neither the bundle nor the module states what the expected printed output is (the test file does check it implicitly via `test_the_sequence_starts_at_index_one_with_two`, but the docstring itself has no doctest-style expected value).  
    **Choice:** The module reproduces the example block verbatim from the contract without adding an expected-output annotation.

---

18. **Bundle – `_is_prime` boundary: candidate = 0, negative numbers**  
    **Problem:** The bundle says arguments are Python ints and nothing else; it does not specify what `_is_prime` should do with values < 2 (e.g., 0 or negatives). Since `_is_prime` is private, its contract is entirely an internal choice.  
    **Choice:** `_is_prime` returns `False` for any candidate < 2, which is mathematically correct but undocumented in the bundle.

---

19. **Bundle – order of type checks (bool before int)**  
    **Problem:** The bundle says a bool must raise `TypeError`, and since `bool` is a subclass of `int` in Python, the check for `bool` must precede the check for `int`. The bundle does not explain this ordering requirement or warn implementers about it.  
    **Choice:** The module checks `isinstance(n, bool)` first, then `isinstance(n, int)`, which is the correct order but was an implicit trap in the bundle.

---

20. **Bundle – `_next_prime` semantics vs. `nth_prime` algorithm**  
    **Problem:** The module defines `_next_prime(after)` as "return the smallest prime strictly greater than after," yet `nth_prime` does not use it—instead, `nth_prime` has its own inline loop that calls `_is_prime` directly. The bundle says nothing about whether helpers should be composed or left unused.  
    **Choice:** `_next_prime` is defined but never called; the search logic in `nth_prime` duplicates what `_next_prime` would do (increment candidate, test primality) without delegating to it.
