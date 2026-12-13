# Ambiguity / silence / contradiction register for `fibonacci.py`

1. **Bundle: Architecture — "allowed, what `fibonacci` may import: nothing inside the package"** vs **"depends_on … : nothing inside the package"**  
   *Problem:* The two bullet points say different things ("nothing inside the package" is repeated verbatim under both keys, but the labels differ), so it is unclear whether they are two distinct constraints or a duplicated line. Neither says what may be imported from outside the package (standard library? nothing at all?).  
   *Module's choice:* The module imports nothing whatsoever, which satisfies every reading of the constraint.

2. **Bundle: Architecture — "convention: one module per function; the package `__init__` re-exports the public names"** vs **"Consumers: `src/mathregen/__init__.py` (code): re-exports fibonacci"**  
   *Problem:* The bundle is silent on whether this file itself should also define `__all__`, and on what exactly the `__init__` re-export looks like. Since I cannot see or write `__init__.py`, the module has to decide only its own surface.  
   *Module's choice:* Defines exactly one public name, `fibonacci`, with no `__all__`; the re-export is left entirely to `__init__.py`.

3. **Bundle: Architecture — "open choice: the algorithm (iteration or fast doubling; trial division or a sieve)"**  
   *Problem:* The bundle explicitly leaves the algorithm open and even mentions an irrelevant alternative ("trial division or a sieve", which belongs to the primes unit). No guidance is given on what performance characteristics are expected for large `n`.  
   *Module's choice:* Simple iteration with two accumulators (`a, b = 0, 1`), O(n) additions. Chosen because it is exact by construction (satisfies FIB-2 without any cleverness) and the bundle rates pace as "fast".

4. **Bundle: Architecture — "open choice: private helpers and their names"**  
   *Problem:* The bundle says helpers may exist but does not name any or prescribe a count. It is ambiguous whether the author expects at least one helper (e.g. for type checking) or none.  
   *Module's choice:* No private helpers; all logic lives inline in `fibonacci`.

5. **Bundle: Architecture — "open choice: the wording of error messages"**  
   *Problem:* The bundle leaves error-message text open but still expects specific exception types (FIB-3). It is ambiguous whether any particular format or prefix is required by downstream consumers.  
   *Module's choice:* Writes its own f-string messages (`"n must be an int, got …"` and `"n must be non-negative, got …"`), matching the style of the type-check but not copying any prior implementation.

6. **Bundle: FIB-3 — `bool` rejection strategy**  
   *Problem:* The bundle says a `bool` raises `TypeError`, but does not say whether this should be implemented by an explicit check or falls out naturally from `isinstance(n, int)` (since `bool` is a subclass of `int` in Python). It is ambiguous whether subclasses of `int` other than `bool` (e.g. numpy integers) should also be rejected.  
   *Module's choice:* Uses `type(n) is not int`, which rejects **every** non-exact-type, including all `int` subclasses (`bool`, arbitrary custom subclasses). This is stricter than `isinstance` but matches the test suite and the stated intent.

7. **Bundle: FIB-3 — "a `float` with an integral value such as `3.0`"**  
   *Problem:* The bundle lists this as something that must raise `TypeError`, implying a strict type check, but does not explicitly say whether `int` subclasses should also be rejected or only the specific types named in the examples. This is ambiguous about the exact boundary of "not an int".  
   *Module's choice:* Same as item 6 — `type(n) is not int` draws the line at the built-in `int` type itself, rejecting all others uniformly.

8. **Bundle: Public contract (docstring) vs Implementation — docstring wording**  
   *Problem:* The bundle provides a complete public-contract docstring including an Examples block. It is ambiguous whether the implementation must reproduce that docstring verbatim or may rephrase it. A regeneration could legitimately rewrite the prose while preserving semantics.  
   *Module's choice:* Reproduces the contract docstring essentially verbatim, since it was provided as the authoritative specification and there is no reason to deviate.

9. **Bundle: Public contract — Examples block import path**  
   *Problem:* The example in the contract uses `from mathregen.fibonacci import fibonacci`, which assumes the package is installed under the name `mathregen`. It is ambiguous whether the module should also work if imported as a bare top-level module during development.  
   *Module's choice:* The docstring keeps the `mathregen.fibonacci` path (matching the contract); the code itself has no import-time dependency on the package name, so it works either way at runtime.

10. **Bundle: FIB-2 — "exact for every index, however large"**  
    *Problem:* The bundle says results must be exact for arbitrarily large indices but does not specify whether there should be any upper-bound check (e.g. against memory or time limits). It is ambiguous whether `fibonacci(10**9)` should raise an error or simply take a very long time.  
    *Module's choice:* No upper bound; the function will run as long as needed, consistent with "however large".

11. **Bundle: Durable evaluations — no test for the exact return type of `fibonacci(0)`**  
    *Problem:* The tests check `type(fibonacci(200)) is int` but not `type(fibonacci(0))`. It is ambiguous whether the zero case must also be guaranteed to return a plain `int` (it does, trivially, since `a = 0` and the loop runs zero times).  
    *Module's choice:* Returns the literal `0`, which is an `int`; no special handling needed.

12. **Bundle: Consumers — "scripts/table.py prints the first values"**  
    *Problem:* The bundle lists a consumer script but does not specify how many values it prints, what format it uses, or whether any additional public API (e.g. an iterable) is expected from this module. It is ambiguous whether `fibonacci` should also support iteration or slicing.  
    *Module's choice:* Exposes only the single function; any table generation is left to the consumer script.
