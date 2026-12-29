"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

import math
from collections.abc import Sequence

Matrix = Sequence[Sequence[float]]

__all__ = ["plus", "minus", "eye", "dot", "eigh"]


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
        raise ValueError("vectors must have the same length")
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
        raise ValueError("vectors must have the same length")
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
        raise ValueError("dimension must be at least 1")
    return [
        [1.0 if i == j else 0.0 for j in range(dimension)]
        for i in range(dimension)
    ]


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
    row_count = len(matrix)
    if row_count == 0:
        if len(vector) != 0:
            raise ValueError("vector length does not fit the matrix")
        return []

    column_count = len(matrix[0])
    if any(len(row) != column_count for row in matrix):
        raise ValueError("matrix rows must have equal length")

    expected_length = row_count if transpose else column_count
    if len(vector) != expected_length:
        raise ValueError("vector length does not fit the matrix")

    if transpose:
        return [
            sum(vector[i] * matrix[i][j] for i in range(row_count))
            for j in range(column_count)
        ]
    return [
        sum(row[j] * vector[j] for j in range(column_count))
        for row in matrix
    ]


def _jacobi_t(app: float, aqq: float, apq: float) -> float:
    """Return the smaller tangent of the Jacobi rotation angle."""
    delta = aqq - app
    if delta == 0.0:
        return 1.0

    tau = (delta / apq) * 0.5
    if math.isinf(tau):
        # This is the limiting form of the stable expression below.
        return apq / delta

    denominator = abs(tau) + math.hypot(1.0, tau)
    if math.isinf(denominator):
        return apq / delta
    return math.copysign(1.0, tau) / denominator


def eigh(matrix: Matrix) -> tuple[list[float], list[list[float]]]:
    """Return the eigenvalues and an orthonormal basis of eigenvectors of a symmetric matrix.

    The eigenvalues come in increasing order. Column ``k`` of the basis is the eigenvector of eigenvalue ``k``: with ``basis[i][k]`` as its coordinate ``i``, the matrix equals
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
    n = len(matrix)
    if n == 0:
        raise ValueError("matrix must not be empty")

    rows = []
    for row in matrix:
        if len(row) != n:
            raise ValueError("matrix must be square")
        rows.append([float(value) for value in row])

    # Work on a symmetric copy, using both triangles of the argument.
    a = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if i == j:
                value = rows[i][i]
            else:
                value = (rows[i][j] + rows[j][i]) / 2.0
            a[i][j] = value
            a[j][i] = value

    # Columns of vectors are the eigenvectors accumulated by the rotations.
    vectors = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    # Cyclic Jacobi diagonalization.  The rotation formulas use app - t*apq
    # and aqq + t*apq, which also preserve small eigenvalues after cancellation.
    for _ in range(100):
        rotated = False
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if apq == 0.0:
                    continue

                app = a[p][p]
                aqq = a[q][q]
                t = _jacobi_t(app, aqq, apq)
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c

                for k in range(n):
                    if k == p or k == q:
                        continue
                    akp = a[k][p]
                    akq = a[k][q]
                    new_kp = c * akp - s * akq
                    new_kq = s * akp + c * akq
                    a[k][p] = new_kp
                    a[p][k] = new_kp
                    a[k][q] = new_kq
                    a[q][k] = new_kq

                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = 0.0
                a[q][p] = 0.0

                for i in range(n):
                    vip = vectors[i][p]
                    viq = vectors[i][q]
                    vectors[i][p] = c * vip - s * viq
                    vectors[i][q] = s * vip + c * viq

                rotated = True

        if not rotated:
            break

    order = sorted(range(n), key=lambda k: a[k][k])
    eigenvalues = [a[k][k] for k in order]
    basis = [[vectors[i][k] for k in order] for i in range(n)]
    return eigenvalues, basis
