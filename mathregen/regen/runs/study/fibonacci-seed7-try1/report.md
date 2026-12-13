# Ambiguities, silences, and contradictions in the regeneration bundle

---

1. **Bundle: Architecture – open choice "the algorithm"**
   **Problem:** The bundle explicitly marks the algorithm as an open choice ("iteration or fast doubling; trial division or a sieve"). It does not prescribe which one to use.
   **Module's choice:** Simple iterative accumulation using two running variables `a, b`. This is O(n) time and O(1) space, the most straightforward approach. No attempt at fast doubling (O(log n)) was made despite it being listed as an option.

2. **Bundle: Architecture – open choice "the wording of error messages"**
   **Problem:** The bundle marks error-message wording as an open choice but provides no examples or constraints beyond the exception types themselves. Any message is acceptable.
   **Module's choice:** Two f-string messages were chosen: `f"n must be an int, got {type(n).__name__!r}"` for TypeError and `f"n must be non-negative, got {n}"` for ValueError. These are reasonable but entirely arbitrary.

3. **Bundle: FIB-3 / Durable evaluations – bool rejection**
   **Problem:** The intent says "this includes `bool`" and the test checks that both `True` and `False` raise TypeError. However, in Python `type(True)` is `bool`, not `int`. A check using `isinstance(n, int) and not isinstance(n, bool)` or a check using `type(n) is not int` are two different strategies with subtly different behaviour for subclasses of `int` (e.g., `IntEnum`). The bundle never specifies whether only the exact type `int` should be accepted or any subclass thereof.
   **Module's choice:** Uses `type(n) is not int`, which rejects all subclasses of `int` including `bool`. This is stricter than necessary: a hypothetical `class MyInt(int)` would also be rejected, even though it is semantically an integer. The bundle does not clarify whether this strictness is intended.

4. **Bundle: FIB-3 – float rejection vs. bool rejection symmetry**
   **Problem:** The intent says "a `float` with an integral value such as `3.0`" raises TypeError, but the durable tests parametrize over `[1.0, 2.5, "3", None, [1]]`. The test does not separately single out a float for documentation purposes; it is lumped together with other non-int types. There is no ambiguity in behaviour, but the intent's emphasis on floats-as-possible-accidental-input suggests they deserve special mention in the error message (e.g., "did you mean to pass an int?"). The bundle does not require this.
   **Module's choice:** A single generic TypeError message for all non-int types. No special handling or hint for floats with integral values.

5. **Bundle: Public contract – docstring is given verbatim**
   **Problem:** The public contract section provides the entire function signature and docstring, including the Examples block. It is unclear whether this docstring is a *prescription* (must be reproduced exactly) or an *illustration* (the generated module should have something similar). The bundle says "Keep every public name and signature of the contract below," which covers names and signatures but does not explicitly say the body of the docstring must be identical.
   **Module's choice:** The docstring was reproduced character-for-character from the contract, treating it as a prescription.

6. **Bundle: Architecture – "one module per function; the package `__init__` re-exports"**
   **Problem:** The bundle says to write `src/mathregen/fibonacci.py`, but also mentions that `__init__.py` re-exports public names and that `scripts/table.py` consumes the function. The module file itself has no indication of whether it should include an `if __name__ == "__main__"` block or any other entry point.
   **Module's choice:** No `__main__` guard was added; only the single public function is defined.

7. **Bundle: FIB-1 – indexing convention stated clearly but could be confused**
   **Problem:** The intent explicitly resolves the two conventions (0-indexed vs 1-indexed) and the provenance section confirms counting from 0. However, the docstring says "counted from `fibonacci(0) == 0`" while also showing the sequence starting with 0. A reader could mistakenly think that `fibonacci(0)` is the *first* element (1-indexed) rather than the *zeroth*. The bundle does not address this potential confusion in its specification language.
   **Module's choice:** Follows the convention as stated: `fibonacci(0) == 0`, which is OEIS A000045. No ambiguity in implementation, but the natural-language description could trip up a reader.

8. **Bundle: Architecture – "nothing inside the package" for imports**
   **Problem:** Both `allowed` and `depends_on` say "nothing inside the package." This is redundant (they say the same thing twice) and does not clarify whether *standard library* imports are allowed. The convention line says "Python >= 3.13, standard library only," which implies stdlib is fine, but the explicit import restrictions could be read as prohibiting all imports.
   **Module's choice:** No imports at all were used (the function needs none), so this ambiguity has no practical effect on the module.

9. **Bundle: Durable evaluations – `type(fibonacci(200)) is int`**
   **Problem:** The test asserts `type(...) is int`, which would fail if a subclass of int were returned. This implicitly constrains the return type to be exactly `int`, not merely an instance of `int`. The bundle's intent and provenance sections do not explicitly state this constraint on the *return* value (only on the *argument*).
   **Module's choice:** The iterative approach naturally returns a plain `int` because Python's built-in integer arithmetic always produces exactly `int`. No special measure was needed.

10. **Bundle: Architecture – open choice "private helpers and their names"**
    **Problem:** The bundle lists this as an open choice but provides no guidance on whether private helpers are expected or how they should be named. For a single-function module like this, it is unclear whether the architecture anticipates splitting the work into helper functions for consistency with other modules in the package (e.g., `primes.py`).
    **Module's choice:** No private helpers were introduced; all logic lives in the single public function body.

11. **Bundle: FIB-2 – exactness claim vs. no upper bound on n**
    **Problem:** The intent says "exact for every index, however large" and gives `fibonacci(100)` as an example. There is no stated maximum or performance expectation for very large indices (e.g., `n = 1_000_000`). The choice between O(n) iteration and O(log n) fast doubling becomes relevant at scale, but the bundle does not specify a performance target beyond "fast" pace for development.
    **Module's choice:** Simple iteration was chosen with no consideration of asymptotic performance. For very large `n`, this would be slow compared to fast doubling, but the bundle provides no threshold that forces the faster algorithm.

12. **Bundle: Public contract – import path in docstring example**
    **Problem:** The docstring's example block contains `from mathregen.fibonacci import fibonacci`. This hard-codes the package name `mathregen` into the module's own docstring. If the package were ever renamed or if the module were used standalone, this import would break. The bundle does not discuss whether this is a concern.
    **Module's choice:** The import path was copied verbatim from the contract, accepting the hard-coded package name.

13. **Bundle: FIB-3 – "an index that is not an `int` raises TypeError"**
    **Problem:** The intent says non-int types raise TypeError, but does not specify whether this check should happen before or after the negative-value check. If someone passes a value like `-1` (which *is* an int), they get ValueError; if they pass `True`, they get TypeError. The ordering matters for values that could theoretically be both wrong-type and negative, though in practice these are mutually exclusive for standard Python types.
    **Module's choice:** Type check comes first (`if type(n) is not int`), then the value check (`if n < 0`). This means a non-int never reaches the comparison, which is correct but was not explicitly mandated by the bundle.

14. **Bundle: Architecture – "Python >= 3.13"**
    **Problem:** The convention specifies Python >= 3.13, but nothing in the module actually uses any 3.13-specific features (no `type` statement from PEP 695, no pattern matching on types, etc.). It is unclear whether the bundle expects the code to leverage new language features or merely declares a minimum runtime version for other reasons.
    **Module's choice:** No Python 3.13-specific syntax was used. The type annotation `n: int` uses the traditional function-annotation style rather than any newer mechanism.

15. **Bundle: Durable evaluations – test coverage gap**
    **Problem:** The tests do not verify that a custom subclass of `int` is rejected or accepted. Since the module uses `type(n) is not int`, a subclass would be rejected, but no test confirms this is the desired behaviour. The bundle's intent says "this includes bool" but does not mention other int subclasses.
    **Module's choice:** By using `type(n) is not int`, all subclasses of `int` are silently rejected with TypeError. This may or may not be the intended behaviour; the bundle is silent on it.
