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
    m = len(matrix[0])
    if any(len(row) != m for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != n:
            raise ValueError("Vector length must match matrix rows")
        return [sum(vector[i] * row[j] for i in range(n)) for j in range(m)]
    else:
        if len(vector) != m:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[i] * vector[i] for i in range(m)) for row in matrix]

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

    # Make a symmetric copy of the matrix
    mat = [row.copy() for row in matrix]
    for i in range(n):
        for j in range(i + 1, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2

    # Jacobi method for eigendecomposition
    basis = eye(n)
    eigenvalues = [0.0] * n

    def rotation_matrix(p, q, c, s):
        rot = eye(n)
        rot[p][p] = c
        rot[q][q] = c
        rot[p][q] = -s
        rot[q][p] = s
        return rot

    max_iterations = 50 * n
    for _ in range(max_iterations):
        # Find the largest off-diagonal element
        max_off = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(mat[i][j]) > max_off:
                    max_off = abs(mat[i][j])
                    p, q = i, j

        if max_off < 1e-10:
            break

        # Apply Jacobi rotation
        theta = mat[q][q] - mat[p][p]
        if abs(theta) < 1e-10:
            t = mat[q][p] / (mat[p][p] + mat[q][q])
        else:
            t = mat[q][p] / theta
        t /= abs(t) + (t**2 + 1)**0.5

        c = 1 / (1 + t**2)**0.5
        s = t * c

        # Update the matrix
        temp_p = [0.0] * n
        temp_q = [0.0] * n
        for k in range(n):
            temp_p[k] = mat[p][k]
            temp_q[k] = mat[q][k]
            mat[p][k] = c * temp_p[k] - s * temp_q[k]
            mat[q][k] = s * temp_p[k] + c * temp_q[k]

        for k in range(n):
            temp_p[k] = mat[k][p]
            temp_q[k] = mat[k][q]
            mat[k][p] = c * temp_p[k] - s * temp_q[k]
            mat[k][q] = s * temp_p[k] + c * temp_q[k]

        # Update the basis
        rot = rotation_matrix(p, q, c, s)
        new_basis = []
        for i in range(n):
            new_row = [0.0] * n
            for j in range(n):
                new_row[j] = sum(rot[i][k] * basis[k][j] for k in range(n))
            new_basis.append(new_row)
        basis = new_basis

    eigenvalues = [mat[i][i] for i in range(n)]
    eigenvalues.sort()

    # Sort the basis according to eigenvalues
    sorted_basis = [None] * n
    for i in range(n):
        max_col = 0
        max_val = -1.0
        for j in range(n):
            if abs(basis[j][i]) > max_val:
                max_col = j
                max_val = abs(basis[j][i])
        sorted_basis[i] = basis[max_col]

    return eigenvalues, sorted_basis
