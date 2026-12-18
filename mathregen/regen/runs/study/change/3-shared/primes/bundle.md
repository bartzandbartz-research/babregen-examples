# Regeneration bundle: mathregen.primes

Write `src/mathregen/primes.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The n-th prime number, `nth_prime(n)`, for an index counted from 1. The module is one public function without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `primes` may import: nothing inside the package
- `depends_on`, what this unit may import: nothing inside the package
- convention: Python >= 3.13, standard library only: [project].dependencies stays empty
- convention: one module per function; the package __init__ re-exports the public names
- convention: arguments and results are Python ints; no floating-point arithmetic
- convention: every public function has type hints for its arguments and for its result
- convention: Google-style docstring with a live ```{python} Examples block for every public function
- open choice: the algorithm (iteration or fast doubling; trial division or a sieve)
- open choice: private helpers and their names
- open choice: the wording of error messages

## Intent

### PRI-1

- scope: nth_prime
- invariant: The index counts from 1: `nth_prime(1) == 2`, `nth_prime(2) == 3`, and `nth_prime(1000) == 7919`.
- reason: Mathematical texts write the primes as p_1 = 2, p_2 = 3, ..., while Python code counts from 0 by habit. An implementation that follows the habit is off by one index for every caller.
- evaluations: test_the_sequence_starts_at_index_one_with_two, test_later_primes_have_their_known_values
- decisions: indexing-conventions

### PRI-2

- scope: nth_prime
- invariant: Every result is a prime, the results increase strictly with the index, and no prime lies between `nth_prime(n)` and `nth_prime(n + 1)`.
- reason: A table of known values checks only the indices it lists. An implementation with a fault in its search, for example a sieve with a wrong bound, can pass the table and skip a prime or return a composite number elsewhere.
- evaluations: test_every_result_is_prime_and_no_prime_is_skipped
- decisions: integers-only

### PRI-3

- scope: nth_prime
- invariant: An index below 1 raises `ValueError`. An index that is not an `int` raises `TypeError`; this includes `bool`, and a `float` with an integral value such as `3.0`.
- reason: There is no zeroth prime, and `nth_prime(True)` would return 2 without complaint: Python accepts a `bool` wherever an `int` is expected unless the function refuses it.
- evaluations: test_an_index_below_one_raises_value_error, test_an_index_that_is_not_an_int_raises_type_error, test_a_bool_index_raises_type_error
- decisions: integers-only

## Provenance

### indexing-conventions: Fibonacci numbers count from 0, primes count from 1

- status: active, date 2026-11-27, approved by bartzbeielstein
- driver: Both sequences have two conventions for the first index, and the package has to state one of them for each function before the first caller relies on it.
- decision: `fibonacci` counts from 0 with fibonacci(0) == 0, the convention of the OEIS (A000045) and of most programming texts. `nth_prime` counts from 1 with nth_prime(1) == 2, the convention p_1 = 2 of number theory (OEIS A000040). Each function follows the convention of its own literature; the README states both.
- rejected: count both from 0 (a zeroth prime exists in no text; every table of primes would be shifted by one)
- rejected: count both from 1 (fibonacci(1) == fibonacci(2) == 1 leaves no place for 0, and the identities of the sequence are stated for F(0) = 0)
- evidence: file:README.md
- evidence: url:https://oeis.org/A000045
- evidence: url:https://oeis.org/A000040
- assumes: callers read the README or the docstring before they index

### integers-only: Arguments and results are Python ints, nothing else

- status: active, date 2026-11-27, approved by bartzbeielstein
- driver: Both functions map an index to an exact integer. Python treats a bool as an int and converts between int and float in many places without a warning.
- decision: The functions accept an int and refuse everything else with TypeError, also a bool and a float with an integral value. They compute with integers only and return an int, so every result is exact and no result depends on the floating-point format.
- rejected: accept every value that int() accepts (fibonacci(True) and fibonacci('7') would return a number and hide the mistake of the caller)
- rejected: the closed formula with the golden ratio for fibonacci (in double precision it gives wrong last digits from about n = 70 on)
- evidence: file:src/mathregen/fibonacci.py
- evidence: file:src/mathregen/primes.py
- assumes: no caller needs an approximate value for a very large index

## Public contract (signatures and docstrings, no bodies)

```python
"""Prime numbers."""


def nth_prime(n: int) -> int:
    """Return the n-th prime number, counted from ``nth_prime(1) == 2``.

    The sequence is 2, 3, 5, 7, 11, ...: no prime is skipped.

    Args:
        n: Index of the prime, an ``int`` of at least 1.

    Returns:
        int: The n-th prime number.

    Raises:
        TypeError: If `n` is not an ``int``, or is a ``bool``.
        ValueError: If `n` is smaller than 1.

    Examples:
        ```{python}
        from mathregen.primes import nth_prime

        print([nth_prime(n) for n in range(1, 11)])
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_primes.py`

```python
"""Durable evaluations of the unit mathregen.primes (regen/units/primes.toml).

They use the public function only and say nothing about how it finds primes, so they
stay valid when the module is deleted and written again.
"""

import pytest

from mathregen.primes import nth_prime

pytestmark = pytest.mark.regen


def has_divisor(k):
    """Whether an integer k >= 2 has a divisor between 2 and k - 1."""
    return any(k % d == 0 for d in range(2, k))


def test_the_sequence_starts_at_index_one_with_two():
    assert nth_prime(1) == 2
    assert [nth_prime(n) for n in range(1, 11)] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_later_primes_have_their_known_values():
    assert nth_prime(100) == 541
    assert nth_prime(1000) == 7919


def test_every_result_is_prime_and_no_prime_is_skipped():
    last = 1
    for n in range(1, 80):
        prime = nth_prime(n)
        assert prime > last
        assert not has_divisor(prime)
        assert all(has_divisor(k) for k in range(last + 1, prime))
        last = prime


def test_an_index_below_one_raises_value_error():
    for n in (0, -1, -100):
        with pytest.raises(ValueError):
            nth_prime(n)


@pytest.mark.parametrize("n", [1.0, 2.5, "3", None, [1]])
def test_an_index_that_is_not_an_int_raises_type_error(n):
    with pytest.raises(TypeError):
        nth_prime(n)


def test_a_bool_index_raises_type_error():
    for n in (True, False):
        with pytest.raises(TypeError):
            nth_prime(n)
```

## Consumers (must keep working)

- `src/mathregen/__init__.py` (code): re-exports nth_prime
- `scripts/table.py` (code): prints the first values
- `README.md` (doc): states the index convention and shows nth_prime(10)
