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
        raise ValueError("Vectors have different lengths")
    return [x + y for x, y in zip(a, b)]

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
        raise ValueError("Vectors have different lengths")
    return [x - y for x, y in zip(a, b)]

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
        raise ValueError("Matrix is empty")
    n = len(matrix)
    m = len(matrix[0])
    if transpose:
        if len(vector) != n:
            raise ValueError("Vector length does not fit transposed matrix")
        return [sum(matrix[i][j] * vector[i] for i in range(n)) for j in range(m)]
    else:
        if len(vector) != m:
            raise ValueError("Vector length does not fit matrix")
        return [sum(matrix[i][j] * vector[j] for j in range(m)) for i in range(n)]

def _symmetric_mean(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric matrix with the mean of each pair of entries."""
    n = len(matrix)
    result = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            mean = (matrix[i][j] + matrix[j][i]) / 2.0
            result[i][j] = mean
            result[j][i] = mean
    return result

def _jacobi_rotation(a: float, b: float) -> tuple[float, float, float]:
    """Return c, s such that [a b; b a] = [c -s; s c] * diag(lambda1, lambda2) * [c s; -s c]."""
    if a == 0 and b == 0:
        return 1.0, 0.0, a
    if abs(b) > abs(a):
        t = -a / b
    else:
        t = a / b
    u = 1.0 / (abs(a) + abs(b)) * ((a + b) if a * b > 0 else (a - b))
    c = 1.0 / (u * u + t * t)**0.5
    s = c * t
    return c, s, a - b * (t + u)

def _jacobi_step(matrix: list[list[float]], p: int, q: int) -> tuple[int, float]:
    """Apply a Jacobi rotation to columns p and q of the matrix."""
    n = len(matrix)
    c, s, lambda_val = _jacobi_rotation(matrix[p][p], matrix[p][q])
    for i in range(n):
        a = c * matrix[i][p] - s * matrix[i][q]
        b = s * matrix[i][p] + c * matrix[i][q]
        matrix[i][p] = a
        matrix[i][q] = b

    # Update the off-diagonal elements for future rotations
    for j in range(n):
        if j != p and j != q:
            a = c * matrix[p][j] - s * matrix[q][j]
            b = s * matrix[p][j] + c * matrix[q][j]
            matrix[p][j] = a
            matrix[q][j] = b

    return p, lambda_val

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
        raise ValueError("Matrix is empty")
    n = len(matrix)
    for row in matrix:
        if len(row) != n:
            raise ValueError("Matrix is not square")
    matrix = [list(row) for row in matrix]
    sym_matrix = _symmetric_mean(matrix)
    eigenvalues = [0.0] * n
    basis = eye(n)

    # Jacobi iterations
    for _ in range(50):
        max_off_diag = 0.0
        pq = (0, 1)
        for p in range(n):
            for q in range(p + 1, n):
                if abs(sym_matrix[p][q]) > max_off_diag:
                    max_off_diag = abs(sym_matrix[p][q])
                    pq = (p, q)
        if max_off_diag < 1e-10:
            break
        p, q = pq
        c, s, lambda_val = _jacobi_rotation(sym_matrix[p][p], sym_matrix[p][q])
        for i in range(n):
            a = c * basis[i][p] - s * basis[i][q]
            b = s * basis[i][p] + c * basis[i][q]
            basis[i][p] = a
            basis[i][q] = b

        # Update the symmetric matrix
        for i in range(n):
            a = c * sym_matrix[i][p] - s * sym_matrix[i][q]
            b = s * sym_matrix[i][p] + c * sym_matrix[i][q]
            sym_matrix[i][p] = a
            sym_matrix[i][q] = b

        eigenvalues[p] = lambda_val
        eigenvalues[q] = sym_matrix[q][q]

    # Sort eigenvalues and corresponding eigenvectors
    indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in indices]
    basis = [[basis[i][j] for j in indices] for i in range(n)]

    return eigenvalues, basis
