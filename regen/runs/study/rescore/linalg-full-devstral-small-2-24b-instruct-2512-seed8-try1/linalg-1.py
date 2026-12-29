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
            raise ValueError("Vector length does not match matrix row count")
        return [sum(vector[i] * row[j] for i in range(len(matrix))) for j in range(len(matrix[0]))]
    else:
        if len(vector) != len(matrix[0]):
            raise ValueError("Vector length does not match matrix column count")
        return [sum(row[i] * vector[i] for i in range(len(vector))) for row in matrix]

def _symmetric_mean(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric matrix where each entry is the mean of matrix[i][j] and matrix[j][i]."""
    n = len(matrix)
    result = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(matrix[i][j])
            else:
                row.append((matrix[i][j] + matrix[j][i]) / 2.0)
        result.append(row)
    return result

def _jacobi_rotation(a: float, b: float) -> tuple[float, float]:
    """Return the Jacobi rotation angles to zero out b."""
    if a == 0.0 and b == 0.0:
        return 1.0, 0.0
    theta = (2 * b) / (a + ((a**2 + 4*b**2)**0.5))
    c = (1 + theta**2)**-0.5
    s = -theta * c
    return c, s

def _apply_rotation(matrix: list[list[float]], p: int, q: int, c: float, s: float) -> None:
    """Apply a Jacobi rotation to columns p and q of matrix."""
    n = len(matrix)
    for i in range(n):
        ap, aq = matrix[i][p], matrix[i][q]
        matrix[i][p] = c * ap - s * aq
        matrix[i][q] = s * ap + c * aq

def _eigendecomposition(matrix: Matrix) -> tuple[list[float], list[list[float]]]:
    """Return eigenvalues and eigenvectors using the Jacobi method."""
    n = len(matrix)
    if n == 0:
        raise ValueError("Matrix must not be empty")
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Make the matrix symmetric
    sym_matrix = _symmetric_mean(matrix)

    # Initialize eigenvalues and eigenvectors
    eigenvalues = [sym_matrix[i][i] for i in range(n)]
    eigenvectors = eye(n)

    # Jacobi iterations
    for _ in range(50 * n):  # Sufficient iterations for convergence
        max_off_diag = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(sym_matrix[i][j]) > max_off_diag:
                    max_off_diag = abs(sym_matrix[i][j])
                    p, q = i, j

        if max_off_diag < 1e-10:  # Convergence criterion
            break

        c, s = _jacobi_rotation(sym_matrix[p][p], sym_matrix[p][q])
        _apply_rotation(sym_matrix, p, q, c, s)
        _apply_rotation(eigenvectors, p, q, c, s)

    # Sort eigenvalues and eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    sorted_eigenvalues = [eigenvalues[i] for i in sorted_indices]
    sorted_eigenvectors = [[eigenvectors[j][i] for i in sorted_indices] for j in range(n)]

    return sorted_eigenvalues, sorted_eigenvectors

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
    # Check if matrix is empty or not square
    if len(matrix) == 0:
        raise ValueError("Matrix must not be empty")
    if any(len(row) != len(matrix) for row in matrix):
        raise ValueError("Matrix must be square")

    # Make a copy to avoid modifying the input
    matrix_copy = [row.copy() for row in matrix]

    eigenvalues, eigenvectors = _eigendecomposition(matrix_copy)

    return eigenvalues, eigenvectors
