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
        raise ValueError("Matrix cannot be empty")
    n_cols = len(matrix[0])
    if transpose:
        n_rows, n_cols = n_cols, len(matrix)
    else:
        n_rows = len(matrix)

    if len(vector) != n_cols:
        raise ValueError("Vector length does not match matrix dimensions")

    if transpose:
        return [sum(matrix[j][i] * vector[i] for i in range(n_cols)) for j in range(n_rows)]
    else:
        return [sum(matrix[i][j] * vector[j] for j in range(n_cols)) for i in range(n_rows)]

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
    for row in matrix:
        if len(row) != n:
            raise ValueError("Matrix must be square")

    # Create a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Make the matrix symmetric by averaging
    for i in range(n):
        for j in range(i, n):
            avg = (mat[i][j] + mat[j][i]) / 2
            mat[i][j] = avg
            mat[j][i] = avg

    # Cyclic Jacobi method for eigendecomposition
    basis = eye(n)
    eigenvalues = [0.0] * n

    for _ in range(100):  # Sufficient iterations for convergence
        max_off_diag = 0.0
        max_i, max_j = -1, -1

        # Find the largest off-diagonal element
        for i in range(n):
            for j in range(i+1, n):
                if abs(mat[i][j]) > max_off_diag:
                    max_off_diag = abs(mat[i][j])
                    max_i, max_j = i, j

        if max_off_diag < 1e-10:
            break  # Converged

        # Compute the rotation angle
        theta = (mat[max_j][max_j] - mat[max_i][max_i]) / (2 * mat[max_i][max_j])
        t = 1.0 / (abs(theta) + math.sqrt(theta**2 + 1))

        if theta < 0:
            t = -t

        c = 1.0 / math.sqrt(t**2 + 1)
        s = t * c

        # Apply rotation to matrix
        for k in range(n):
            mi_k, mj_k = mat[max_i][k], mat[max_j][k]
            mat[max_i][k] = c * mi_k - s * mj_k
            mat[max_j][k] = s * mi_k + c * mj_k

        for k in range(n):
            mi_k, mj_k = mat[k][max_i], mat[k][max_j]
            mat[k][max_i] = c * mi_k - s * mj_k
            mat[k][max_j] = s * mi_k + c * mj_k

        # Update basis
        for k in range(n):
            bi_k, bj_k = basis[k][max_i], basis[k][max_j]
            basis[k][max_i] = c * bi_k - s * bj_k
            basis[k][max_j] = s * bi_k + c * bj_k

    # Extract eigenvalues (diagonal elements)
    eigenvalues = [mat[i][i] for i in range(n)]
    # Sort eigenvalues and reorder basis accordingly
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    basis = [[basis[k][i] for k in range(n)] for i in sorted_indices]

    return eigenvalues, basis

import math
