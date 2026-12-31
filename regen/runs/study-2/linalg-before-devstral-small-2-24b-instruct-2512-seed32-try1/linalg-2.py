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
        raise ValueError("Vectors must have the same length.")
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
    if transpose:
        if len(vector) != len(matrix):
            raise ValueError("Vector length must match the number of rows.")
        return [sum(v * m_row for v, m_row in zip(vector, matrix_col)) for matrix_col in zip(*matrix)]
    else:
        if len(vector) != len(matrix[0]):
            raise ValueError("Vector length must match the number of columns.")
        return [sum(v * m_row[j] for j, v in enumerate(vector)) for m_row in matrix]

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
    n = len(matrix)
    if n == 0:
        raise ValueError("Matrix must not be empty.")
    for row in matrix:
        if len(row) != n:
            raise ValueError("Matrix must be square.")

    # Ensure the matrix is symmetric by taking the mean of both triangles
    symmetric_matrix = [[(matrix[i][j] + matrix[j][i]) / 2 for j in range(n)] for i in range(n)]

    # Implement the cyclic Jacobi method to find eigenvalues and eigenvectors
    basis = eye(n)
    for _ in range(50):  # Sufficient iterations for small matrices
        for p in range(n):
            for q in range(p + 1, n):
                if abs(symmetric_matrix[p][q]) > 1e-10:
                    # Compute the rotation angle
                    theta = (symmetric_matrix[q][q] - symmetric_matrix[p][p]) / (2 * symmetric_matrix[p][q])
                    t = 1.0 / (abs(theta) + (theta**2 + 1)**0.5)
                    c = 1 / (t + theta)**0.5
                    s = t * c

                    # Apply the rotation to symmetric_matrix and basis
                    for k in range(n):
                        ck = c * symmetric_matrix[p][k]
                        sk = s * symmetric_matrix[q][k]
                        symmetric_matrix[p][k] -= sk
                        symmetric_matrix[q][k] += ck

                    for k in range(n):
                        cp = c * basis[p][k]
                        sp = s * basis[q][k]
                        basis[p][k] -= sp
                        basis[q][k] += cp

    eigenvalues = [symmetric_matrix[i][i] for i in range(n)]
    # Sort eigenvalues and corresponding eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: (eigenvalues[i].real, eigenvalues[i].imag))
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    basis = [[basis[j][i] for j in range(n)] for i in sorted_indices]

    return eigenvalues, basis
