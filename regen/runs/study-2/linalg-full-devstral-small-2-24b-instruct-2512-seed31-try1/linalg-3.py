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
        raise ValueError("Matrix must not be empty.")
    rows = len(matrix)
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length.")
    if transpose:
        if len(vector) != rows:
            raise ValueError("Vector length must match matrix rows for transpose.")
        return [sum(matrix[i][j] * vector[i] for i in range(rows)) for j in range(cols)]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns.")
        return [sum(matrix[i][j] * vector[j] for j in range(cols)) for i in range(rows)]

def _jacobi_rotation(a: float, b: float) -> tuple[float, float]:
    """Return (cos θ, sin θ) such that [a b; b c] becomes diagonal."""
    if a == 0.0 and b == 0.0:
        return (1.0, 0.0)
    tau = b / a if abs(b) > abs(a) else a / b
    t = (1.0 - tau**2)**0.5 * (tau + 1.0) / abs(tau)
    c = 1.0 / (t**2 + 1)**0.5
    s = t * c
    return (c, s)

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
    # Work on a copy to avoid mutating the input
    mat = [row.copy() for row in matrix]
    # Symmetrize by averaging upper and lower triangles
    for i in range(n):
        for j in range(i + 1, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2.0
    # Jacobi iterations to diagonalize the matrix
    for _ in range(5 * n**2):
        max_off = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(mat[i][j]) > max_off:
                    max_off = abs(mat[i][j])
                    p, q = i, j
        if max_off < 1e-10:
            break
        c, s = _jacobi_rotation(mat[p][p], mat[p][q])
        # Apply rotation to columns p and q
        for k in range(n):
            cpk, cqk = mat[p][k], mat[q][k]
            mat[p][k] = c * cpk - s * cqk
            mat[q][k] = s * cpk + c * cqk
        # Apply rotation to rows p and q
        for k in range(n):
            cpp, qpp = mat[k][p], mat[k][q]
            mat[k][p] = c * cpp - s * qpp
            mat[k][q] = s * cpp + c * qpp
    # Extract eigenvalues and eigenvectors
    eigenvalues = [mat[i][i] for i in range(n)]
    basis = [[0.0] * n for _ in range(n)]
    for i in range(n):
        basis[i][i] = 1.0
    # Back-substitute to find eigenvectors (approximate)
    for i in range(n):
        if eigenvalues[i] == 0.0:
            continue
        for j in range(i + 1, n):
            if mat[i][j] != 0.0:
                factor = -mat[i][j] / (eigenvalues[j] - eigenvalues[i])
                for k in range(n):
                    basis[k][j] += factor * basis[k][i]
    # Normalize eigenvectors
    for j in range(n):
        norm = sum(basis[i][j]**2 for i in range(n))**0.5
        if norm > 1e-12:
            for i in range(n):
                basis[i][j] /= norm
    # Sort eigenvalues and eigenvectors by increasing eigenvalue (using real part for comparison)
    indices = sorted(range(n), key=lambda i: eigenvalues[i].real if isinstance(eigenvalues[i], complex) else eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in indices]
    basis = [[basis[i][j] for j in indices] for i in range(n)]
    return eigenvalues, basis
