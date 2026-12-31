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
        raise ValueError("Vectors must have the same length")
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
        raise ValueError("Vectors must have the same length")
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
        raise ValueError("Matrix must have at least one row")
    rows = len(matrix)
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != rows:
            raise ValueError("Vector length must match matrix rows for transpose")
        return [sum(row[i] * vector[j] for j, row in enumerate(matrix)) for i in range(cols)]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[i] * vector[i] for i in range(cols)) for row in matrix]

def _jacobian_rotation(matrix, p, q):
    """Apply a Jacobi rotation to eliminate off-diagonal element matrix[p][q]."""
    n = len(matrix)
    a, b = matrix[p][p], matrix[q][q]
    c = (matrix[p][q] + matrix[q][p]) / 2
    if c == 0:
        return False

    t = (a - b) / (2 * c)
    if abs(t) > 1:
        t = -1 if t < 0 else 1
    t = (t + (1 - abs(t)**2)**0.5) / (1 + abs(t))

    cos_t, sin_t = 1 / (t**2 + 1)**0.5, t / (t**2 + 1)**0.5
    if a < b:
        cos_t, sin_t = -cos_t, -sin_t

    for k in range(n):
        apk, aqk = matrix[p][k], matrix[q][k]
        matrix[p][k] = cos_t * apk - sin_t * aqk
        matrix[q][k] = sin_t * apk + cos_t * aqk

    for k in range(n):
        apk, aqk = matrix[k][p], matrix[k][q]
        matrix[k][p] = cos_t * apk - sin_t * aqk
        matrix[k][q] = sin_t * apk + cos_t * aqk

    return True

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
        raise ValueError("Matrix must not be empty")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Create a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Make symmetric by averaging both triangles
    for i in range(n):
        for j in range(i, n):
            avg = (mat[i][j] + mat[j][i]) / 2
            mat[i][j] = avg
            mat[j][i] = avg

    # Jacobi method for eigendecomposition
    for _ in range(50 * n):  # Sufficient iterations for convergence
        max_off = 0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(mat[i][j]) > max_off:
                    max_off = abs(mat[i][j])
                    p, q = i, j

        if not _jacobian_rotation(mat, p, q):
            break

    # Extract eigenvalues (diagonal elements)
    eigenvalues = [mat[i][i] for i in range(n)]
    # Extract eigenvectors (columns of the matrix)
    basis = [[mat[i][j] for i in range(n)] for j in range(n)]

    # Normalize eigenvectors
    for j in range(n):
        norm = sum(basis[i][j]**2 for i in range(n))**0.5
        if norm > 0:
            basis = [row.copy() for row in basis]
            for i in range(n):
                basis[i][j] /= norm

    # Sort eigenvalues and eigenvectors by increasing eigenvalue
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    basis = [[basis[i][j] for j in range(n)] for i in sorted_indices]

    return eigenvalues, basis
