# Ambiguities, silences, and contradictions in the bundle for `mathregen.primes`

---

1. **Bundle section: Architecture — "open choice: private helpers and their names"**
   The bundle explicitly leaves helper design open but does not specify whether a helper should exist at all, what it should be called, or how many there should be. The module introduces one private helper `_is_prime(candidate)` using trial division with 6k±1 wheeling. This is one valid realisation of an unconstrained choice; no other implementation detail (e.g. a sieve) is ruled in or out by the bundle.

2. **Bundle section: Architecture — "open choice: the algorithm"**
   The bundle lists "trial division or a sieve" and "iteration or fast doubling" as open choices without stating any performance ceiling, maximum expected index, or time-complexity requirement. The module chooses naive trial division with 6k±1 wheeling in `nth_prime`, meaning that finding the n-th prime requires scanning every integer from 2 upward and testing each for primality — O(n · √p) overall. For large n this will be very slow; the bundle provides no guidance on when to switch strategies or what acceptable runtime is.

3. **Bundle section: Architecture — "open choice: the wording of error messages"**
   The bundle says nothing about whether error messages should follow any style (prefix, suffix, inclusion of `repr` vs. formatted value). The module uses f-strings with `type(n).__name__!r` for `TypeError` and a plain `{n}` interpolation for `ValueError`. Any other wording would be equally valid per the bundle.

4. **Bundle section: Architecture — "convention: one module per function"**
   This convention says each public function gets its own module, but it does not say whether private helpers must live in separate modules or may share the file with their caller. The module places `_is_prime` in the same `primes.py` as `nth_prime`. If "one module per function" were read strictly to include private functions, this would be a violation; if read as applying only to public API surface, it is fine.

5. **Bundle section: Architecture — convention about `__init__.py`**
   The bundle states that the package `__init__` re-exports public names, and lists `src/mathregen/__init__.py` under "Consumers." However, the task is to write only `primes.py`. It is unclear whether the implementer should also create or modify `__init__.py`, or whether that file already exists. The module makes no attempt to provide or touch `__init__.py`, implicitly assuming it is managed elsewhere.

6. **Bundle section: Intent PRI-3 and Provenance "integers-only" — upper-bound rejection**
   Both PRI-3 and the provenance entry state that non-int types must raise `TypeError`. Neither specifies an upper bound on valid indices or a maximum representable prime. The module silently accepts arbitrarily large `n` values, which may cause unbounded computation time or memory usage. A caller passing `nth_prime(10**9)` would hang indefinitely; the bundle is silent on whether this should be guarded.

7. **Bundle section: Intent PRI-3 — `bool` rejection mechanism**
   The intent says a `bool` must raise `TypeError`, and the module checks `isinstance(n, bool) or not isinstance(n, int)`. However, the order of these checks matters conceptually: in Python, `bool` is a subclass of `int`, so `isinstance(True, int)` returns `True`. The bundle does not specify which check should come first or whether subclasses of `int` (e.g. from third-party libraries using `__index__`) should also be rejected. The module rejects any exact-type mismatch by checking `bool` first and then `not isinstance(n, int)`, but this would still accept custom `int` subclasses that are not `bool`.

8. **Bundle section: Public contract — Examples block**
   The public contract shows an example calling `print([nth_prime(n) for n in range(1, 11)])` but does not include the expected output line (no `# =>` comment). The module's docstring adds `# => [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]`. While this is clearly correct given PRI-1, the bundle itself does not mandate that expected output appear in the example. The module makes a stylistic choice to include it.

9. **Bundle section: Durable evaluations — `has_divisor` helper**
   The test file defines a top-level function `has_divisor(k)` with no leading underscore and no type annotations. It is not clear whether this is intended as part of the public API or merely a test-internal utility. If "one module per function" were enforced at the package level, this would be a violation; however, it lives in the test file rather than the source tree, so this may simply be a convention exemption for tests. The module takes no action on this observation since it is outside its scope.

10. **Bundle section: Architecture — "Pace: fast"**
    The word "fast" could mean implementation speed (algorithmic efficiency), development velocity (ship quickly with minimal polish), or test-suite runtime. The bundle gives no further clarification. The module interprets this as a signal to keep the code simple and correct rather than optimised, choosing trial division over a sieve despite the latter being asymptotically faster for finding many primes in sequence.

11. **Bundle section: Intent PRI-2 — "no prime lies between nth_prime(n) and nth_prime(n+1)"**
    This invariant is stated as a property that must hold, but it is not clear whether the bundle expects the implementation to *guarantee* this by construction (e.g. via enumeration in order) or merely asserts it as a mathematical fact about primes that any correct implementation will satisfy. The module satisfies it trivially by scanning integers upward and testing each for primality — the correctness of `_is_prime` is the only thing that matters. If the algorithm were different (e.g. binary search over a precomputed table), additional machinery would be needed, but the bundle does not discuss this distinction.

12. **Bundle section: Provenance "integers-only" — rejected alternative**
    The provenance rejects "accept every value that `int()` accepts" as an alternative design. However, it is unclear whether values with a custom `__index__` method (such as NumPy integers) should be accepted or rejected. The module uses strict `isinstance(n, int)` checking, which would reject NumPy integer types. The bundle does not state whether such duck-typed integrals are in scope.

13. **Bundle section: Public contract — type annotation for `n`**
    The signature annotates `n: int`, but the function also accepts only non-bool ints per PRI-3. Standard Python type annotations cannot express "int but not bool" or "exact instance of int, not a subclass." The module's runtime check is stricter than its static annotation suggests. The bundle does not discuss whether a more precise type alias or `TypeGuard` should be used; the module simply keeps the plain `int` annotation and enforces the stricter rule at runtime.

14. **Bundle section: Architecture — "this unit may import: nothing inside the package"**
    This constraint is stated twice in slightly different words ("may import from: nothing inside the package" and "this unit may import: nothing inside the package"). It is unclear whether these are redundant emphasis or two distinct scopes (e.g. one for intra-package imports, one for something else). The module imports only builtins (implicitly), satisfying either reading. No practical ambiguity results here.
