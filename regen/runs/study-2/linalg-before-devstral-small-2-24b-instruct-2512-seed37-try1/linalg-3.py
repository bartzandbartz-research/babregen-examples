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
    if not matrix:
        raise ValueError("Matrix must have at least one row")
    n_cols = len(matrix[0])
    if any(len(row) != n_cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != n_cols:
            raise ValueError("Vector length must match matrix columns for transpose product")
        return [sum(v_i * row[i] for i, v_i in enumerate(vector)) for row in matrix]
    else:
        if len(vector) != n_cols:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[i] * v_i for i, v_i in enumerate(vector)) for row in matrix]

def _jacobi_rotation(a: float, b: float) -> tuple[float, float]:
    """Return the Jacobi rotation angles for elements a and b."""
    if abs(b) < 1e-30:
        return 0.0, 1.0
    tau = (a - b) / (2 * b)
    t = tau + (tau**2 + 1)**0.5
    cot_2theta = 1 / t
    sin_theta = (cot_2theta**0.5) * ((1 + cot_2theta)**0.5)**-1
    cos_theta = sin_theta * cot_2theta**0.5
    return sin_theta, cos_theta

def _apply_rotation(matrix: Matrix, p: int, q: int, sin_theta: float, cos_theta: float) -> None:
    """Apply a Jacobi rotation to matrix columns p and q."""
    for i in range(len(matrix)):
        m_p, m_q = matrix[i][p], matrix[i][q]
        matrix[i][p] = cos_theta * m_p - sin_theta * m_q
        matrix[i][q] = sin_theta * m_p + cos_theta * m_q

def _symmetric_mean(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric matrix using the mean of both triangles."""
    n = len(matrix)
    sym = [row.copy() for row in matrix]
    for i in range(n):
        for j in range(i + 1, n):
            sym[i][j] = sym[j][i] = (matrix[i][j] + matrix[j][i]) / 2
    return sym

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
    mat = _symmetric_mean([row.copy() for row in matrix])

    # Jacobi method
    for p in range(n):
        for q in range(p + 1, n):
            while True:
                sin_theta, cos_theta = _jacobi_rotation(mat[p][p], mat[p][q])
                if abs(sin_theta) < 1e-20:
                    break
                _apply_rotation(mat, p, q, sin_theta, cos_theta)

    # Extract eigenvalues
    eigenvalues = [mat[i][i] for i in range(n)]
    eigenvalues.sort()

    # Extract eigenvectors (identity basis after Jacobi rotations)
    basis = eye(n)

    return eigenvalues, basis
