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
    n_cols = len(matrix[0])
    if any(len(row) != n_cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != n_cols:
            raise ValueError("Vector length must match number of rows")
        return [sum(row[i] * vector[j] for j, row in enumerate(matrix)) for i in range(n_cols)]
    else:
        if len(vector) != n_cols:
            raise ValueError("Vector length must match number of columns")
        return [sum(row[j] * vector[j] for j in range(n_cols)) for row in matrix]

def _symmetric_mean(matrix: Matrix) -> list[list[float]]:
    """Return a symmetric matrix with the mean of each pair of elements."""
    n = len(matrix)
    result = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(matrix[i][j])
            else:
                row.append((matrix[i][j] + matrix[j][i]) / 2)
        result.append(row)
    return result

def _jacobi_rotation(a: float, b: float) -> tuple[float, float, float, float]:
    """Return the rotation that zeros b in [a b; b c]."""
    if abs(b) < 1e-10:
        return 1.0, 0.0, a, (a*a + b*b)**0.5
    tau = (a - (a*a + b*b)**0.5) / b
    t = tau / abs(tau) * (1 + tau*tau)**0.5
    c = 1 / (1 + t*t)**0.5
    s = t * c
    r = a - b*t
    return c, s, r, (r*r + b*b)**0.5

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
        raise ValueError("Matrix must have at least one row")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Convert to list of lists and make symmetric
    mat = _symmetric_mean([list(row) for row in matrix])

    # Jacobi method
    basis = eye(n)
    eigenvalues = [mat[i][i] for i in range(n)]

    def update_eigenvalues(i, j, c, s):
        eigenvalues[i] = mat[i][i]
        eigenvalues[j] = mat[j][j]

    def rotate(i, j):
        nonlocal mat
        c, s, r, p = _jacobi_rotation(mat[i][i], mat[i][j])
        mat[i][i] = r
        mat[j][j] = p
        if i != 0 or j != 1:
            update_eigenvalues(i, j, c, s)
        # Apply rotation to matrix
        for k in range(n):
            if k != i and k != j:
                mat[i][k], mat[j][k] = c*mat[i][k]-s*mat[j][k], s*mat[i][k]+c*mat[j][k]
                mat[k][i], mat[k][j] = c*mat[k][i]-s*mat[k][j], s*mat[k][i]+c*mat[k][j]
        # Apply rotation to basis
        for k in range(n):
            basis[i][k], basis[j][k] = c*basis[i][k]-s*basis[j][k], s*basis[i][k]+c*basis[j][k]

    # Main loop
    for _ in range(50):
        max_off = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i+1, n):
                if abs(mat[i][j]) > max_off:
                    max_off = abs(mat[i][j])
                    p, q = i, j
        if max_off < 1e-10:
            break
        rotate(p, q)

    # Sort eigenvalues and corresponding eigenvectors
    indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in indices]
    basis = [[basis[j][i] for j in range(n)] for i in indices]

    return eigenvalues, basis
