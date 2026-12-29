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
    if transpose:
        if len(vector) != len(matrix):
            raise ValueError("Vector length must match number of rows")
        return [sum(v_i * m_i for v_i, m_i in zip(vector, matrix_row)) for matrix_row in matrix]
    else:
        if len(vector) != len(matrix[0]):
            raise ValueError("Vector length must match number of columns")
        return [sum(m_i * v_j for m_i, v_j in zip(matrix_row, vector)) for matrix_row in matrix]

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

    # Make symmetric by averaging
    for i in range(n):
        for j in range(i+1, n):
            avg = (mat[i][j] + mat[j][i]) / 2
            mat[i][j] = avg
            mat[j][i] = avg

    # Cyclic Jacobi method for eigendecomposition
    basis = eye(n)

    def rotation(i, j, c, s):
        """Apply Givens rotation to matrix and basis"""
        for k in range(n):
            mat_ik = mat[i][k]
            mat_jk = mat[j][k]
            mat[i][k] = c * mat_ik - s * mat_jk
            mat[j][k] = s * mat_ik + c * mat_jk

            basis_ik = basis[i][k]
            basis_jk = basis[j][k]
            basis[i][k] = c * basis_ik - s * basis_jk
            basis[j][k] = s * basis_ik + c * basis_jk

    for _ in range(100):  # Should converge well within this
        max_off_diag = 0
        for i in range(n):
            for j in range(i+1, n):
                if abs(mat[i][j]) > max_off_diag:
                    max_off_diag = abs(mat[i][j])
                    p, q = i, j

        if max_off_diag < 1e-10:
            break

        theta = (mat[q][q] - mat[p][p]) / (2 * mat[p][q])
        t = 1.0 / (abs(theta) + ((theta**2 + 1)**0.5))
        if theta < 0:
            t = -t
        c = (1 + t**2)**0.5
        s = t * c

        rotation(p, q, c, s)

    # Extract eigenvalues (diagonal elements)
    eigenvalues = [mat[i][i] for i in range(n)]

    # Sort eigenvalues and corresponding eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    basis = [[basis[i][j] for j in range(n)] for i in sorted_indices]

    return eigenvalues, basis
