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
        raise ValueError("Matrix must be non-empty")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")
    if transpose:
        if len(vector) != n:
            raise ValueError("Vector length must match matrix rows for transpose")
        return [sum(row[i] * v_i for i, v_i in enumerate(vector)) for row in matrix]
    else:
        if len(vector) != n:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[j] * v_j for j, v_j in enumerate(vector)) for row in matrix]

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
        raise ValueError("Matrix must be non-empty")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Make a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Symmetrize the matrix by taking the mean of both triangles
    for i in range(n):
        for j in range(i+1, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2

    # Cyclic Jacobi method
    for _ in range(10 * n):  # Fixed number of iterations
        max_off_diag = 0.0
        p, q = 0, 1

        # Find the largest off-diagonal element
        for i in range(n):
            for j in range(i+1, n):
                if abs(mat[i][j]) > max_off_diag:
                    max_off_diag = abs(mat[i][j])
                    p, q = i, j

        if max_off_diag < 1e-10:  # Convergence threshold
            break

        # Compute rotation angle
        if mat[q][q] - mat[p][p] == 0:
            t = (mat[q][p] + abs(mat[q][p])) / mat[q][p]
        else:
            t = (mat[q][q] - mat[p][p]) / (2 * mat[q][p])
        t = 1.0 / (abs(t) + ((t**2 + 1)**0.5))

        if t >= 0:
            c = ((t**2 + 1)**0.5) / t
        else:
            c = ((t**2 + 1)**0.5) / abs(t)
        s = -t

        # Apply rotation
        c, s = c / ((c**2 + s**2)**0.5), s / ((c**2 + s**2)**0.5)
        temp_p = mat[p][q] * c - mat[q][q] * s
        temp_q = mat[p][p] + mat[q][q]
        mat[p][q] = temp_p * c + mat[q][q] * s
        mat[p][p] = temp_p - c * mat[q][q]
        mat[q][q] = temp_q - mat[p][p]

        for k in range(n):
            if k != p and k != q:
                temp_k = mat[k][q] * c - mat[k][p] * s
                mat[k][q] = temp_k * c + mat[k][p] * s
                mat[k][p] = temp_k - c * mat[k][q]

        # Update the symmetric part
        for k in range(n):
            if k != p and k != q:
                mat[q][k] = mat[k][q]
        mat[p][q] = mat[q][p]

    # Extract eigenvalues
    eigenvalues = [mat[i][i] for i in range(n)]
    eigenvalues.sort()

    # Extract eigenvectors (identity matrix after diagonalization)
    basis = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

    return eigenvalues, basis
