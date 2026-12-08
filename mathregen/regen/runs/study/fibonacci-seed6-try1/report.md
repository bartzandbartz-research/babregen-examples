# Ambiguities, silences, and contradictions in the bundle

1. **Bundle: Architecture — "open choice: the algorithm"**  
   The bundle lists the algorithm as an open choice ("iteration or fast doubling") but does not specify which to use. The module chooses a simple iterative loop (`for _ in range(n)`), which is O(n) time and O(1) space.

2. **Bundle: Architecture — "open choice: private helpers and their names"**  
   The bundle declares that private helpers are an open choice but does not enumerate what they might be or constrain them. The module chooses to have none; the entire computation lives in the single public function body with no helper at all.

3. **Bundle: Architecture — "open choice: the wording of error messages"**  
   The bundle leaves error-message text unspecified. The module writes its own strings (`"n must be an int, got …"` and `"n must be non-negative, got …"`). No test checks message content, so any wording passes; this is a pure silence.

4. **Bundle: Architecture — "convention: arguments and results are Python ints"** vs. **FIB-3 / tests**  
   The convention line says arguments *are* Python ints (implying the type system enforces it), while FIB-3 explicitly lists `bool` as something that must be refused at runtime. Because `isinstance(True, int)` is `True` in Python, a naive `isinstance(n, int)` check would accept booleans. The module adds an explicit `isinstance(n, bool)` guard *before* the general type check to satisfy FIB-3 and the test suite.

5. **Bundle: Architecture — "this unit may import: nothing inside the package"** vs. **"the package \_\_init\_\_ re-exports the public names"**  
   The architecture says the module imports nothing from the package, while also saying `__init__.py` re-exports it. This is not a contradiction in behaviour but could confuse a reader about whether the module should import its own name from `__init__`. The module imports nothing; the re-export responsibility falls entirely on `__init__.py`, which is outside this file's scope.

6. **Bundle: Public contract docstring — Examples block**  
   The Examples block shows only `[fibonacci(n) for n in range(10)]` with no expected output rendered inline. It is unclear whether the doc-test framework should verify a specific printed result or merely that the code runs without error. The module reproduces the block verbatim from the contract, making no attempt to add an `# Expected:` annotation or assert line.

7. **Bundle: FIB-1 — "An implementation that picks the other one is off by one index for every caller."**  
   The bundle mentions two conventions (0-indexed starting at 0, and 1-indexed starting at 1) but does not state what happens if a caller passes an index from the wrong convention. There is no way to detect this at runtime. The module silently follows the 0-indexed convention; it cannot diagnose a caller who assumes 1-indexing.

8. **Bundle: FIB-3 — "a `float` with an integral value such as `3.0`"**  
   FIB-3 says floats must raise `TypeError`, but does not discuss whether a subclass of `int` (e.g., a custom integer-like type) should be accepted or rejected. The module uses bare `isinstance(n, int)`, which would accept any `int` subclass without complaint; the bundle is silent on this edge case.

9. **Bundle: FIB-3 — "A negative index raises ValueError"**  
   The invariant says only that a *negative* index raises `ValueError`. It does not discuss an upper bound or resource limits for very large indices (e.g., `fibonacci(10**9)` would take a long time with the iterative algorithm). The module imposes no upper limit, consistent with FIB-2's claim of exactness "however large," but the computational cost is unbounded and undocumented.

10. **Bundle: Architecture — "convention: Python >= 3.13"**  
    The bundle targets Python 3.13+, but nothing in the function or its tests relies on any feature newer than Python 3.8 (the walrus operator, structural pattern matching, etc., are not used). It is unclear whether a specific 3.13+ feature was intended to be leveraged (e.g., `type` statement, improved error messages) or whether the version constraint exists for other reasons. The module uses no post-3.8 syntax.
