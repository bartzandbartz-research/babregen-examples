# Regeneration bundle: cmaregen.linalg

Write `src/cmaregen/linalg.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The linear algebra that the CMA-ES needs, on lists: `plus`, `minus`, `eye`, `dot` and `eigh`, the eigendecomposition of a symmetric matrix. The module is five public functions without state.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `linalg` may import: nothing inside the package
- `depends_on`, what this unit may import: nothing inside the package
- convention: Python >= 3.13, standard library only: [project].dependencies stays empty
- convention: one module per unit; the package __init__ re-exports the public names
- convention: numbers are Python floats; an evaluation states the tolerance of every comparison that is not exact
- convention: a vector is a sequence of numbers and a matrix a sequence of rows; a function returns new lists or tuples and changes no argument
- convention: the state and the parameters are frozen dataclasses; a function that advances them returns a new object
- convention: the objective is minimised: the smallest value is the best
- convention: Google-style docstring with a live ```{python} Examples block for every public name
- open choice: the method of the eigendecomposition (Jacobi rotations, tridiagonal form and QL)
- open choice: loops, comprehensions or helper functions for the sums over coordinates
- open choice: private helpers and their names
- open choice: the names of local variables
- open choice: the wording of error messages

## Intent

### LIN-1

- scope: plus, minus, eye, dot
- invariant: `plus` and `minus` work coordinate by coordinate, `eye(n)` is the identity matrix with rows of their own, and `dot(matrix, vector)` is the product; with `transpose=True` the transposed matrix is multiplied. Each returns a new list and changes no argument.
- reason: `n * [n * [0.0]]` is the short way to an identity matrix and gives one row `n` times, so that a write to one row changes all. The transposed product is the one that confuses rows and columns, and a square matrix hides a wrong loop.
- evaluations: test_plus_and_minus_work_coordinate_by_coordinate, test_the_identity_matrix_has_rows_of_their_own, test_dot_multiplies_a_matrix_or_its_transpose_with_a_vector
- decisions: follows-purecma

### LIN-2

- scope: plus, minus, eye, dot
- invariant: Vectors of different length, a vector that does not fit the matrix and a dimension below 1 raise `ValueError`.
- reason: A comprehension over the shorter of two vectors returns a shorter vector, and the fault appears as a wrong number in the state several steps later.
- evaluations: test_lengths_that_do_not_fit_raise_value_error
- decisions: argument-errors

### LIN-3

- scope: eigh
- invariant: `eigh(matrix)` returns the eigenvalues in increasing order and a basis whose column `k` is the eigenvector of eigenvalue `k`. The basis is orthonormal within 1e-10, and `basis * diag(eigenvalues) * basis^T` is the matrix within 1e-9, for matrices of up to 7 rows. Eigenvalues that differ by a factor of 1e12 are found.
- reason: The update divides by the root of an eigenvalue and multiplies with the basis and with its transpose. A basis with the eigenvectors as rows, or eigenvalues in another order than their vectors, gives a decomposition of another matrix.
- evaluations: test_known_matrices_have_their_eigenvalues_in_increasing_order, test_the_basis_is_orthonormal_and_rebuilds_the_matrix, test_eigenvalues_of_very_different_size_are_found, test_eigh_handles_zero_and_nonzero_off_diagonal_entries
- decisions: follows-purecma, floats-with-tolerance

### LIN-4

- scope: eigh
- invariant: `eigh` uses the mean of `matrix[i][j]` and `matrix[j][i]`, accepts tuples and does not change its argument. A matrix that is empty or not square raises `ValueError`.
- reason: The covariance matrix is symmetric up to rounding. A method that reads one triangle and a method that reads the other then disagree, and a method that works in place would destroy the state from which it was called.
- evaluations: test_eigh_uses_the_mean_of_the_two_triangles_and_changes_nothing, test_a_matrix_that_is_not_square_raises_value_error
- decisions: argument-errors

## Provenance

### argument-errors: Counts are checked where they enter, lengths where they are combined

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: The units pass vectors and counts to each other. A check in every function would triple the code, and no check at all would let a wrong population size surface as an IndexError three units later.
- decision: (1) The dimension and the population size enter in strategy_parameters. It raises TypeError for a value that is not an int (a bool is not an int here) and ValueError for a value out of range. (2) A function that combines sequences raises ValueError when their lengths do not fit: the solutions and their fitness values, a solution and the dimension, a vector and a matrix. (3) A start without coordinates and a step size that is not positive raise ValueError in initial_state. (4) The numbers inside a vector are not checked. An int is as good as a float, and a value that is not a number fails in the arithmetic.
- rejected: check every number of every vector (the check would cost more than the arithmetic and would need a rule for NaN and infinity that the algorithm does not have)
- evidence: file:src/cmaregen/parameters.py
- evidence: file:src/cmaregen/recombination.py
- assumes: the callers are the units of this package and scripts of a person, and no service that receives untrusted input

### floats-with-tolerance: Evaluations compare floats with a stated tolerance or check a property

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: A regenerated module may add the same numbers in another order, and the last digits of a float then differ. An evaluation that asks for equal floats rejects a correct module, and one with a wide tolerance accepts a wrong constant.
- decision: (1) A value that is exact in binary arithmetic for every order of the operations is compared with ==: sums and products of small integers and of halves and quarters. (2) Every other value is compared with math.isclose and a relative tolerance: 1e-12 for a closed formula, 1e-9 for the state after several steps and for an eigendecomposition. The evaluation names the tolerance at the comparison. (3) Where many methods are correct, an evaluation checks a property and no value: the basis of eigh is orthonormal and rebuilds the matrix, the weights sum to 1, the covariance matrix stays positive definite, fmin reaches the minimum for several seeds. (4) No evaluation depends on the order in which a module draws random numbers.
- rejected: fractions.Fraction in place of float (the logarithm, the square root and the exponential have no exact value, and an optimiser that people use computes with floats)
- rejected: one tolerance of 1e-6 for every comparison (a learning rate with a constant 1.32 in place of 1.3 would pass in high dimensions)
- evidence: file:tests/test_regen_eval_parameters.py
- evidence: file:tests/test_regen_eval_linalg.py
- evidence: file:tests/test_regen_eval_strategy.py
- assumes: IEEE 754 double precision, the float of every Python that runs the examples

### follows-purecma: cmaregen follows the CMA-ES of the module purecma of pycma

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: The examples so far compute with integers, and every wrong result is wrong by a whole number. A third example shall be a numerical algorithm that people use, with constants that a generator cannot guess and with units that build on each other. The CMA-ES has a reference implementation in plain Python that is meant to be read: the module cma/more_algorithms/purecma.py of pycma.
- decision: (1) cmaregen implements the CMA-ES with positive recombination weights as purecma does: the default population size, the weights, the learning rates, the order of the updates in one step and the reasons to stop are those of the classes CMAESParameters and CMAES. (2) The code is written anew from the formulas, as six modules of functions on values. It is no copy of the file, and it leaves out what purecma has beyond the algorithm: negative weights, the delayed eigendecomposition, the logger and the plots. (3) The eigendecomposition is the cyclic Jacobi method in place of the tridiagonal method of purecma, because it is a tenth of the length. (4) Where an evaluation needs a number that only the formulas give, it compares with the value of purecma, as a literal with a relative tolerance. scripts/reference.py computes these values with pycma 4.6.0 and prints the largest difference to cmaregen: 8.4e-16 for the parameters of nine settings, 1.8e-15 for the state after four to six steps in 2, 3 and 5 dimensions. (5) pycma is no dependency. The README names pycma, its authors and its licence, the BSD 3-Clause License.
- rejected: depend on pycma and regenerate a wrapper (the units would hold no algorithm, and the examples use the standard library only)
- rejected: the formulas of the tutorial of Hansen (arXiv:1604.00772) in place of purecma (the tutorial gives another damping of the step size and negative weights; a runnable reference with the same defaults makes every number checkable)
- rejected: a class CMAES with the methods ask and tell, as in purecma (one class would be one unit; functions on frozen values give units that are small enough for one model session and that have dependencies)
- evidence: url:https://github.com/CMA-ES/pycma
- evidence: url:https://arxiv.org/abs/1604.00772
- evidence: file:scripts/reference.py
- assumes: the search spaces of the examples have at most about ten coordinates, so that two eigendecompositions for each step cost nothing that matters
- assumes: pycma 4.6.0: a later version may change a default, and the literals of the evaluations then state the version that they follow

## Public contract (signatures and docstrings, no bodies)

```python
"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""


def plus(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Return the vector ``a + b``.

    Args:
        a: A vector.
        b: A vector of the same length.

    Returns:
        list[float]: The sums of the coordinates.

    Raises:
        ValueError: If the lengths differ.

    Examples:
        ```{python}
        from cmaregen.linalg import plus

        print(plus([1, 2], [10, 20]))
        ```
    """
    ...


def minus(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Return the vector ``a - b``.

    Args:
        a: A vector.
        b: A vector of the same length.

    Returns:
        list[float]: The differences of the coordinates.

    Raises:
        ValueError: If the lengths differ.

    Examples:
        ```{python}
        from cmaregen.linalg import minus

        print(minus([10, 20], [1, 2]))
        ```
    """
    ...


def eye(dimension: int) -> list[list[float]]:
    """Return the identity matrix with `dimension` rows.

    Every row is a list of its own, so a change of one row leaves the others as they are.

    Args:
        dimension: Number of rows and of columns, at least 1.

    Returns:
        list[list[float]]: The matrix with 1.0 on the diagonal and 0.0 elsewhere.

    Raises:
        ValueError: If `dimension` is smaller than 1.

    Examples:
        ```{python}
        from cmaregen.linalg import eye

        print(eye(2))
        ```
    """
    ...


def dot(matrix: Matrix, vector: Sequence[float], transpose: bool=False) -> list[float]:
    """Return the product of `matrix` with `vector`.

    ``matrix[i]`` is row ``i``. With ``transpose=True`` the transposed matrix is used, so
    that the result is the sum of ``vector[i]`` times row ``i``.

    Args:
        matrix: A matrix as a sequence of rows of equal length.
        vector: A vector with one coordinate for each column of the matrix, or for each
            row if `transpose` is true.
        transpose: Whether the transposed matrix is multiplied.

    Returns:
        list[float]: The product, a vector.

    Raises:
        ValueError: If the length of `vector` does not fit the matrix.

    Examples:
        ```{python}
        from cmaregen.linalg import dot

        matrix = [[1, 2, 3], [4, 5, 6]]
        print(dot(matrix, [1, 0, 1]), dot(matrix, [1, 1], transpose=True))
        ```
    """
    ...


def eigh(matrix: Matrix) -> tuple[list[float], list[list[float]]]:
    """Return the eigenvalues and an orthonormal basis of eigenvectors of a symmetric matrix.

    The eigenvalues come in increasing order. Column ``k`` of the basis is the eigenvector
    of eigenvalue ``k``: with ``basis[i][k]`` as its coordinate ``i``, the matrix equals
    ``basis * diag(eigenvalues) * basis^T``, and ``basis^T * basis`` is the identity. Of
    ``matrix[i][j]`` and ``matrix[j][i]`` the mean is used. The argument is not changed.

    Args:
        matrix: A square matrix as a sequence of rows.

    Returns:
        tuple: The list of the eigenvalues and the basis as a list of rows.

    Raises:
        ValueError: If the matrix is empty or not square.

    Examples:
        ```{python}
        from cmaregen.linalg import eigh

        eigenvalues, basis = eigh([[2, 1], [1, 2]])
        print([round(value, 6) for value in eigenvalues])
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_linalg.py`

```python
"""Durable evaluations of the unit cmaregen.linalg (regen/units/linalg.toml).

They use the five public functions only. The tests of `eigh` do not compare with the
output of another program: they check that the result has the properties of an
eigendecomposition, so every correct method passes.
"""

from math import isclose, sin

import pytest

from cmaregen.linalg import dot, eigh, eye, minus, plus

pytestmark = pytest.mark.regen


def symmetric(n, seed):
    """A symmetric matrix with entries between -1 and 1 and a larger diagonal."""
    rows = [
        [sin(1 + seed + 3 * min(i, j) + 7 * max(i, j)) for j in range(n)]
        for i in range(n)
    ]
    for i in range(n):
        rows[i][i] += 2 + i
    return rows


def rebuilt(eigenvalues, basis):
    n = len(eigenvalues)
    return [
        [
            sum(basis[i][k] * eigenvalues[k] * basis[j][k] for k in range(n))
            for j in range(n)
        ]
        for i in range(n)
    ]


def test_plus_and_minus_work_coordinate_by_coordinate():
    assert plus([1, 2, 3], [10, 20, 30]) == [11, 22, 33]
    assert minus([10, 20, 30], [1, 2, 3]) == [9, 18, 27]
    assert plus((0.5,), [0.25]) == [0.75]
    a, b = [1.0, 2.0], [3.0, 5.0]
    assert type(plus(a, b)) is list and type(minus(a, b)) is list
    assert a == [1.0, 2.0] and b == [3.0, 5.0]


def test_the_identity_matrix_has_rows_of_their_own():
    assert eye(1) == [[1.0]]
    assert eye(3) == [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    matrix = eye(3)
    matrix[0][1] = 5.0
    assert matrix[1] == [0.0, 1.0, 0.0] and matrix[2] == [0.0, 0.0, 1.0]


def test_dot_multiplies_a_matrix_or_its_transpose_with_a_vector():
    matrix = [[1, 2, 3], [4, 5, 6]]
    assert dot(matrix, [1, 0, 1]) == [4, 10]
    assert dot(matrix, [1, 1], transpose=True) == [5, 7, 9]
    assert dot(matrix, [2, -1], True) == [-2, -1, 0]
    assert dot(eye(2), [3.5, -1.5]) == [3.5, -1.5]
    assert matrix == [[1, 2, 3], [4, 5, 6]]


def test_lengths_that_do_not_fit_raise_value_error():
    with pytest.raises(ValueError):
        plus([1, 2], [1, 2, 3])
    with pytest.raises(ValueError):
        minus([1, 2, 3], [1, 2])
    with pytest.raises(ValueError):
        dot([[1, 2, 3], [4, 5, 6]], [1, 1])
    with pytest.raises(ValueError):
        dot([[1, 2, 3], [4, 5, 6]], [1, 1, 1], transpose=True)
    for dimension in (0, -1):
        with pytest.raises(ValueError):
            eye(dimension)


def test_known_matrices_have_their_eigenvalues_in_increasing_order():
    eigenvalues, basis = eigh([[2, 1], [1, 2]])
    assert isclose(eigenvalues[0], 1.0, rel_tol=1e-12)
    assert isclose(eigenvalues[1], 3.0, rel_tol=1e-12)
    assert isclose(abs(basis[0][0]), 0.5**0.5, rel_tol=1e-12)
    assert isclose(basis[0][0], -basis[1][0], rel_tol=1e-12)
    assert isclose(basis[0][1], basis[1][1], rel_tol=1e-12)
    eigenvalues, basis = eigh([[5.0, 0.0, 0.0], [0.0, -1.0, 0.0], [0.0, 0.0, 2.0]])
    assert eigenvalues == [-1.0, 2.0, 5.0]
    assert [abs(value) for value in basis[0]] == [0.0, 0.0, 1.0]
    assert [abs(value) for value in basis[1]] == [1.0, 0.0, 0.0]
    assert eigh([[7.0]]) == ([7.0], [[1.0]])
    eigenvalues, _basis = eigh([[4, 1, 0], [1, 4, 1], [0, 1, 4]])
    for value, expected in zip(eigenvalues, [4 - 2**0.5, 4.0, 4 + 2**0.5]):
        assert isclose(value, expected, rel_tol=1e-12)


def test_the_basis_is_orthonormal_and_rebuilds_the_matrix():
    for n in range(1, 8):
        for seed in range(3):
            matrix = symmetric(n, seed)
            eigenvalues, basis = eigh(matrix)
            assert len(eigenvalues) == n and len(basis) == n
            assert all(len(row) == n for row in basis)
            assert eigenvalues == sorted(eigenvalues)
            for k in range(n):
                for m in range(n):
                    product = sum(basis[i][k] * basis[i][m] for i in range(n))
                    assert isclose(product, 1.0 if k == m else 0.0, abs_tol=1e-10)
            again = rebuilt(eigenvalues, basis)
            for i in range(n):
                for j in range(n):
                    assert isclose(again[i][j], matrix[i][j], abs_tol=1e-9)


def test_eigenvalues_of_very_different_size_are_found():
    large, small = 2.0**20, 2.0**-20
    mixed = [[(large + small) / 2, (large - small) / 2]] * 2
    mixed = [mixed[0], mixed[1][::-1]]
    eigenvalues, _basis = eigh(mixed)
    assert isclose(eigenvalues[0], small, rel_tol=1e-3)
    assert isclose(eigenvalues[1], large, rel_tol=1e-12)
    eigenvalues, _basis = eigh([[1e-10, 0.0], [0.0, 1e10]])
    assert eigenvalues == [1e-10, 1e10]


def test_eigh_uses_the_mean_of_the_two_triangles_and_changes_nothing():
    matrix = [[2.0, 3.0], [-1.0, 2.0]]
    eigenvalues, _basis = eigh(matrix)
    assert isclose(eigenvalues[0], 1.0, rel_tol=1e-12)
    assert isclose(eigenvalues[1], 3.0, rel_tol=1e-12)
    assert matrix == [[2.0, 3.0], [-1.0, 2.0]]
    as_tuples = ((2.0, 1.0), (1.0, 2.0))
    eigenvalues, basis = eigh(as_tuples)
    assert type(eigenvalues) is list and type(basis) is list
    assert isclose(eigenvalues[1], 3.0, rel_tol=1e-12)


def test_a_matrix_that_is_not_square_raises_value_error():
    with pytest.raises(ValueError):
        eigh([])
    with pytest.raises(ValueError):
        eigh([[1.0, 2.0, 3.0], [2.0, 1.0, 4.0]])
    with pytest.raises(ValueError):
        eigh([[1.0, 2.0], [2.0]])


def test_eigh_handles_zero_and_nonzero_off_diagonal_entries():
    eigenvalues, _basis = eigh(
        [[2.0, 1.0, 0.0], [1.0, 2.0, 0.0], [0.0, 0.0, 4.0]]
    )
    for value, expected in zip(eigenvalues, [1.0, 3.0, 4.0]):
        assert isclose(value, expected, rel_tol=1e-12)
```

## Consumers (must keep working)

- `src/cmaregen/__init__.py` (code): re-exports the five functions
- `src/cmaregen/update.py` (code): uses dot, eigh and minus
- `src/cmaregen/strategy.py` (code): uses dot, eigh and plus
- `README.md` (doc): names the unit in the table
