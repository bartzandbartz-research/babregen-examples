# Ambiguities, silences, and contradictions in the bundle

1. **Bundle section: Architecture — "open choice: the algorithm"**  
   **Problem:** The bundle leaves the algorithm open (iteration vs. fast doubling). For very large `n` (e.g., millions), iterative addition is O(n) while fast doubling is O(log n). The module must pick one without guidance on expected input bounds or performance requirements beyond "fast."  
   **Module's choice:** Simple iterative loop (`for _ in range(n): a, b = b, a + b`). This is the most straightforward and correct approach for arbitrary-precision integers. It satisfies all invariant tests but will be slow for extremely large `n`. No mention of optimization or caching.

2. **Bundle section: Architecture — "open choice: private helpers and their names"**  
   **Problem:** The bundle says this is an open choice, implying there might be a reason to have private helpers (e.g., if using fast doubling or memoization). However, the public contract shows only one function with no indication that helpers are expected or forbidden.  
   **Module's choice:** No private helpers at all. The entire logic lives in `fibonacci`. This is valid per the open choice but means there is no room for optimization without changing the module structure.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**  
   **Problem:** The bundle explicitly leaves error message wording as an open choice, yet provides no guidance on whether tests check message content (they don't in the durable evaluations shown). Different implementations could produce very different messages.  
   **Module's choice:** Specific f-string messages: `f"n must be an int, not {type(n).__name__}"` for TypeError and `f"n must not be negative, got {n}"` for ValueError. These are clear but entirely arbitrary choices among infinite possibilities.

4. **Bundle section: Intent FIB-3 — "this includes bool"**  
   **Problem:** The intent says `bool` should raise `TypeError`, but Python's type system treats `bool` as a subclass of `int`. A naive `isinstance(n, int)` check would pass for `True` and `False`. The bundle does not specify the order or mechanism of checks—only that bool must be rejected.  
   **Module's choice:** Explicitly checks `isinstance(n, bool)` before checking `isinstance(n, int)`, raising TypeError with a specific message for bool. This is correct but relies on check ordering; if the order were reversed, bool would pass silently.

5. **Bundle section: Intent FIB-3 — "a float with an integral value such as 3.0"**  
   **Problem:** The intent says floats (even integral ones) should raise TypeError, but does not specify whether this is checked by type name, `isinstance`, or some other mechanism. The durable test includes `1.0` and `2.5` but the intent text mentions "a float with an integral value" as a specific concern, suggesting it might be easy to miss.  
   **Module's choice:** Uses `not isinstance(n, int)` which catches all non-int types including floats. This is correct and simple but means the error message will say `"n must be an int, not float"` for both `1.0` and `2.5`, giving no indication that integral vs. non-integral floats are treated identically (which they should be).

6. **Bundle section: Architecture — "convention: Python >= 3.13"**  
   **Problem:** The bundle specifies Python >= 3.13 but the module uses no features specific to that version. It's unclear whether any 3.13-specific behavior (e.g., new type syntax, improved error messages) was expected or considered.  
   **Module's choice:** Uses only basic Python syntax available since well before 3.13. The `type(n).__name__` pattern works in all versions. No modern features are used that would break on older interpreters, despite the stated convention.

7. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**  
   **Problem:** This is stated as a convention but not enforced by the bundle beyond FIB-3's type checking. The module could theoretically use `math.sqrt(5)` internally (which would be float) and still pass tests for small values. The bundle says "no floating-point" but doesn't specify how to verify this or whether intermediate computation matters if the final result is int.  
   **Module's choice:** Uses only integer addition (`a, b = b, a + b`). No floats appear anywhere in the function body. This satisfies both the letter and spirit of the convention.

8. **Bundle section: Public contract — docstring Examples block**  
   **Problem:** The docstring shows an example that prints `[fibonacci(n) for n in range(10)]` but doesn't state what the expected output is. A reader cannot verify correctness from the docstring alone without knowing the sequence definition. The bundle says "live ```{python} Examples block" but provides no expected output annotation.  
   **Module's choice:** Copies the example verbatim from the public contract. It will print `[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]` when executed, but this is not stated in the docstring itself.

9. **Bundle section: Provenance "indexing-conventions"**  
   **Problem:** The provenance explains why fibonacci counts from 0 while primes count from 1, and references a README that states both conventions. However, the module's docstring must convey this to callers who don't read the README. The bundle doesn't specify how much explanation of the indexing convention belongs in the function docstring vs. package-level documentation.  
   **Module's choice:** The docstring says "counted from ``fibonacci(0) == 0``" and shows the sequence starting with 0, but does not mention that other functions in the package might use different conventions or explain why this convention was chosen over alternatives.

10. **Bundle section: Intent FIB-2 — "exact for every index, however large"**  
    **Problem:** The invariant says results are exact for "every index, however large" but provides no upper bound, performance expectation, or memory constraint. An iterative approach works correctly for any `n` but may be impractically slow for very large values (e.g., n = 10^9). The bundle gives no guidance on acceptable time/space complexity.  
    **Module's choice:** Simple iteration with no optimization. This is correct (Python integers are arbitrary precision) but has O(n) time complexity. For n = 1,000,000 this would take noticeable time; for n = 10^9 it would be infeasible. The bundle does not indicate whether such large values need to be supported efficiently.

11. **Bundle section: Architecture — "this unit may import: nothing inside the package"**  
    **Problem:** This is stated twice with slightly different wording ("fibonacci may import from" and "this unit may import"). It's unclear if these are two separate constraints or a redundant statement of the same rule. More importantly, it says nothing about whether standard library imports are allowed beyond what's implied by "standard library only."  
    **Module's choice:** Imports nothing at all—not even `__future__` annotations or typing constructs. The type hints use built-in `int` which requires no import. This is the most restrictive interpretation (no imports of any kind).

12. **Bundle section: Durable evaluations — test_a_large_value_is_an_exact_int**  
    **Problem:** The test checks `fibonacci(200)` against a specific value and asserts `type(fibonacci(200)) is int`. However, the bundle doesn't specify whether intermediate values during computation must also be exact ints or only the final result. An implementation using floats internally might pass all tests for small values but fail FIB-2's invariant for large n.  
    **Module's choice:** All intermediate values are Python ints (initialized as `0` and `1`, computed via integer addition). The type is guaranteed to be int throughout, satisfying both the final result check and the underlying principle of exactness.

13. **Bundle section: Consumers — "scripts/table.py prints the first values"**  
    **Problem:** The bundle lists consumers that must keep working but provides no information about what "the first values" means (how many? from which index?) or whether table.py relies on any specific behavior beyond the public contract. If fibonacci had side effects or state, this could matter, but it doesn't.  
    **Module's choice:** The function is pure and stateless with no side effects. Any consumer can call it repeatedly without concern about ordering, mutation, or hidden state. This satisfies all potential consumers by construction.

14. **Bundle section: Public contract — type annotation `n: int`**  
    **Problem:** The signature annotates `n` as `int`, but Python's type system considers `bool` a subtype of `int`. A caller could pass `True` and it would satisfy the type annotation, yet FIB-3 requires rejecting it. The bundle doesn't specify whether this should be enforced at runtime (it is, per tests) or whether the type annotation should be more restrictive.  
    **Module's choice:** Uses `n: int` as specified in the public contract but adds a runtime check that rejects bool before accepting any int. The type annotation is technically incomplete (doesn't exclude bool) but matches the stated signature exactly.

15. **Bundle section: Architecture — "convention: Google-style docstring"**  
    **Problem:** The bundle requires Google-style docstrings with live examples, but doesn't specify whether all sections (Args, Returns, Raises, Examples) are mandatory or optional for this simple function. It also doesn't clarify whether the example must be executable in isolation or only within the package context.  
    **Module's choice:** Includes all standard Google-style sections (Args, Returns, Raises, Examples). The example imports from `mathregen.fibonacci` which assumes the package is installed or on the path—it won't work as a standalone snippet without that context.

16. **Bundle section: Intent FIB-1 — "An implementation that picks the other one is off by one index for every caller"**  
    **Problem:** The reason text warns about two conventions but doesn't specify what happens at the boundary—does fibonacci(-1) raise ValueError, return None, or something else? The durable test checks negative indices raise ValueError, but the intent section focuses on the 0-vs-1 starting convention rather than negative handling.  
    **Module's choice:** Negative indices raise ValueError with message `f"n must not be negative, got {n}"`. This is consistent with the tests and prevents silent off-by-one errors from propagating, but the bundle doesn't explicitly state that negative values are invalid—it only implies it through the test.

17. **Bundle section: Durable evaluations — no performance or stress test**  
    **Problem:** The durable evaluations check correctness for specific values (0-200) and type errors, but include no benchmarking, timing assertions, or large-input tests that would reveal algorithmic inefficiency. An O(n²) implementation could pass all tests while being practically useless for large n.  
    **Module's choice:** O(n) iterative approach with no caching or optimization. This passes all shown tests and is reasonable for moderate inputs but has no performance guarantees for the "however large" claim in FIB-2.

18. **Bundle section: Architecture — "the package __init__ re-exports the public names"**  
    **Problem:** The bundle says `__init__.py` re-exports public names, but doesn't specify whether fibonacci.py itself should define `__all__`, use relative imports internally, or follow any particular export pattern. The module file shown has no `__all__`.  
    **Module's choice:** Defines only the one public function with no `__all__` declaration. This relies entirely on the package's `__init__.py` to control what is exported, which is consistent with "one module per function" but means the module itself doesn't declare its own public API boundary.

19. **Bundle section: Provenance — "assumes: callers read the README or the docstring before they index"**  
    **Problem:** This assumption places responsibility on callers to understand the indexing convention, but provides no mechanism to help them do so at runtime. A caller who assumes 1-based indexing will get wrong results silently for fibonacci(1) (getting 1 instead of expecting the first nonzero value).  
    **Module's choice:** The docstring clearly states "counted from ``fibonacci(0) == 0``" but there is no runtime warning, deprecation path, or alternative function that uses a different convention. Callers must read documentation to avoid errors.

20. **Bundle section: Intent FIB-3 — silent rejection vs. explicit error**  
    **Problem:** The reason text says "A silent result for fibonacci(True) or fibonacci(3.0) hides a mistake of the caller" but doesn't specify whether the error should be raised eagerly (at call time, which it is) or lazily (e.g., through a proxy object that warns on use). The bundle assumes eager rejection without discussing alternatives.  
    **Module's choice:** Raises TypeError immediately when called with an invalid type. This is the simplest and most Pythonic approach but means errors are discovered at runtime rather than through static analysis or earlier validation.
