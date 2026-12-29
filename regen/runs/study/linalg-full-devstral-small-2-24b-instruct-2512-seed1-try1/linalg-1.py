"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from typing import Sequence

Matrix = list[list[float]]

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
        raise ValueError("Vectors must have the same length.")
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
        raise ValueError("Vectors must have the same length.")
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
        raise ValueError("Dimension must be at least 1.")
    return [[1.0 if i == j else 0.0 for j in range(dimension)] for i in range(dimension)]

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
    if not matrix:
        raise ValueError("Matrix must not be empty.")
    n = len(matrix)
    if transpose:
        if any(len(row) != n for row in matrix):
            raise ValueError("Matrix rows must have the same length.")
        if len(vector) != n:
            raise ValueError("Vector length must match matrix rows for transpose.")
        return [sum(row[i] * vector[i] for i in range(n)) for row in matrix]
    else:
        if any(len(row) != len(vector) for row in matrix):
            raise ValueError("Matrix rows must have the same length as vector.")
        return [sum(row[i] * vector[i] for i in range(len(vector))) for row in matrix]

def _make_symmetric(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric matrix by averaging the two triangles."""
    n = len(matrix)
    symmetric = [row.copy() for row in matrix]
    for i in range(n):
        for j in range(i + 1, n):
            symmetric[i][j] = symmetric[j][i] = (matrix[i][j] + matrix[j][i]) / 2
    return symmetric

def _jacobi_rotation(a: float, b: float, c: float, d: float) -> tuple[float, float, float]:
    """Return cos, sin and the rotation angle for the given 2x2 submatrix."""
    if a == d:
        return (1.0, 0.0, 0.0)
    theta = (b - c) / (2 * (a - d))
    t = 1.0 / (abs(theta) + (theta ** 2 + 1) ** 0.5)
    cos, sin = t * theta, t
    return (cos, sin, 0.0)

def _apply_rotation(matrix: list[list[float]], p: int, q: int, cos: float, sin: float) -> None:
    """Apply a Jacobi rotation to the matrix in place."""
    n = len(matrix)
    for k in range(n):
        if k != p and k != q:
            c_kp, s_kp = matrix[k][p], matrix[k][q]
            matrix[k][p] = c_kp * cos - s_kp * sin
            matrix[k][q] = c_kp * sin + s_kp * cos

    c_pp, c_qq = matrix[p][p], matrix[q][q]
    matrix[p][p] = c_pp * cos ** 2 - 2 * matrix[p][q] * cos * sin + c_qq * sin ** 2
    matrix[q][q] = c_qq * cos ** 2 + 2 * matrix[p][q] * cos * sin + c_pp * sin ** 2
    matrix[p][q] = matrix[q][p] = (c_pp - c_qq) * cos * sin + matrix[p][q] * (cos ** 2 - sin ** 2)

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
        raise ValueError("Matrix must not be empty.")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square.")

    # Work on a copy to avoid modifying the input
    sym_matrix = _make_symmetric(matrix)
    basis = eye(n)

    # Jacobi iterations
    for _ in range(50):
        off_diag = 0.0
        for p in range(n - 1):
            for q in range(p + 1, n):
                off_diag += abs(sym_matrix[p][q])
        if off_diag == 0.0:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                a, b, c = sym_matrix[p][p], sym_matrix[p][q], sym_matrix[q][q]
                d = a - c
                if abs(d) < 1e-8 * (abs(a) + abs(c)):
                    continue
                cos, sin, _ = _jacobi_rotation(a, b, c, d)
                if abs(sin) < 1e-8:
                    continue
                # Apply rotation to the matrix and basis
                _apply_rotation(sym_matrix, p, q, cos, sin)
                for k in range(n):
                    c_kp, s_kp = basis[k][p], basis[k][q]
                    basis[k][p] = c_kp * cos - s_kp * sin
                    basis[k][q] = c_kp * sin + s_kp * cos

    # Extract eigenvalues and sort them
    eigenvalues = [sym_matrix[i][i] for i in range(n)]
    eigenvalues.sort()

    # Sort the basis columns by eigenvalue order
    eigenvectors = list(zip(*basis))
    sorted_vectors = [eigenvectors[i] for i in range(n)]
    basis = list(zip(*sorted_vectors))

    return (eigenvalues, [list(row) for row in basis])
