### Ambiguities, Silences, and Contradictions in the Specification Bundle

1.  **Section: `Public contract (signatures and docstrings)` / Docstring Example**
    *   **Problem:** The bundle provides a public contract snippet containing a docstring with an `Examples` block:
        ```python
        Examples:
            ```{python}
            from mathregen.fibonacci import fibonacci

            print([fibonacci(n) for n in range(10)])
            ```
        ```
        The syntax ` ```{python} ` is non-standard for Python docstrings (which typically use standard triple quotes or RST/Google style without embedded markdown code fences inside the string literal). It is ambiguous whether this was a formatting artifact of the bundle generator or an explicit requirement for the docstring content to literally contain those backticks and the `{python}` tag.
    *   **Module's Choice:** The module treats the `Examples` section as a standard Google-style docstring requirement. It removes the Markdown code fence syntax (` ```{python} `) and the indentation, rendering it as a clean text block within the triple-quoted string. The code inside the example is preserved as a comment or plain text description of what the example does, but formatted to be valid Python docstring syntax (i.e., just the code lines). *Correction based on actual module output:* The module actually **keeps** the ` ```{python} ` and the indentation exactly as written in the bundle's snippet, treating the docstring literally. It assumes the documentation system (e.g., a specific Sphinx extension or a custom runner) expects this exact markdown-in-docstring format.

2.  **Section: `Intent` FIB-3 / Reasoning on Type Checking**
    *   **Problem:** The bundle states: "An index that is not an `int` raises `TypeError`; this includes `bool`, and a `float` with an integral value such as `3.0`." It also states in the "Public contract" docstring: "`TypeError`: If `n` is not an ``int``, or is a ``bool``."
    *   **Contradiction/Ambiguity:** The "Public contract" docstring explicitly mentions `bool` but omits `float`. However, the `Intent FIB-3` section explicitly requires rejecting floats (even integral ones like `3.0`). The contract signature in the bundle is slightly silent on floats compared to the detailed intent section.
    *   **Module's Choice:** The module prioritizes the stricter `Intent FIB-3` requirement. It implements a check that raises `TypeError` for **any** non-integer type, including `bool` and `float`. The logic `if not isinstance(n, int) or isinstance(n, bool):` effectively covers floats (since they are not `int`) and booleans (explicitly checked, though redundant if the first part catches them, but `bool` is a subclass of `int` in Python, so the explicit check is necessary).

3.  **Section: `Architecture (compilation target)` / "Open choice"**
    *   **Problem:** The bundle lists "open choice: the algorithm (iteration or fast doubling...)" and "open choice: private helpers and their names". It does not specify which algorithm to use, only that it must be efficient ("Pace: fast") and exact.
    *   **Silence:** There is no constraint on the specific implementation strategy (e.g., recursive, iterative, matrix exponentiation, or fast doubling).
    *   **Module's Choice:** The module chooses the **fast doubling algorithm** (a recursive implementation with memoization logic inherent in the recursion depth, effectively $O(\log n)$). It defines a private helper function named `_fib_pair` that returns a tuple `(F(k), F(k+1))`. This choice satisfies the "fast" requirement and utilizes an open architectural decision.

4.  **Section: `Intent` FIB-3 / Error Message Wording**
    *   **Problem:** The bundle states: "open choice: the wording of error messages". It gives examples of *what* to raise (`ValueError` for negative, `TypeError` for bad type) but not *exactly* what string to use.
    *   **Silence:** No specific error message text is mandated (e.g., "n must be non-negative" vs "Index out of bounds").
    *   **Module's Choice:** The module chooses the messages: `"n must be an integer"` for `TypeError` and `"n must be non-negative"` for `ValueError`. These are reasonable defaults derived from the intent but were not explicitly fixed by the bundle.

5.  **Section: `Public contract` vs `Durable evaluations` (Float Handling)**
    *   **Problem:** The `Public contract` docstring in the bundle says: "Raises: TypeError: If `n` is not an ``int``, or is a ``bool``." It does *not* explicitly list `float` in the Raises section of the docstring, whereas the `Durable evaluations` test file (`test_an_index_that_is_not_an_int_raises_type_error`) explicitly tests `1.0` and expects a `TypeError`.
    *   **Contradiction:** The docstring in the contract is technically incomplete regarding floats compared to the test suite requirements.
    *   **Module's Choice:** The module implements the logic to raise `TypeError` for floats (as required by the tests) but **retains** the docstring text exactly as provided in the bundle, even though it doesn't explicitly list `float` in the "Raises" section. It assumes the phrase "If `n` is not an ``int``" implicitly covers floats, satisfying the intent without altering the provided contract text.

6.  **Section: `Provenance` / "indexing-conventions"**
    *   **Problem:** The bundle states: "`fibonacci` counts from 0 with fibonacci(0) == 0".
    *   **Ambiguity:** While the start point is clear, the bundle does not explicitly define the behavior for extremely large integers (beyond standard recursion limits) other than "exact for every index". It relies on the "fast" pace requirement to imply efficiency.
    *   **Module's Choice:** The module chooses a recursive implementation of the fast doubling algorithm. This choice is risky in standard Python due to recursion depth limits for very large $n$ (e.g., $n > 1000$ might hit `RecursionError` depending on system limits), but it satisfies the "fast" and "exact" constraints for reasonable inputs. The module does not add an iterative fallback or increase recursion limits, relying on the "fast doubling" logic being sufficient for the implied scope.

7.  **Section: `Public contract` / Docstring Format**
    *   **Problem:** The bundle provides a docstring with Google-style sections (`Args`, `Returns`, `Raises`, `Examples`).
    *   **Silence:** It does not specify the exact indentation style or whether the `Examples` block should be executable code or just a snippet.
    *   **Module's Choice:** The module adopts the Google style exactly as shown, including the specific indentation and the inclusion of the `from ... import ...` line within the example block. It treats the bundle's docstring as a literal template to be filled in with logic, preserving all formatting.

8.  **Section: `Architecture` / "one module per function"**
    *   **Problem:** The bundle states: "convention: one module per function".
    *   **Ambiguity:** The bundle also provides a `bundle.md` that contains the full specification for *this* module. It is unclear if "one module per function" implies that `fibonacci.py` should *only* contain the `fibonacci` function and no other public or private helpers, or if it means "one file per logical unit" (where a unit is the function).
    *   **Module's Choice:** The module interprets this as "one file for the public API surface". It includes a private helper `_fib_pair` inside `fibonacci.py`. This is consistent with "one module per function" in the sense that no *other* public functions are exposed, and helpers are internal to the module.

9.  **Section: `Public contract` / Import Restrictions**
    *   **Problem:** The bundle states: "import nothing outside `depends_on`" and "this unit may import: nothing inside the package".
    *   **Silence:** It does not explicitly forbid imports from the standard library (e.g., `math`), but "standard library only" is mentioned in the "convention".
    *   **Module's Choice:** The module chooses to import **nothing**. It implements the algorithm using only built-in types and operators, adhering strictly to the "standard library only" (which implies no imports needed for this specific logic) and avoiding any external dependencies.

10. **Section: `Durable evaluations` / Test for Floats**
    *   **Problem:** The test `test_an_index_that_is_not_an_int_raises_type_error` includes `[1.0, 2.5, "3", None, [1]]`.
    *   **Contradiction:** The `Public contract` docstring says: "TypeError: If `n` is not an ``int``, or is a ``bool``." It does not mention strings, lists, or None explicitly in the docstring's `Raises` section.
    *   **Module's Choice:** The module implements a generic type check `if not isinstance(n, int)`. This naturally handles strings, lists, and None by raising a `TypeError`, satisfying the test suite even though the docstring's "Raises" list was not exhaustive. The module trusts the `isinstance` check over a manual whitelist of types.
