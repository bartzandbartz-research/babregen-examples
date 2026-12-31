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
    rows = len(matrix)
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != cols:
            raise ValueError("Vector length does not match matrix columns")
        return [sum(row[i] * vector[i] for i in range(cols)) for row in matrix]
    else:
        if len(vector) != rows:
            raise ValueError("Vector length does not match matrix rows")
        return [sum(row[j] * vector[i] for j in range(cols)) for i, row in enumerate(matrix)]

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

    # Make a copy to ensure we don't modify the input
    mat = [row.copy() for row in matrix]

    # Symmetrize the matrix by taking the mean of (i,j) and (j,i)
    for i in range(n):
        for j in range(i, n):
            avg = (mat[i][j] + mat[j][i]) / 2.0
            mat[i][j] = avg
            mat[j][i] = avg

    # Implement the cyclic Jacobi method for eigendecomposition
    eigenvalues = [0.0] * n
    eigenvectors = eye(n)

    for _ in range(100):  # Sufficient iterations for convergence
        max_off_diag = 0.0
        p, q = 0, 1

        # Find the largest off-diagonal element
        for i in range(n):
            for j in range(i + 1, n):
                if abs(mat[i][j]) > max_off_diag:
                    max_off_diag = abs(mat[i][j])
                    p, q = i, j

        if max_off_diag < 1e-10:  # Convergence threshold
            break

        # Compute the Jacobi rotation
        theta = (mat[q][q] - mat[p][p]) / (2 * mat[p][q])
        t = 1.0 / abs(theta) if abs(theta) > 1e-10 else 1.0
        c = 1.0 / (t + theta**2)**0.5
        s = t * c

        # Apply rotation to matrix
        temp_p, temp_q = mat[p][p], mat[q][q]
        mat[p][p] = c**2 * temp_p - 2 * s * c * mat[p][q] + s**2 * temp_q
        mat[q][q] = s**2 * temp_p + 2 * s * c * mat[p][q] + c**2 * temp_q
        mat[p][q] = mat[q][p] = 0.0

        # Update other elements
        for k in range(n):
            if k != p and k != q:
                temp_k = mat[p][k]
                mat[p][k] = c * temp_k - s * mat[q][k]
                mat[k][p] = mat[p][k]
                temp_k = mat[q][k]
                mat[q][k] = s * temp_k + c * mat[p][k]
                mat[k][q] = mat[q][k]

        # Apply rotation to eigenvectors
        for k in range(n):
            temp_k = eigenvectors[k][p]
            eigenvectors[k][p] = c * temp_k - s * eigenvectors[k][q]
            eigenvectors[k][q] = s * temp_k + c * eigenvectors[k][p]

    # Extract eigenvalues from the diagonal
    for i in range(n):
        eigenvalues[i] = mat[i][i]

    # Sort eigenvalues and eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues.sort()
    eigenvectors = [eigenvectors[i] for i in sorted_indices]

    return eigenvalues, eigenvectors
