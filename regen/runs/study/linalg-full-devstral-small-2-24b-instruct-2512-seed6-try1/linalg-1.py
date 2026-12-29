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
        raise ValueError("Matrix must have at least one row")
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns for transpose")
        return [sum(row[i] * vector_val for i, row in enumerate(matrix)) for vector_val in vector]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns")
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
        raise ValueError("Matrix must not be empty")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Make a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Symmetrize the matrix
    for i in range(n):
        for j in range(i+1, n):
            mat[i][j] = (mat[i][j] + mat[j][i]) / 2
            mat[j][i] = mat[i][j]

    # Cyclic Jacobi method for eigendecomposition
    max_sweeps = 5 * n**2
    threshold = 1e-30

    def rotation_matrix(a, b, c, d):
        """Return the Jacobi rotation matrix for off-diagonal elements."""
        if a == b:
            return [[1.0, 0.0], [0.0, 1.0]]
        tau = (d - c) / (2 * b)
        t = 1.0 if abs(tau) > 1 else tau
        t = -t / (abs(t) + (t**2 + 1)**0.5)
        cs = 1 / (1 + t*t)**0.5
        ss = t * cs
        return [[cs, -ss], [ss, cs]]

    def apply_rotation(mat, p, q, J):
        """Apply rotation matrix to columns of mat."""
        for i in range(n):
            a = mat[i][p]
            b = mat[i][q]
            mat[i][p] = J[0][0]*a + J[1][0]*b
            mat[i][q] = -J[1][0]*a + J[0][0]*b

    for sweep in range(max_sweeps):
        max_off_diag = 0
        for p in range(n-1):
            for q in range(p+1, n):
                if abs(mat[p][q]) > max_off_diag:
                    max_off_diag = abs(mat[p][q])

        if max_off_diag < threshold:
            break

        for p in range(n-1):
            for q in range(p+1, n):
                if abs(mat[p][q]) > threshold:
                    a = mat[p][p]
                    b = mat[p][q]
                    c = mat[q][p]
                    d = mat[q][q]

                    J = rotation_matrix(a, b, c, d)
                    apply_rotation(mat, p, q, J)

                    # Apply inverse rotation to rows
                    for i in range(n):
                        a = mat[i][p]
                        b = mat[i][q]
                        mat[i][p] = J[0][0]*a + J[0][1]*b
                        mat[i][q] = -J[1][0]*a + J[1][1]*b

    # Extract eigenvalues and eigenvectors
    eigenvalues = [mat[i][i] for i in range(n)]
    basis = [[mat[i][j] for j in range(n)] for i in range(n)]

    # Normalize eigenvectors
    for j in range(n):
        norm = sum(basis[i][j]**2 for i in range(n))**0.5
        if norm > 0:
            basis[:,j] = [basis[i][j]/norm for i in range(n)]

    # Sort eigenvalues and eigenvectors
    pairs = sorted(zip(eigenvalues, zip(*basis)), key=lambda x: x[0])
    eigenvalues_sorted = [p[0] for p in pairs]
    basis_sorted = [list(p[1][i] for i in range(n)) for p in pairs]

    return eigenvalues_sorted, basis_sorted
