# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle section: Architecture — "one module per function" vs. the implementation**
   The architecture convention states "one module per function," yet `primes.py` contains two functions: the public `nth_prime` and the private `_is_prime`. Whether a private helper counts as a "function" for this convention is not stated, nor whether the convention applies only to *public* functions. **Module's choice:** treats the convention as governing public API surface; includes one private helper in the same module.

2. **Bundle section: Architecture — open choice on algorithm**
   The bundle lists four candidate algorithms (iteration or fast doubling; trial division or a sieve) and leaves the choice open without stating any performance requirement, time bound, or preference beyond "fast" pace. **Module's choice:** trial division with 6k±1 wheel factorization for `_is_prime`, driven by a simple incrementing-candidate loop in `nth_prime`.

3. **Bundle section: Architecture — open choice on private helpers**
   The bundle explicitly marks "private helpers and their names" as an open choice, giving no guidance on whether to have any at all, what they should be called, or how many there should be. **Module's choice:** one helper named `_is_prime`, following the underscore-prefix convention for module-private functions.

4. **Bundle section: Architecture — open choice on error-message wording**
   The bundle states that error messages are an open choice but does not specify any style guide, language, or content requirement (e.g., should they include the offending value? use f-strings? follow a particular format?). **Module's choice:** descriptive English messages via f-strings that include the actual bad value and its type name where relevant.

5. **Bundle section: Architecture — `allowed` says "nothing inside the package" while the public contract imports from `mathregen.primes`**
   The architecture declares `allowed` (what this module may import) as nothing inside the package, yet the Examples block in the public contract writes `from mathregen.primes import nth_prime`. This is not a contradiction *within* `primes.py` itself (the example lives in a docstring), but it leaves ambiguous whether the module should be aware of or guard against being imported from within the package. **Module's choice:** no imports; treats the constraint as applying only to runtime code, not to illustrative docstrings.

6. **Bundle section: Architecture — `depends_on` says "nothing inside the package" but also references `[project].dependencies stays empty**
   The bundle says `depends_on` is nothing inside the package and that project dependencies stay empty, but never states whether *standard library* imports are permitted in principle or merely unnecessary for this module. **Module's choice:** no standard-library import either; everything needed is built-in (integer arithmetic).

7. **Bundle section: Architecture — Python ≥ 3.13**
   The bundle pins "Python >= 3.13" as the convention, yet nothing in `nth_prime` or `_is_prime` uses any feature introduced after Python 3.9. It is unclear whether the module should use newer syntax (e.g., `type` statement, pattern matching, PEP 695 generics) or whether the version pin merely sets a floor without mandating usage of new features. **Module's choice:** uses only type-annotation syntax available since Python 3.0 (`int`, `bool`) and no post-3.9 features; the code is forward-compatible but not idiomatic for 3.13 specifically.

8. **Bundle section: Architecture — "convention: Google-style docstring with a live ```{python} Examples block for every public function"**
   The convention says *every* public function must have a live examples block, yet the bundle provides only one public function (`nth_prime`). If `_is_prime` were considered public (no underscore would make it so), this rule would apply. More importantly, the convention is silent on whether private functions should also carry Google-style docstrings with Args/Returns sections. **Module's choice:** gives a full Google-style docstring to `_is_prime` as well (Args and Returns), but no Examples block, treating it as private.

9. **Bundle section: Intent PRI-3 — "An index that is not an `int` raises `TypeError`; this includes `bool`, and a `float` with an integral value such as `3.0`"**
   The intent explicitly calls out `bool` and float-with-integral-value, but does not mention other numeric types (`complex`, `decimal.Decimal`, `fractions.Fraction`, numpy integers via `__index__`). The question is whether the check should be a strict `isinstance(n, int)` or something more permissive (e.g., checking for `__index__`) or more restrictive. **Module's choice:** strict `isinstance` checks—rejects everything that is not exactly an `int` instance, including `bool`, `float`, and any numeric type that merely supports indexing.

10. **Bundle section: Intent PRI-3 — order of TypeError vs. ValueError for edge cases**
    The intent states that a non-int raises `TypeError` and an index below 1 raises `ValueError`. But what about `False` (which is both a `bool` *and* less than 1)? Which error takes priority? The bundle lists `test_a_bool_index_raises_type_error` separately from `test_an_index_below_one_raises_value_error`, implying they are independent checks, but does not specify the precedence when both conditions hold. **Module's choice:** TypeError is raised first (bool check before the value-range check), so `nth_prime(False)` raises `TypeError`.

11. **Bundle section: Intent PRI-3 — "a `float` with an integral value such as `3.0`" should raise TypeError**
    The intent explicitly mentions that a float with an integral value must be rejected, but does not clarify whether the *message* or exception type should differ from rejecting a non-integral float like `2.5`. Both are simply "not an int." **Module's choice:** both are treated identically—`isinstance(n, int)` is False for all floats, so both raise the same TypeError with the same message format.

12. **Bundle section: Architecture — open choice on algorithm vs. Intent PRI-2**
    The bundle lists "a sieve" as a candidate algorithm but does not discuss memory bounds or whether arbitrarily large indices must be supported. A sieve-based approach would need an upper bound estimate (e.g., via the prime number theorem) and could fail silently for very large `n` if the bound is wrong. **Module's choice:** uses unbounded trial division with no pre-allocated structure, avoiding any fixed-bound limitation at the cost of O(n log n / log²n) time per call.

13. **Bundle section: Architecture — open choice on algorithm vs. Intent PRI-2**
    The bundle mentions "fast doubling" as a candidate but does not specify what it would mean for primes (fast doubling is a technique for Fibonacci; its applicability to prime-finding is unclear). This may be an error in the bundle or may refer to some other accelerated method left unnamed. **Module's choice:** ignores this option entirely as it has no standard meaning in prime-number literature.

14. **Bundle section: Public contract — docstring says "Raises: TypeError" but not what happens for `n` that is an `int` subclass**
    The type annotation says `n: int`, and the Raises section mentions TypeError for non-int. But Python allows subclasses of `int` (e.g., `enum.IntEnum`). It is ambiguous whether such values should be accepted or rejected. **Module's choice:** accepts them silently because `isinstance(n, int)` returns True for int subclasses; only `bool` (which is a subclass) is explicitly rejected.

15. **Bundle section: Durable evaluations — no test for very large `n`**
    The tests check up to `nth_prime(1000) == 7919`, but the bundle never states whether performance at larger indices matters or what time bound applies. The architecture says "Pace: fast" but this refers to the development pace, not runtime complexity. **Module's choice:** no special optimization; accepts that `nth_prime(1_000_000)` would be slow (O(n²/ log n) overall).

16. **Bundle section: Durable evaluations — `test_an_index_that_is_not_an_int_raises_type_error` includes `[1]`**
    The test passes a list as the index and expects TypeError, but does not test other iterable or sequence types (tuple, dict, custom `__index__`). The bundle's intent PRI-3 says "an index that is not an int" should raise TypeError without further qualification. **Module's choice:** any non-int, non-bool raises TypeError regardless of type—no duck-typing acceptance.

17. **Bundle section: Public contract — module-level docstring**
    The bundle shows `"""Prime numbers."""` as the module docstring in the public contract but does not specify whether this is mandatory or merely illustrative. It also doesn't say whether a longer description, author, version, or license should appear. **Module's choice:** uses exactly `"""Prime numbers."""` matching the contract verbatim.

18. **Bundle section: Architecture — "convention: arguments and results are Python ints; no floating-point arithmetic"**
    The convention states no floating-point arithmetic, but does not clarify whether intermediate computations (e.g., `f * f <= n`) could involve floats if a caller somehow passes one through. Since the module validates types before computing, this is moot for the public API, but it's unclear whether `_is_prime` should also guard its own argument. **Module's choice:** `_is_prime` has no type guards of its own; it trusts the validated `int` passed by `nth_prime`.

19. **Bundle section: Intent PRI-2 — "no prime lies between `nth_prime(n)` and `nth_prime(n + 1)`"**
    This invariant is stated as a property but does not prescribe how to verify or guarantee it at runtime (should the module self-check?). The evaluation tests this externally, but the bundle doesn't say whether the implementation should include internal assertions. **Module's choice:** no runtime assertions; correctness relies on the algorithm being right by construction.

20. **Bundle section: Architecture — open choice on algorithm vs. determinism / side effects**
    The bundle says "the module is one public function without state" but doesn't address whether caching, memoization, or module-level state (e.g., a sieve built lazily) would be acceptable for performance. This interacts with the algorithm choice. **Module's choice:** no state whatsoever—every call to `nth_prime` starts from scratch; no caching between calls.

21. **Bundle section: Architecture — "convention: Google-style docstring"**
    The bundle specifies Google-style but does not clarify whether sections like "Example" (singular) or "Examples" (plural) are preferred, nor whether the Returns type annotation (`int:`) is required in Google style. Different linters and tools may disagree. **Module's choice:** uses "Returns:" with a type prefix (`int:`), matching the public contract verbatim; uses "Raises:" for both exception types.

22. **Bundle section: Intent PRI-1 — `nth_prime(1000) == 7919`**
    The intent states this as an invariant to verify, but does not specify whether a very large index (e.g., beyond what fits in memory for a sieve) must work. This is relevant only if the algorithm choice involves pre-allocation. **Module's choice:** no upper bound on `n`; trial division works for any size Python integer can represent.

23. **Bundle section: Public contract — Examples block**
    The example imports from `mathregen.primes` but does not show expected output. It is unclear whether the example should be self-verifying (with an assert) or merely illustrative. **Module's choice:** reproduces the import and a print statement exactly as shown in the contract; no assertion of correctness within the docstring itself.

24. **Bundle section: Architecture — "import nothing outside `depends_on`" vs. standard library**
    The bundle says to import nothing outside what `depends_on` lists, and `depends_on` is empty. It's ambiguous whether this means *no imports at all* (including stdlib) or merely no intra-package imports. **Module's choice:** no imports whatsoever—pure Python built-in arithmetic only.

25. **Bundle section: Intent PRI-3 — bool rejection**
    The intent says `bool` must raise TypeError, but doesn't specify whether the check should be `isinstance(n, bool)` (rejecting True/False) or `type(n) is bool` (which would miss subclasses of bool—though none exist in CPython). **Module's choice:** uses `isinstance(n, bool)` as a separate check before the general int check; since no useful subclass of `bool` exists, this is functionally equivalent to `type(n) is bool`.

26. **Bundle section: Architecture — open choice on algorithm vs. Intent PRI-2**
    The bundle lists "a sieve" but doesn't specify whether it should be a segmented sieve (for large ranges), an incremental sieve (stateful), or a simple fixed-bound sieve. This silence leaves the implementer to choose without performance criteria beyond "fast." **Module's choice:** no sieve; uses per-candidate trial division, which is simpler and stateless but slower for large indices.

27. **Bundle section: Public contract — type annotation `n: int`**
    The signature annotates `n` as `int`, but the function must also reject `bool`. Since `bool` is a subclass of `int` in Python's type system, the annotation alone doesn't convey that bools are rejected. It's ambiguous whether a more precise annotation (e.g., a TypeVar or union) should be used, or whether the runtime check suffices as documentation. **Module's choice:** keeps the annotation as `n: int`; relies on the docstring and runtime checks to communicate the bool rejection.

28. **Bundle section: Durable evaluations — no test for `nth_prime` with a very large index**
    The tests go up to index 1000 but never stress-test performance or correctness at larger indices (e.g., 10⁶). It's unclear whether the bundle considers this out of scope or expects it to work without timeout. **Module's choice:** accepts that very large indices will be slow; no optimization is applied beyond the basic trial-division shortcut.

29. **Bundle section: Architecture — "the package `__init__` re-exports the public names"**
    The bundle says the package `__init__.py` should re-export public names, but this module only defines one public name (`nth_prime`). It's unclear whether `_is_prime` should be importable or whether it is truly private (leading underscore). **Module's choice:** `_is_prime` has a leading underscore and is not intended for external use; `__init__.py` would re-export only `nth_prime`.

30. **Bundle section: Intent PRI-2 — "Every result is a prime"**
    The invariant states results must be prime, but doesn't specify whether the module should verify this internally (e.g., via an assertion in debug mode) or trust the algorithm alone. For a defensive implementation, one might add `assert _is_prime(result)` before returning. **Module's choice:** no internal verification; correctness is assumed from the algorithm.
