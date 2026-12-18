# Ambiguities, silences, and contradictions in the bundle

1. **Silence on upper bound for `n`.** The bundle never states whether there is an upper limit on the argument to `nth_prime` or what should happen if it is unreasonably large. The module imposes no upper-bound check; any positive `int` is accepted, and the function will simply run until it finds the requested prime (potentially forever for absurdly large values).

2. **Ambiguity: "one module per function" vs. a private helper.** The convention says "one module per function," yet `_is_prime` lives in the same file as `nth_prime`. The bundle marks private helpers and their names as an open choice, so this is technically permitted, but it sits uneasily with the stated convention. **Module's choice:** place `_is_prime` in the same file rather than creating a separate module for it.

3. **Silence on whether the helper should be public.** The bundle says "The module is one public function without state" and refers to private helpers only as an open choice, but never mandates that they exist or names them. **Module's choice:** introduce `_is_prime` (underscore-prefixed) as a private helper in the same file; it is not re-exported.

4. **Ambiguity: trial division variant.** The bundle leaves "the algorithm" as an open choice (trial division, sieve, fast doubling). There are many correct variants of trial division—starting at 2 vs. 5, stepping by 1 vs. 6, using √n as the bound. **Module's choice:** use 6k ± 1 optimisation: after eliminating multiples of 2 and 3 explicitly, step `i` by 6 and test both `i` and `i + 2`.

5. **Silence on behaviour for `_is_prime(0)` and `_is_prime(1)`.** The docstring contract says "n >= 2," but the function is private and could be called with anything. The bundle does not specify whether the helper should guard against values below 2. **Module's choice:** return `False` for any `n < 2`, making the helper total on non-negative integers even though its documented domain starts at 2.

6. **Silence on error-message wording.** The bundle explicitly marks this as an open choice but provides no template or style guide beyond what the docstring shows (which omits actual messages). **Module's choice:** use f-strings that include the offending type name for `TypeError` and the offending value for `ValueError`.

7. **Ambiguity: how to reject `bool`.** Python treats `bool` as a subclass of `int`, so `isinstance(True, int)` is `True`. The bundle says bools must raise `TypeError` but does not prescribe the mechanism. **Module's choice:** use `type(n) is bool` (exact identity check on the type object) *before* the broader `not isinstance(n, int)` guard, so that `bool` is caught first and never slips through the `isinstance` test.

8. **Silence: no upper-bound or overflow discussion for very large primes.** Python integers are arbitrary-precision, but trial division on a prime near 2⁶⁴ would be slow. The bundle says nothing about expected magnitude or performance limits beyond "Pace: fast." **Module's choice:** accept whatever the caller passes; rely on the √n loop bound being efficient enough for reasonable inputs without adding any explicit limit.

9. **Silence: `__init__.py` re-export mechanism.** The convention says "the package `__init__` re-exports the public names," but the bundle does not show or specify what `__all__` should contain, whether there are other modules to re-export, or how star-imports interact. **Module's choice:** leave this to the consumer; the module itself defines only `nth_prime` as a public name and trusts the package-level file to handle re-exports.

10. **Silence: no sieve-based alternative considered for large indices.** The bundle mentions "a sieve" as an open algorithmic choice but provides no threshold at which one should switch strategies (e.g., segmented sieve for `n > 10⁶`). **Module's choice:** use trial division unconditionally; do not attempt a sieve.

11. **Ambiguity: the docstring Examples block.** The public contract shows an example that imports from `mathregen.primes`, but the bundle does not specify whether the example must be executable at test time or is purely illustrative. **Module's choice:** reproduce the example verbatim from the contract, trusting it to work when the package is installed.

12. **Silence: return type annotation on `_is_prime`.** The convention says "arguments and results are Python ints," but `_is_prime` returns a `bool`, which is not an `int` in the strict sense the bundle discusses (it explicitly rejects bools as *inputs*). The bundle never addresses whether `bool` outputs from helpers violate the integers-only principle. **Module's choice:** annotate the helper with `-> bool`; treat the "no floats / no bools" rule as applying to the public API only, not to internal plumbing.
