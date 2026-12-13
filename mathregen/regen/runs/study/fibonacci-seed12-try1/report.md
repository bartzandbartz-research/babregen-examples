# Ambiguity / silence / contradiction report for `fibonacci.py`

Below is every place where the regeneration bundle left a choice open, said nothing at all, or pulled in two directions. Each item names the section, states what was wrong with it, and records what the generated module does.

---

1. **Architecture – "open choice: the algorithm"**
   *Problem:* The bundle explicitly marks the algorithm as an open choice (iteration vs. fast doubling). No criterion for picking one is given — no performance target, no maximum index in any evaluation beyond 200.
   *Choice:* Iteration with two running variables (`a, b`). Simplest correct approach; passes every evaluation; no dependency on recursion depth or bit-manipulation correctness.

2. **Architecture – "open choice: private helpers and their names"**
   *Problem:* The bundle allows private helpers but does not name any, nor require any. A one-function module is the simplest reading of "one module per function."
   *Choice:* No private helpers are defined; all logic lives in `fibonacci` itself.

3. **Architecture – "open choice: the wording of error messages"**
   *Problem:* The bundle says nothing about what text the `TypeError` and `ValueError` messages should contain. The durable evaluations only check exception types, not message content.
   *Choice:* Descriptive f-strings that name the expected type or constraint and include the offending value (e.g. `"n must be an int, got {type(n).__name__}"`, `"n must be non-negative, got {n}"`).

4. **FIB-3 / integers-only – bool check ordering**
   *Problem:* The bundle says `bool` must raise `TypeError`, but does not prescribe whether the bool check comes before or after the general `isinstance(n, int)` check. Because `bool` is a subclass of `int`, the order matters: if the general check runs first it would accept booleans.
   *Choice:* The module checks `isinstance(n, bool)` **before** `isinstance(n, int)`, so `True`/`False` are caught early and never fall through to the broader type guard.

5. **FIB-3 – "a float with an integral value such as 3.0"**
   *Problem:* The intent explicitly names floats like `3.0` as something that must raise `TypeError`, but does not say whether a subclass of `float` or a `Decimal` should also be refused, nor whether `numpy.int64(3)` (which is not a Python `int`) should be accepted.
   *Choice:* The module uses `isinstance(n, int)`, which accepts only true Python `int` instances (and their subclasses that are not `bool`). Everything else — floats, strings, NumPy scalars, etc. — raises `TypeError`.

6. **Architecture – "allowed" vs. "depends_on"**
   *Problem:* The bundle lists both `allowed` and `depends_on` as "nothing inside the package," which is redundant but not contradictory. It does not clarify whether importing from the standard library (e.g. `math`) is permitted beyond what Python provides implicitly.
   *Choice:* No imports at all are added; the module relies only on built-in arithmetic.

7. **Convention – "Python >= 3.13"**
   *Problem:* The bundle states a minimum Python version of 3.13 but does not indicate whether any type-hint syntax newer than that (e.g. PEP 695 `type` aliases, or the `override` decorator) should be used, nor whether older-style hints (`typing.List`) are acceptable.
   *Choice:* The module uses only the built-in annotation syntax (`n: int`, `-> int`), which has been valid since Python 3.0 and is forward-compatible with 3.13+.

8. **Convention – "Google-style docstring"**
   *Problem:* The bundle says to use Google-style docstrings but does not specify whether the generated module should reproduce the contract's docstring verbatim or may alter wording, add more examples, or change section ordering.
   *Choice:* The module reproduces the public-contract docstring exactly as given in the "Public contract" section of the bundle (same sections, same wording, same example block).

9. **Convention – "the package `__init__` re-exports the public names"**
   *Problem:* The bundle says the `__init__.py` re-exports the function but does not specify whether this module should contain an `__all__` list to make the re-export explicit or to control wildcard imports.
   *Choice:* No `__all__` is defined in the module; the implicit public surface (one name: `fibonacci`) relies on the package's `__init__.py` to manage exports.

10. **FIB-1 – indexing convention stated in two places with slightly different emphasis**
    *Problem:* The provenance section gives a detailed rationale for counting from 0, citing OEIS A000045 and most programming texts. FIB-1's reason field also mentions the alternative (counting from 1) but does not say what `fibonacci(-1)` should return under that convention — it simply says "off by one." The bundle never states whether a negative index could ever be meaningful in any caller's mental model.
    *Choice:* Negative indices unconditionally raise `ValueError`. No extended or signed Fibonacci sequence is provided.

11. **FIB-2 – upper bound on `n`**
    *Problem:* The intent says the result is "exact for every index, however large," but no maximum is stated and no evaluation tests beyond 200. An iterative loop has no recursion limit, so arbitrarily large indices work in principle, but the bundle does not say whether performance at very large `n` (e.g. 10⁶) matters.
    *Choice:* The module uses a simple O(n) loop with no optimisation for very large indices. This is correct and exact for all non-negative integers Python can represent; if speed becomes critical, the caller would need fast doubling, but that was an explicitly open choice.

12. **Durable evaluations – `test_a_large_value_is_an_exact_int` checks `type(...) is int`**
    *Problem:* The evaluation asserts `type(fibonacci(200)) is int`, which would fail if the function returned a subclass of `int`. The bundle does not discuss whether this strictness should be documented or relied upon.
    *Choice:* The module returns plain `int` values from arithmetic on local variables initialised to `0` and `1`; no subclass is ever introduced.

13. **Consumers – "README.md states the index convention"**
    *Problem:* The bundle lists README as a consumer but provides no README content or template. It is unclear whether the module's docstring should duplicate what the README says, or whether they can diverge.
    *Choice:* The module's docstring states the convention ("counted from `fibonacci(0) == 0`") independently of any README; consistency with the README is assumed but not enforced by this module alone.
