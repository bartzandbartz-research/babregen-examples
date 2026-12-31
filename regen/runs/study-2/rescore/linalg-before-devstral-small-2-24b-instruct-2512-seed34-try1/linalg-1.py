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
        raise ValueError("Matrix must have at least one row.")
    rows = len(matrix)
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length.")
    if transpose:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns when transposed.")
        return [sum(matrix[i][j] * vector[j] for j in range(cols)) for i in range(rows)]
    else:
        if len(vector) != rows:
            raise ValueError("Vector length must match matrix rows.")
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
        raise ValueError("Matrix must not be empty.")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square.")

    # Make a copy to avoid modifying the input
    mat = [row.copy() for row in matrix]

    # Symmetrize the matrix
    for i in range(n):
        for j in range(i, n):
            mat[i][j] = mat[j][i] = (mat[i][j] + mat[j][i]) / 2

    # Cyclic Jacobi method
    basis = eye(n)
    for p in range(n):
        for q in range(p + 1, n):
            # Compute off-diagonal element
            sum_pq = mat[p][p] + mat[q][q]
            delta_sq = (mat[p][p] - mat[q][q]) ** 2 + 4 * mat[p][q] ** 2
            tau = (delta_sq == 0) * 1 + (delta_sq != 0) * ((sum_pq - delta_sq ** 0.5) / (2 * mat[p][q]))
            t = tau / ((1 + tau ** 2) ** 0.5)

            # Apply rotation to basis
            c = (1 + t ** 2) ** -0.5
            s = t * c
            for i in range(n):
                basis[i][p], basis[i][q] = c * basis[i][p] - s * basis[i][q], s * basis[i][p] + c * basis[i][q]

            # Apply rotation to matrix
            mat[p], mat[q] = (mat[p] * c ** 2 + mat[q] * s ** 2 - t * (mat[p][q] + mat[q][p]) / 2,
                              mat[q] * c ** 2 + mat[p] * s ** 2 + t * (mat[p][q] + mat[q][p]) / 2)
            for i in range(n):
                if i != p and i != q:
                    mat[i][p], mat[i][q] = (c * mat[i][p] - s * mat[i][q],
                                           s * mat[i][p] + c * mat[i][q])
                    mat[p][i], mat[q][i] = (c * mat[p][i] - s * mat[q][i],
                                           s * mat[p][i] + c * mat[q][i])
            mat[p][p], mat[q][q] = (c ** 2 * mat[p][p] + s ** 2 * mat[q][q] - t * (mat[p][q] + mat[q][p]) / 2,
                                    s ** 2 * mat[p][p] + c ** 2 * mat[q][q] + t * (mat[p][q] + mat[q][p]) / 2)

    eigenvalues = [row[i] for i, row in enumerate(mat)]
    return sorted(eigenvalues), basis
