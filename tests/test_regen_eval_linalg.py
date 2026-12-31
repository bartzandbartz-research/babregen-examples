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
