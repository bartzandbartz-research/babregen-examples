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
    rows = len(matrix)
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length.")
    if transpose:
        if len(vector) != rows:
            raise ValueError("Vector length must match the number of rows.")
        return [sum(matrix[i][j] * vector[i] for i in range(rows)) for j in range(cols)]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match the number of columns.")
        return [sum(matrix[i][j] * vector[j] for j in range(cols)) for i in range(rows)]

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
    # Ensure symmetry by taking the mean of matrix[i][j] and matrix[j][i]
    symmetric_matrix = [
        [(matrix[i][j] + matrix[j][i]) / 2 for j in range(n)]
        for i in range(n)
    ]
    # Make a deep copy to avoid modifying the input
    A = [row.copy() for row in symmetric_matrix]

    # Cyclic Jacobi method to find eigenvalues and eigenvectors
    def rotation_angle(a, b):
        if a == 0.0 and b == 0.0:
            return 0.0
        return math.atan2(2 * b, a - math.copysign(math.hypot(a, b), a))

    def apply_rotation(A, p, q, theta):
        c = math.cos(theta)
        s = math.sin(theta)
        for i in range(len(A)):
            Apq = A[i][p]
            Aiq = A[i][q]
            A[i][p] = c * Apq - s * Aiq
            A[i][q] = s * Apq + c * Aiq
        for j in range(len(A[0])):
            Apq = A[p][j]
            Aqp = A[q][j]
            A[p][j] = c * Apq - s * Aqp
            A[q][j] = s * Apq + c * Aqp

    # Initialize eigenvectors as identity matrix
    V = eye(n)

    # Iteratively apply rotations to zero off-diagonal elements
    for _ in range(100):  # Maximum iterations to ensure convergence
        max_off_diag = 0.0
        pq_max = (0, 1)
        for p in range(n):
            for q in range(p + 1, n):
                if abs(A[p][q]) > max_off_diag:
                    max_off_diag = abs(A[p][q])
                    pq_max = (p, q)
        p, q = pq_max
        if max_off_diag < 1e-10:
            break  # Converged

        theta = rotation_angle(A[p][p], A[p][q])
        apply_rotation(A, p, q, theta)
        apply_rotation(V, p, q, -theta)

    eigenvalues = [A[i][i] for i in range(n)]
    # Sort eigenvalues and corresponding eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues_sorted = [eigenvalues[i] for i in sorted_indices]
    basis_sorted = [[V[j][i] for j in range(n)] for i in sorted_indices]

    return eigenvalues_sorted, basis_sorted
