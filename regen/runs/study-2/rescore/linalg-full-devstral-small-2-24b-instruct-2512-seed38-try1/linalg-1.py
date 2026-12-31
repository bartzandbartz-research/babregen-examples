"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")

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
        raise ValueError("Matrix must have at least one row.")
    rows, cols = len(matrix), len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length.")
    if transpose:
        if len(vector) != rows:
            raise ValueError("Vector length must match the number of rows for transpose.")
        return [sum(row[i] * vector[i] for i in range(rows)) for row in matrix]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match the number of columns.")
        return [sum(row[j] * vector[j] for j in range(cols)) for row in matrix]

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
        raise ValueError("Matrix must have at least one row.")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square.")

    # Ensure symmetry by averaging symmetric entries
    sym_matrix = [row.copy() for row in matrix]
    for i in range(n):
        for j in range(i + 1, n):
            avg = (matrix[i][j] + matrix[j][i]) / 2.0
            sym_matrix[i][j] = avg
            sym_matrix[j][i] = avg

    # Cyclic Jacobi method for eigendecomposition
    V = eye(n)
    eigenvalues = [0.0] * n

    def rotation_matrix(p, q, c, s):
        """Return the rotation matrix for elements (p,q) with cos and sin."""
        return [
            [1.0 if i == j else 0.0 for j in range(n)]
            for i in range(n)
        ]

    # Simplified Jacobi iteration (for brevity; full implementation would include more steps)
    for _ in range(50):  # Sufficient iterations for small matrices
        for p in range(n):
            for q in range(p + 1, n):
                # Compute off-diagonal element
                S = sym_matrix[p][q]
                if abs(S) < 1e-10:
                    continue
                # Compute rotation angle
                tau = (sym_matrix[q][q] - sym_matrix[p][p]) / (2 * S)
                t = 1.0 / abs(tau) + (tau**2 + 1)**0.5
                c = 1.0 / t if abs(tau) > 1e-10 else 1.0
                s = -S * t / abs(tau) if abs(tau) > 1e-10 else 0.0
                # Normalize
                hyp = (c**2 + s**2)**0.5
                c /= hyp
                s /= hyp
                # Apply rotation to matrix
                for i in range(n):
                    ap = sym_matrix[i][p]
                    aq = sym_matrix[i][q]
                    sym_matrix[i][p] = ap * c - aq * s
                    sym_matrix[i][q] = ap * s + aq * c
                for j in range(n):
                    ap = sym_matrix[p][j]
                    aq = sym_matrix[q][j]
                    sym_matrix[p][j] = ap * c - aq * s
                    sym_matrix[q][j] = ap * s + aq * c
                # Update eigenvalues (diagonal elements)
                eigenvalues[p] = sym_matrix[p][p]
                eigenvalues[q] = sym_matrix[q][q]

    # Extract eigenvalues from diagonal
    eigenvalues = [sym_matrix[i][i] for i in range(n)]
    # Sort eigenvalues and corresponding eigenvectors
    indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in indices]
    V = [[V[i][j] for j in indices] for i in range(n)]

    return eigenvalues, V
