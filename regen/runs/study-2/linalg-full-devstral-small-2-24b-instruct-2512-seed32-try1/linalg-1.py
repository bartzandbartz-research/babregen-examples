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
            raise ValueError("Vector length must match matrix rows when transposed.")
        return [sum(vector[i] * row[j] for i in range(rows)) for j in range(cols)]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns.")
        return [sum(row[j] * vector[j] for j in range(cols)) for row in matrix]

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
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square.")

    # Make a mutable copy of the symmetric matrix
    m = [row.copy() for row in matrix]
    for i in range(n):
        for j in range(i + 1, n):
            m[i][j] = m[j][i] = (m[i][j] + m[j][i]) / 2

    # Cyclic Jacobi method
    for _ in range(n * n):
        max_off_diag = 0.0
        p, q = -1, -1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(m[i][j]) > max_off_diag:
                    max_off_diag = abs(m[i][j])
                    p, q = i, j
        if max_off_diag < 1e-10:
            break

        a = m[p][p]
        b = m[q][q]
        c = m[p][q]

        if a == b:
            tau = 0.5
        else:
            t = (b - a) / (2 * c)
            tau = 1.0 / abs(t) + t
            if t < 0:
                tau = -tau

        s = tau / (1 + tau * tau)**0.5
        c = 1 / (1 + s**2)**0.5

        for k in range(n):
            mpk = m[p][k]
            mqk = m[q][k]
            m[p][k] = c * mpk - s * mqk
            m[q][k] = s * mpk + c * mqk

        for k in range(n):
            mpk = m[k][p]
            mqk = m[k][q]
            m[k][p] = c * mpk - s * mqk
            m[k][q] = s * mpk + c * mqk

        m[p][p] = c**2 * a - 2 * s * c * b + s**2 * b
        m[q][q] = s**2 * a + 2 * s * c * b + c**2 * b

    eigenvalues = [m[i][i] for i in range(n)]
    basis = [[0.0] * n for _ in range(n)]

    # Extract eigenvectors from the rotated matrix
    for i in range(n):
        basis[i][i] = 1.0

    # Reconstruct eigenvectors
    for i in range(n):
        v = [0.0] * n
        v[i] = 1.0
        for _ in range(n):
            m_i = [row[i] for row in basis]
            v = dot(basis, v)
        basis[i] = v

    # Sort eigenvalues and eigenvectors
    indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in indices]
    basis = [[basis[j][i] for j in range(n)] for i in indices]

    return eigenvalues, basis
