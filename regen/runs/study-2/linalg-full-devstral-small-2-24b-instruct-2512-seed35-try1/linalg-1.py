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
        raise ValueError("Matrix must not be empty")
    if transpose:
        if len(vector) != len(matrix):
            raise ValueError("Vector length must match number of rows")
        return [sum(row[i] * vector[i] for i in range(len(vector))) for row in matrix]
    else:
        if len(vector) != len(matrix[0]):
            raise ValueError("Vector length must match number of columns")
        return [sum(row[j] * vector[j] for j in range(len(vector))) for row in matrix]

def _jacobi_rotation(a: float, b: float) -> tuple[float, float, float]:
    """Return c, s and tau such that [a, b] * [c, -s; s, c] = [r, 0]."""
    if a == 0.0 and b == 0.0:
        return 1.0, 0.0, 0.0
    r = (a**2 + b**2)**0.5
    c = a / r
    s = -b / r
    tau = b * (1 + c) if a < 0 else -b * (1 - c)
    return c, s, tau

def _apply_rotation(matrix: Matrix, p: int, q: int, c: float, s: float) -> None:
    """Apply rotation to columns p and q of matrix."""
    for i in range(len(matrix)):
        ap = matrix[i][p]
        aq = matrix[i][q]
        matrix[i][p] = c * ap - s * aq
        matrix[i][q] = s * ap + c * aq

def _symmetric_mean(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric matrix using the mean of off-diagonal elements."""
    n = len(matrix)
    sym = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            val = (matrix[i][j] + matrix[j][i]) / 2
            sym[i][j] = val
            sym[j][i] = val
    return sym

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
    for row in matrix:
        if len(row) != n:
            raise ValueError("Matrix must be square")
    sym = _symmetric_mean(matrix)
    basis = [row.copy() for row in sym]
    eigenvalues = [0.0] * n

    # Cyclic Jacobi method
    for p in range(n):
        for q in range(p + 1, n):
            a = sym[p][p]
            b = sym[p][q]
            if abs(b) < 1e-10:
                continue
            c, s, tau = _jacobi_rotation(a, b)
            # Update matrix
            for k in range(n):
                ak = sym[k][p]
                bk = sym[k][q]
                sym[k][p] = c * ak - s * bk
                sym[k][q] = s * ak + c * bk
            # Update basis
            _apply_rotation(basis, p, q, c, s)
            # Update eigenvalues
            eigenvalues[p] = sym[p][p]
            if q < n:
                eigenvalues[q] = sym[q][q]

    # Extract eigenvalues and sort
    eigenvalues = [sym[i][i] for i in range(n)]
    eigenvalues.sort()

    # Extract eigenvectors (basis is already orthonormal)
    return eigenvalues, basis
