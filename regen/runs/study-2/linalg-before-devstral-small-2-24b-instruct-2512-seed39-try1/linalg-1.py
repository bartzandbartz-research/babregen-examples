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
    rows = len(matrix)
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != rows:
            raise ValueError("Vector length must match number of matrix rows for transpose")
        return [sum(row[i] * vector[i] for i in range(rows)) for row in matrix]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match number of matrix columns")
        return [sum(row[i] * vector[i] for i in range(cols)) for row in matrix]

def _make_symmetric(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric version of the matrix using the mean of off-diagonal elements."""
    n = len(matrix)
    symmetric = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(matrix[i][j])
            else:
                value = (matrix[i][j] + matrix[j][i]) / 2.0
                row.append(value)
        symmetric.append(row)
    return symmetric

def _jacobi_rotation(a: float, b: float) -> tuple[float, float, float]:
    """Return c, s and the rotation angle for a Givens rotation."""
    if b == 0.0:
        return 1.0, 0.0, 0.0
    tau = (a - b) / (2 * b)
    if tau >= 0.0:
        t = -b / (a + abs(b) * ((1 + tau**2)**0.5))
    else:
        t = b / (a - abs(b) * ((1 + tau**2)**0.5))
    c = 1 / (t**2 + 1)**0.5
    s = t * c
    return c, s, (c**2 - s**2) / 2

def _apply_rotation(matrix: list[list[float]], p: int, q: int, c: float, s: float) -> None:
    """Apply a Givens rotation to the matrix in-place."""
    n = len(matrix)
    for k in range(n):
        ck, sk = matrix[k][p], matrix[k][q]
        matrix[k][p] = c * ck - s * sk
        matrix[k][q] = s * ck + c * sk

def _jacobi_eigendecomposition(matrix: Matrix) -> tuple[list[float], list[list[float]]]:
    """Return eigenvalues and eigenvectors using the Jacobi method."""
    n = len(matrix)
    if n == 0:
        raise ValueError("Matrix must not be empty")
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Make a symmetric copy
    sym_matrix = _make_symmetric(matrix)
    basis = eye(n)

    threshold = 0.0
    for _ in range(50):  # Maximum iterations
        max_off_diag = 0.0
        p, q = -1, -1

        # Find the largest off-diagonal element
        for i in range(n):
            for j in range(i + 1, n):
                if abs(sym_matrix[i][j]) > max_off_diag:
                    max_off_diag = abs(sym_matrix[i][j])
                    p, q = i, j

        if max_off_diag < threshold:
            break

        # Apply Givens rotation
        c, s, _ = _jacobi_rotation(sym_matrix[p][p], sym_matrix[q][q])
        if c == 0.0:
            continue

        # Rotate the matrix
        _apply_rotation(sym_matrix, p, q, c, s)

        # Rotate the basis
        for k in range(n):
            cp, cq = basis[k][p], basis[k][q]
            basis[k][p] = c * cp - s * cq
            basis[k][q] = s * cp + c * basis[k][q]

    eigenvalues = [sym_matrix[i][i] for i in range(n)]
    return eigenvalues, basis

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
    # Create a copy to avoid modifying the input
    matrix_copy = [row.copy() for row in matrix]
    eigenvalues, basis = _jacobi_eigendecomposition(matrix_copy)

    # Sort eigenvalues and reorder eigenvectors
    sorted_indices = sorted(range(len(eigenvalues)), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    basis = [[basis[j][i] for j in range(len(basis))] for i in sorted_indices]

    return eigenvalues, basis
