# Ambiguity / silence / contradiction register for `fibonacci.py`

1. **Bundle §"Architecture — open choice: the algorithm"**  
   *Problem:* The bundle explicitly leaves iteration vs. fast doubling (and even trial division or a sieve, which are irrelevant here) as an open choice. It constrains only that recursion depth must not grow with `n` (FIB-4).  
   *Module's choice:* Simple iterative loop (`for _ in range(n): a, b = b, a + b`). O(n) time, O(1) space, no recursion.

2. **Bundle §"Architecture — open choice: private helpers and their names"**  
   *Problem:* The bundle says there may be private helpers but does not say what they are called or whether any exist at all.  
   *Module's choice:* No private helper is defined; the entire algorithm lives inside `fibonacci`.

3. **Bundle §"Architecture — open choice: the wording of error messages"**  
   *Problem:* The bundle mandates that a `TypeError` and a `ValueError` are raised (FIB-3) but leaves message text free.  
   *Module's choice:* `"n must be an int, got {type(n).__name__!r}"` for the type error; `"n must be non-negative, got {n}"` for the value error.

4. **Bundle §"Intent FIB-3" vs. `type()` check — subclass handling**  
   *Problem:* The bundle says "An index that is not an `int` raises `TypeError`; this includes `bool`, and a `float` with an integral value such as `3.0`." It does **not** say whether `int` subclasses (e.g., a custom class inheriting from `int`) should be accepted or rejected. The evaluations only test built-in non-int types, so they pass either way.  
   *Module's choice:* Strict identity check (`type(n) is not int`). Any subclass of `int`, no matter how well-behaved, raises `TypeError`. This is the most restrictive reading: "is an `int`" means exactly `int`, never a subclass.

5. **Bundle §"Intent FIB-3" — order of validation**  
   *Problem:* The bundle lists both the negative-index check and the non-int-type check but does not prescribe which fires first when both could apply (e.g., if someone passes a bool, `True` is also ≥ 0). In practice a bool is caught by the type guard before the value guard can run.  
   *Module's choice:* Type check first (`type(n) is not int`), then value check (`n < 0`). This means a non-int never reaches the comparison and cannot cause an unexpected error from `<`.

6. **Bundle §"Purpose" — "one public function without state"**  
   *Problem:* The phrase "without state" could mean (a) no module-level mutable state, or (b) the function must be pure / have no side effects. The bundle does not distinguish.  
   *Module's choice:* Interpreted as (a): there is no module-level mutable variable; the function uses only local variables and returns a value.

7. **Bundle §"Architecture — convention: one module per function"**  
   *Problem:* This implies the package `__init__.py` re-exports public names, but the bundle provides no content for `__init__.py`, so its exact form is unknown. The module file itself cannot control this.  
   *Module's choice:* The module defines exactly one public name (`fibonacci`) and imports nothing, making it trivially re-exportable from any `__init__.py`.

8. **Bundle §"Architecture — convention: Python >= 3.13"**  
   *Problem:* The bundle pins a minimum Python version but does not say whether the implementation may use features newer than 3.9 (e.g., `match` statements, `X | Y` type syntax in runtime code).  
   *Module's choice:* Only long-stable constructs are used (`type() is`, f-strings, tuple unpacking). No version-specific feature from ≥ 3.10 is exercised.

9. **Bundle §"Intent FIB-2" — exactness guarantee**  
   *Problem:* The bundle says "The result is an `int` and is exact for every index, however large." It does not state whether there should be a practical upper bound (memory/time) or whether the function must handle arbitrarily large indices.  
   *Module's choice:* No artificial limit is imposed; the loop runs for exactly `n` iterations regardless of how large `n` is. The only constraint on very large `n` is available memory and time, which are not addressed in code.

10. **Bundle §"Public contract" — docstring wording**  
    *Problem:* The bundle provides a complete docstring (including the Examples block) as part of the "public contract." It is unclear whether this docstring must be reproduced verbatim or may be paraphrased.  
    *Module's choice:* The module reproduces the docstring from the public contract essentially verbatim, preserving all sections (`Args`, `Returns`, `Raises`, `Examples`) and their wording.

11. **Bundle §"Intent FIB-4" — recursion limit**  
    *Problem:* The bundle says "An implementation that calls itself once for each index exceeds the recursion limit of Python near index 1000." It does not specify whether memoisation (e.g., `functools.lru_cache`) combined with raising the recursion limit would be acceptable, or whether a non-recursive approach is required.  
    *Module's choice:* A purely iterative loop is used; no recursion of any kind appears, so the question is moot.

12. **Bundle §"Architecture — `allowed` / `depends_on`: nothing inside the package"**  
    *Problem:* The bundle says the module may import "nothing inside the package." It does not explicitly say whether imports from the standard library are allowed (e.g., `functools`, `sys`).  
    *Module's choice:* No imports at all, including no standard-library imports. This is consistent with the algorithm needing none and with the bundle's statement that `[project].dependencies stays empty`.
