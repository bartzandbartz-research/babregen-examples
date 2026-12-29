"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence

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
            raise ValueError("Vector length does not match matrix rows.")
        return [sum(row[i] * vector_val for i, row in enumerate(matrix)) for vector_val in vector]
    else:
        if len(vector) != len(matrix[0]):
            raise ValueError("Vector length does not match matrix columns.")
        return [sum(row[j] * vector_val for j, row in enumerate(matrix)) for vector_val in vector]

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

    # Ensure symmetry by taking the mean of both triangles
    symmetric_matrix = [
        [(matrix[i][j] + matrix[j][i]) / 2 for j in range(n)]
        for i in range(n)
    ]

    # Make a copy to avoid modifying the input
    matrix_copy = [row.copy() for row in symmetric_matrix]

    # Cyclic Jacobi method to compute eigenvalues and eigenvectors
    eigenvalues = [0.0] * n
    eigenvectors = eye(n)

    for _ in range(100):  # Sufficient iterations for convergence
        max_off_diag = 0.0
        p, q = 0, 1

        # Find the largest off-diagonal element
        for i in range(n):
            for j in range(i + 1, n):
                if abs(matrix_copy[i][j]) > max_off_diag:
                    max_off_diag = abs(matrix_copy[i][j])
                    p, q = i, j

        if max_off_diag < 1e-10:
            break  # Matrix is diagonal

        # Compute the Jacobi rotation
        delta = matrix_copy[q][q] - matrix_copy[p][p]
        theta = (delta + ((matrix_copy[q][q] + matrix_copy[p][p]) ** 2 - (delta ** 2 + 4 * matrix_copy[p][q] ** 2)) ** 0.5) / (2 * matrix_copy[p][q])
        t = theta / abs(theta) if theta != 0 else 1.0
        c = 1 / (t + abs(t)) ** 0.5
        s = t * c

        # Apply the rotation to matrix_copy and eigenvectors
        for i in range(n):
            temp_p = c * matrix_copy[p][i] - s * matrix_copy[q][i]
            temp_q = s * matrix_copy[p][i] + c * matrix_copy[q][i]
            matrix_copy[p][i] = temp_p
            matrix_copy[q][i] = temp_q

        for i in range(n):
            temp_p = c * eigenvectors[i][p] - s * eigenvectors[i][q]
            temp_q = s * eigenvectors[i][p] + c * eigenvectors[i][q]
            eigenvectors[i][p] = temp_p
            eigenvectors[i][q] = temp_q

    # Extract eigenvalues from the diagonal of matrix_copy
    eigenvalues = [matrix_copy[i][i] for i in range(n)]

    # Sort eigenvalues and corresponding eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    eigenvectors = [[eigenvectors[j][i] for j in range(n)] for i in sorted_indices]

    return eigenvalues, eigenvectors
