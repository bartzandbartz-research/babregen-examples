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
        raise ValueError("Vectors must have the same length")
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
        raise ValueError("Matrix cannot be empty")
    n = len(matrix)
    if transpose:
        if any(len(row) != 1 for row in matrix):
            raise ValueError("Matrix must be a single column when transposed")
        if len(vector) != n:
            raise ValueError("Vector length does not match matrix rows")
        return [sum(row[0] * v for row, v in zip(matrix, vector)) for _ in range(1)]
    else:
        if len(vector) != n:
            raise ValueError("Vector length does not match matrix rows")
        return [sum(m * v for m, v in zip(row, vector)) for row in matrix]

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
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Create a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Make symmetric by averaging upper and lower triangles
    for i in range(n):
        for j in range(i, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2

    # Jacobi method for eigendecomposition
    basis = eye(n)
    for _ in range(50):  # Sufficient iterations for convergence
        for p in range(n):
            for q in range(p + 1, n):
                if abs(mat[p][q]) > 1e-10:
                    # Compute Jacobi rotation
                    theta = (mat[q][q] - mat[p][p]) / (2 * mat[p][q])
                    t = 1.0 / (abs(theta) + (theta**2 + 1)**0.5)
                    c = 1.0 / (t + theta)
                    s = t * c

                    # Apply rotation to matrix
                    for k in range(n):
                        apk = mat[k][p]
                        aqk = mat[k][q]
                        mat[k][p] = c * apk - s * aqk
                        mat[k][q] = s * apk + c * aqk

                    # Apply rotation to basis
                    for k in range(n):
                        bpk = basis[k][p]
                        bqk = basis[k][q]
                        basis[k][p] = c * bpk - s * bqk
                        basis[k][q] = s * bpk + c * bqk

    # Extract eigenvalues and sort
    eigenvalues = [mat[i][i] for i in range(n)]
    eigenvalues.sort()

    # Sort basis columns by eigenvalue
    sorted_basis = [None] * n
    for i in range(n):
        max_col = 0
        max_val = abs(basis[0][i])
        for j in range(1, n):
            if abs(basis[j][i]) > max_val:
                max_col = j
                max_val = abs(basis[j][i])
        sorted_basis[i] = basis[max_col]

    return eigenvalues, sorted_basis
