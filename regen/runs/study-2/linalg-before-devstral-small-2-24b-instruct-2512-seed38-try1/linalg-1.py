"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence
import math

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
        raise ValueError("Matrix must have at least one row")
    n_cols = len(matrix[0])
    for row in matrix:
        if len(row) != n_cols:
            raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != n_cols:
            raise ValueError("Vector length must match matrix rows for transpose")
        return [sum(row[i] * vector[i] for i in range(n_cols)) for row in matrix]
    else:
        if len(vector) != n_cols:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[j] * vector[j] for j in range(n_cols)) for row in matrix]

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
        raise ValueError("Matrix must have at least one row")
    n = len(matrix)
    for i, row in enumerate(matrix):
        if len(row) != n:
            raise ValueError("Matrix must be square")
    # Create a copy to ensure we don't modify the input
    mat = [list(row) for row in matrix]
    # Make symmetric by averaging upper and lower triangles
    for i in range(n):
        for j in range(i+1, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2

    # Jacobi rotation to diagonalize
    def rotate(p, q, i, j):
        """Apply a Jacobi rotation to columns i and j of the matrix."""
        c = mat[i][j]
        s = mat[j][i]
        tau = 2 * c * s / (mat[i][j] - mat[j][i])
        if abs(tau) > 1e-8:  # Avoid unnecessary rotation
            t = (mat[j][j] - mat[i][i]) / tau + s * (s + c) / abs(tau)
            theta = 0.5 * math.atan2(-tau, t)
        else:
            theta = 0
        c_rot = math.cos(theta)
        s_rot = math.sin(theta)

        # Update matrix
        mat[i][i] -= 2 * s_rot * c_rot * (c + s)
        mat[j][j] += 2 * s_rot * c_rot * (c + s)
        mat[i][j] = 0
        mat[j][i] = 0

        # Update eigenvectors
        for k in range(n):
            temp_i = mat[i][k]
            temp_j = mat[j][k]
            mat[i][k] = c_rot * temp_i - s_rot * temp_j
            mat[j][k] = s_rot * temp_i + c_rot * temp_j

    # Main loop of Jacobi method
    max_iter = 100
    for _ in range(max_iter):
        max_offdiag = 0.0
        for i in range(n-1):
            for j in range(i+1, n):
                if abs(mat[i][j]) > max_offdiag:
                    max_offdiag = abs(mat[i][j])
        if max_offdiag < 1e-8:
            break
        for i in range(n-1):
            for j in range(i+1, n):
                if abs(mat[i][j]) > 0.5 * max_offdiag:
                    rotate(p, q, i, j)

    # Extract eigenvalues and eigenvectors
    eigenvalues = [mat[i][i] for i in range(n)]
    # Sort eigenvalues and corresponding eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    eigenvectors = [[mat[j][i] for j in range(n)] for i in sorted_indices]

    return eigenvalues, eigenvectors
