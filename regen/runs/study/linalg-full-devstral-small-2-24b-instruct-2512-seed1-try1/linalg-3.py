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
        raise ValueError("Matrix cannot be empty")
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("All rows must have the same length")
    if transpose:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns")
        return [sum(row[i] * vector[i] for i in range(cols)) for row in matrix]
    else:
        if len(vector) != cols:
            raise ValueError("Vector length must match matrix columns")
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
        raise ValueError("Matrix cannot be empty")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square")

    # Create a symmetric copy to avoid modifying the input
    sym_matrix = [[(matrix[i][j] + matrix[j][i]) / 2 for j in range(n)] for i in range(n)]

    # Cyclic Jacobi method for eigendecomposition
    basis = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    eigenvalues = [sym_matrix[i][i] for i in range(n)]

    max_iterations = 10 * n
    threshold = 1e-12

    for _ in range(max_iterations):
        # Find the largest off-diagonal element
        max_off = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(sym_matrix[i][j]) > max_off:
                    max_off = abs(sym_matrix[i][j])
                    p, q = i, j

        if max_off < threshold:
            break

        # Compute the Jacobi rotation
        delta = sym_matrix[q][q] - sym_matrix[p][p]
        tau = (delta + ((sym_matrix[q][q] - sym_matrix[p][p])**2 +
                        4 * sym_matrix[p][q]**2)**0.5) / (2 * sym_matrix[p][q])

        if tau == 0:
            tau = 1.0

        t = 1 / (tau * abs(tau))
        c = tau.abs()**0.5
        s = t / (tau + delta * t)

        # Apply rotation to matrix and basis
        for k in range(n):
            temp_p = sym_matrix[p][k]
            temp_q = sym_matrix[q][k]

            sym_matrix[p][k] = c * temp_p - s * temp_q
            sym_matrix[q][k] = s * temp_p + c * temp_q

        eigenvalues[p], eigenvalues[q] = sym_matrix[p][p], sym_matrix[q][q]

        for k in range(n):
            temp_p = basis[k][p]
            temp_q = basis[k][q]

            basis[k][p] = c * temp_p - s * temp_q
            basis[k][q] = s * temp_p + c * temp_q

    # Sort eigenvalues and reorder basis columns accordingly
    eigen_pairs = list(zip(eigenvalues, zip(*basis)))
    eigen_pairs.sort()
    eigenvalues, basis_cols = zip(*eigen_pairs)
    basis = [list(col) for col in basis_cols]

    return list(eigenvalues), basis
