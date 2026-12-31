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
    if not matrix:
        raise ValueError("Matrix must have at least one row.")
    rows = len(matrix)
    cols = len(matrix[0])
    if transpose:
        if len(vector) != rows:
            raise ValueError("Vector length does not match matrix rows.")
        return [sum(matrix[i][j] * vector[i] for i in range(rows)) for j in range(cols)]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length does not match matrix columns.")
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
        raise ValueError("Matrix must have at least one row.")
    n = len(matrix)
    for row in matrix:
        if len(row) != n:
            raise ValueError("Matrix must be square.")
    # Make a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]
    # Symmetrize the matrix
    for i in range(n):
        for j in range(i, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2
    # Cyclic Jacobi method to compute eigenvalues and eigenvectors
    V = eye(n)
    for _ in range(50 * n):  # Enough iterations for convergence
        max_off_diag = 0.0
        max_i, max_j = -1, -1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(mat[i][j]) > max_off_diag:
                    max_off_diag = abs(mat[i][j])
                    max_i, max_j = i, j
        if max_off_diag < 1e-10:
            break  # Converged
        # Apply Jacobi rotation to eliminate mat[i][j]
        c, s = _jacobi_rotation(mat[max_i][max_j], mat[max_j][max_j] - mat[max_i][max_i])
        _rotate(mat, max_i, max_j, c, s)
        _rotate(V, max_i, max_j, c, s)
    # Extract eigenvalues and sort them
    eigenvalues = [mat[i][i] for i in range(n)]
    eigenvalues.sort()
    # Sort eigenvectors accordingly
    basis = [None] * n
    for i in range(n):
        max_k = 0
        max_val = abs(V[0][i])
        for k in range(1, n):
            val = abs(V[k][i])
            if val > max_val:
                max_val = val
                max_k = k
        basis[i] = V[max_k]
    return eigenvalues, basis

def _jacobi_rotation(delta: float, s_minus_d: float) -> tuple[float, float]:
    """Compute the Jacobi rotation angles."""
    if delta == 0.0:
        return 1.0, 0.0
    tau = (s_minus_d + ((s_minus_d**2 + delta**2)**0.5)) / delta
    t = tau * (1 + abs(tau)) / (abs(tau) + 1)
    c = 1 / (t**2 + 1)**0.5
    s = t * c
    return c, s

def _rotate(matrix: list[list[float]], i: int, j: int, c: float, s: float) -> None:
    """Apply a Jacobi rotation to the matrix."""
    for k in range(len(matrix)):
        if k != i and k != j:
            a_ik = matrix[i][k]
            a_jk = matrix[j][k]
            matrix[i][k] = c * a_ik - s * a_jk
            matrix[j][k] = s * a_ik + c * a_jk
    a_i = matrix[i][i]
    a_j = matrix[j][j]
    matrix[i][i] = c**2 * a_i - 2 * s * c * matrix[i][j] + s**2 * a_j
    matrix[j][j] = s**2 * a_i + 2 * s * c * matrix[i][j] + c**2 * a_j
    matrix[i][j] = matrix[j][i] = 0.0

def _rotate_vectors(V: list[list[float]], i: int, j: int, c: float, s: float) -> None:
    """Apply a Jacobi rotation to the eigenvectors."""
    for k in range(len(V)):
        v_ik = V[i][k]
        v_jk = V[j][k]
        V[i][k] = c * v_ik - s * v_jk
        V[j][k] = s * v_ik + c * v_jk
