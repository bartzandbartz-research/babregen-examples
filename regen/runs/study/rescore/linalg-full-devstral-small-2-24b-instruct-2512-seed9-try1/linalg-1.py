"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from typing import Sequence
import math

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
    if transpose:
        if len(vector) != len(matrix):
            raise ValueError("Vector length must match number of rows")
        return [sum(row[i] * vector[i] for i in range(len(vector))) for row in matrix]
    else:
        if len(matrix) == 0 or len(vector) != len(matrix[0]):
            raise ValueError("Vector length must match number of columns")
        return [sum(row[j] * vector[j] for j in range(len(vector))) for row in matrix]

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
    if not matrix or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("Matrix must be square and non-empty")

    # Create a symmetric copy to avoid modifying the input
    n = len(matrix)
    sym_matrix = [[(matrix[i][j] + matrix[j][i]) / 2 for j in range(n)] for i in range(n)]

    # Cyclic Jacobi method
    basis = eye(n)
    eigenvalues = [sym_matrix[i][i] for i in range(n)]

    max_iterations = 100
    threshold = 1e-12

    for _ in range(max_iterations):
        max_off_diag = 0
        p, q = 0, 1

        for i in range(n):
            for j in range(i + 1, n):
                if abs(sym_matrix[i][j]) > max_off_diag:
                    max_off_diag = abs(sym_matrix[i][j])
                    p, q = i, j

        if max_off_diag < threshold:
            break

        # Compute rotation angle
        delta = eigenvalues[q] - eigenvalues[p]
        if abs(delta) < threshold:
            t = sym_matrix[q][p] / eigenvalues[p]
        else:
            tau = 2 * sym_matrix[p][q] / delta
            t = tau / (1 + abs(tau) * (abs(tau) + math.sqrt(4 + tau*tau)))

        # Apply rotation
        c = 1 / math.sqrt(1 + t*t)
        s = t * c

        # Update eigenvalues
        temp_p = eigenvalues[p] - t * sym_matrix[q][p]
        eigenvalues[p] = temp_p + t * (sym_matrix[p][q] - t * temp_p)
        eigenvalues[q] = temp_p + (sym_matrix[p][q] - t * temp_p)

        # Update matrix
        for i in range(n):
            if i != p and i != q:
                temp = sym_matrix[i][p]
                sym_matrix[i][p] = temp - s * (sym_matrix[i][q] + t * temp)
                sym_matrix[i][q] = temp - s * (sym_matrix[i][p] + t * sym_matrix[i][q])
                sym_matrix[p][i] = sym_matrix[i][p]
                sym_matrix[q][i] = sym_matrix[i][q]

        temp_p = sym_matrix[p][q]
        sym_matrix[p][q] = 0
        sym_matrix[q][p] = 0

        # Update basis
        for i in range(n):
            temp_p = basis[i][p]
            basis[i][p] = c * temp_p - s * basis[i][q]
            basis[i][q] = s * temp_p + c * basis[i][q]

    # Sort eigenvalues and corresponding eigenvectors
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues = [eigenvalues[i] for i in sorted_indices]
    basis = [[basis[i][j] for j in range(n)] for i in sorted_indices]

    return eigenvalues, basis
