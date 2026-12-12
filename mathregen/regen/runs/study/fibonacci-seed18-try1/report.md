# Ambiguity / silence / contradiction audit

1. **Bundle § Architecture — "allowed" vs "depends_on"**  
   *Problem:* The bundle lists two separate entries for what a module may import: `allowed` says "nothing inside the package" and `depends_on` says "nothing inside the package." If both mean the same thing, one is redundant; if they differ (e.g. `allowed` governs intra-package imports while `depends_on` governs external ones), the scope of each is unstated.  
   *Module's choice:* The module imports nothing at all, which satisfies either reading.

2. **Bundle § Architecture — "open choice: the algorithm"**  
   *Problem:* The bundle explicitly leaves the algorithm open (iteration vs. fast doubling). No guidance on expected time complexity or maximum practical `n` is given.  
   *Module's choice:* Simple iterative loop, O(n) additions.

3. **Bundle § Architecture — "open choice: private helpers and their names"**  
   *Problem:* The bundle says private helpers are an open choice but does not specify whether any should exist or what they might be called.  
   *Module's choice:* No private helpers; the entire computation lives in `fibonacci`.

4. **Bundle § Architecture — "open choice: the wording of error messages"**  
   *Problem:* Error message text is explicitly left open, yet the tests only check exception types, not messages. The module must still produce *some* message.  
   *Module's choice:* Descriptive f-string messages that name the offending type or value (e.g. `"Index must be an int, got 'float'."`, `"Fibonacci index must be non-negative, got -1."`).

5. **Bundle § FIB-3 — "An index that is not an `int` raises `TypeError`; this includes `bool`" vs. Python's type hierarchy**  
   *Problem:* In Python, `bool` is a subclass of `int`. The bundle requires rejecting `bool`, but the most natural check (`isinstance(n, int)`) accepts it. The bundle does not prescribe the checking mechanism.  
   *Module's choice:* Uses `type(n) is not int`, which rejects every non-exact-`int` type including subclasses such as `bool`.

6. **Bundle § FIB-3 — silent on integer-like types (`__index__`, `numpy.int64`, etc.)**  
   *Problem:* The bundle says "an index that is not an `int` raises `TypeError`" but does not address objects that implement `__index__` or inherit from `int`. A caller passing a numpy scalar or a custom integer-like object would be rejected by the module, which may surprise callers who expect duck-typed behaviour.  
   *Module's choice:* Strict identity check (`type(n) is not int`) — only the built-in `int` type is accepted; every other type raises `TypeError`.

7. **Bundle § FIB-1 / Provenance "indexing-conventions" — scope of index 0**  
   *Problem:* The provenance decision says Fibonacci counts from 0 with `fibonacci(0) == 0`, matching OEIS A000045. However, the bundle never states whether negative indices should follow the "negafibonacci" extension (where F(−1) = 1, F(−2) = −1, etc.) or simply be rejected. The intent item says "A negative index raises `ValueError`," but this is a *choice* not forced by the sequence definition itself.  
   *Module's choice:* Negative indices raise `ValueError`; no negafibonacci support.

8. **Bundle § Durable evaluations — exponential call volume**  
   *Problem:* The test `test_every_value_is_the_sum_of_the_two_before_it` calls `fibonacci(n)` for n in range(2, 200) and then computes `fibonacci(n-1) + fibonacci(n-2)`, yielding O(F(n)) total additions — roughly 2 × F(200) ≈ 5.6 × 10⁴¹ big-int additions per test run. The bundle provides no performance requirement or upper bound on `n` for the public API, yet the tests implicitly demand that this completes in reasonable wall-clock time.  
   *Module's choice:* Naive iterative loop; correctness is guaranteed but performance at n ≈ 200 depends entirely on CPython's big-int addition speed (which happens to be adequate because each individual addition is cheap and Python ints are unbounded).

9. **Bundle § Architecture — "convention: one module per function"**  
   *Problem:* The convention says one module per function, but the module path in the example import (`from mathregen.fibonacci import fibonacci`) and the `__init__.py` re-export suggest a package with multiple such modules. The bundle does not specify whether `fibonacci.py` should also define `__all__`, or whether it is the caller's responsibility to set up `__init__.py`.  
   *Module's choice:* No `__all__` is defined; the module exposes its single public name by convention (the function `fibonacci`).

10. **Bundle § FIB-2 — "exact for every index, however large"**  
    *Problem:* The invariant says exactness holds "however large," but no upper bound on `n` is stated or enforced. For very large `n` (e.g. n = 10⁶), the O(n) iterative algorithm becomes impractically slow, and the bundle does not require a faster algorithm.  
    *Module's choice:* No upper-bound check; correctness is maintained for any `n ≥ 0`, with no performance guarantee beyond what the linear loop provides.

11. **Bundle § Public contract — docstring example block**  
    *Problem:* The example block shows `print([fibonacci(n) for n in range(10)])` but does not show the expected output, nor does it demonstrate error handling or large values. It is unclear whether the example must be executable as-is (with the import path `mathregen.fibonacci`) or merely illustrative.  
    *Module's choice:* The docstring reproduces the contract's example verbatim; no additional examples are added.

12. **Bundle § FIB-3 — silent on `None`, strings, and other non-int types**  
    *Problem:* The intent says "an index that is not an `int` raises `TypeError`" but does not enumerate which specific wrong types should raise `TypeError` vs. some other exception (e.g., a string might arguably warrant a different error). The tests confirm `None`, `"3"`, `[1]`, and floats all get `TypeError`, but the bundle's wording could be read as requiring only that *some* exception is raised for each.  
    *Module's choice:* All non-`int` types raise `TypeError` uniformly, matching the test expectations exactly.
