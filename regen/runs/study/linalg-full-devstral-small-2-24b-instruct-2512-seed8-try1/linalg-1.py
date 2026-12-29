"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence
from typing import TypeVar

Matrix = list[list[float]]
T = TypeVar("T")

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
    if len(a) != len(b):
        raise ValueError("Vectors must have the same length")
    return [a_i + b_i for a_i, b_i in zip(a, b)]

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
    if len(a) != len(b):
        raise ValueError("Vectors must have the same length")
    return [a_i - b_i for a_i, b_i in zip(a, b)]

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
    if dimension < 1:
        raise ValueError("Dimension must be at least 1")
    return [[1.0 if i == j else 0.0 for j in range(dimension)] for i in range(dimension)]

def dot(matrix: Matrix, vector: Sequence[float], transpose: bool = False) -> list[float]:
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
    if not matrix:
        raise ValueError("Matrix cannot be empty")
    rows, cols = len(matrix), len(matrix[0])
    if not all(len(row) == cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[i] * vector[i] for i in range(cols)) for row in matrix]
    else:
        if len(vector) != rows:
            raise ValueError("Vector length must match matrix rows")
        return [sum(row[j] * vector[i] for j in range(cols)) for i, row in enumerate(matrix)]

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
    if not matrix:
        raise ValueError("Matrix cannot be empty")
    n = len(matrix)
    if not all(len(row) == n for row in matrix):
        raise ValueError("Matrix must be square")

    # Make a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Symmetrize the matrix by taking the mean of each pair
    for i in range(n):
        for j in range(i + 1, n):
            mat[i][j] = (mat[i][j] + mat[j][i]) / 2
            mat[j][i] = mat[i][j]

    # Cyclic Jacobi method to find eigenvalues and eigenvectors
    basis = eye(n)
    for _ in range(10 * n):  # Sufficient iterations for convergence
        max_off_diag = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(mat[i][j]) > max_off_diag:
                    max_off_diag = abs(mat[i][j])
                    p, q = i, j
        if max_off_diag < 1e-10:
            break

        # Compute Jacobi rotation
        delta = mat[q][q] - mat[p][p]
        tau = (delta + ((mat[p][q] ** 2 - mat[q][p] ** 2) / delta) if delta != 0 else 1) / (2 * mat[p][q])
        cos = 1 / (tau ** 0.5 + tau * ((tau - 1) ** 2 + 1) ** 0.5)
        sin = cos * tau
        c, s = cos, sin

        # Update matrix elements
        mat[p][p] -= tau * mat[q][p]
        mat[q][q] += tau * mat[p][q]
        for k in range(n):
            if k != p and k != q:
                mat[p][k] -= s * (mat[q][k] + tau * mat[p][k])
                mat[k][p] = mat[p][k]
                mat[q][k] += s * (mat[p][k] - tau * mat[q][k])
                mat[k][q] = mat[q][k]

        # Update eigenvectors
        for k in range(n):
            basis[k][p] -= s * basis[k][q]
            basis[k][q] += c * basis[k][p]

    # Extract eigenvalues
    eigenvalues = [mat[i][i] for i in range(n)]
    eigenvalues.sort()

    # Order eigenvectors by increasing eigenvalue
    ordered_basis = [None] * n
    for i, eval_val in enumerate(eigenvalues):
        for j in range(n):
            if abs(mat[j][j] - eval_val) < 1e-10:
                ordered_basis[i] = basis[j].copy()
                break

    return eigenvalues, ordered_basis
