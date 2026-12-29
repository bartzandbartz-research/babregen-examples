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
    if transpose:
        if len(vector) != len(matrix):
            raise ValueError("Vector length must match number of rows")
        return [sum(row[i] * vector_i for i, row in enumerate(matrix)) for vector_i in vector]
    else:
        if len(vector) != len(matrix[0]):
            raise ValueError("Vector length must match number of columns")
        return [sum(row[i] * vector_i for i, vector_i in enumerate(vector)) for row in matrix]

def _is_symmetric(matrix: Matrix) -> bool:
    n = len(matrix)
    for i in range(n):
        for j in range(i+1, n):
            if matrix[i][j] != matrix[j][i]:
                return False
    return True

def _symmetric_mean(matrix: Matrix) -> list[list[float]]:
    n = len(matrix)
    symmetric = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            symmetric[i][j] = (matrix[i][j] + matrix[j][i]) / 2
    return symmetric

def _jacobi_rotation(a: float, b: float) -> tuple[float, float]:
    if a == 0 and b == 0:
        return 1.0, 0.0
    tau = (b - a) / (2 * b)
    t = tau / abs(tau) if tau != 0 else 1.0
    c = 1 / (t**2 + 1)**0.5
    s = t * c
    return c, s

def _apply_rotation(matrix: list[list[float]], p: int, q: int, c: float, s: float):
    n = len(matrix)
    for k in range(n):
        mkp, mkq = matrix[k][p], matrix[k][q]
        matrix[k][p] = c * mkp - s * mkq
        matrix[k][q] = s * mkp + c * mkq

    for k in range(n):
        mpk, mqk = matrix[p][k], matrix[q][k]
        matrix[p][k] = c * mpk - s * mqk
        matrix[q][k] = s * mpk + c * mqk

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
    # Work on a copy to avoid modifying the input
    symmetric_matrix = _symmetric_mean(matrix)
    # Initialize eigenvalues and eigenvectors
    eigenvalues = [row[i] for i, row in enumerate(symmetric_matrix)]
    eigenvectors = eye(n)

    # Jacobi rotations to diagonalize
    for _ in range(50):  # Maximum iterations for convergence
        max_off_diag = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i+1, n):
                if abs(symmetric_matrix[i][j]) > max_off_diag:
                    max_off_diag = abs(symmetric_matrix[i][j])
                    p, q = i, j

        if max_off_diag < 1e-10:
            break  # Converged

        c, s = _jacobi_rotation(symmetric_matrix[p][p], symmetric_matrix[q][q])
        _apply_rotation(symmetric_matrix, p, q, c, s)
        _apply_rotation(eigenvectors, p, q, c, s)

    # Extract eigenvalues and sort them
    eigenvalues = [symmetric_matrix[i][i] for i in range(n)]
    # Sort eigenvalues and corresponding eigenvectors
    indexed = list(enumerate(eigenvalues))
    indexed.sort(key=lambda x: x[1])
    sorted_eigenvalues = [val for _, val in indexed]
    # Reorder eigenvectors to match sorted eigenvalues
    sorted_eigenvectors = [eigenvectors[i] for i, _ in indexed]

    return sorted_eigenvalues, sorted_eigenvectors
