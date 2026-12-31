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


def dot(
    matrix: Matrix, vector: Sequence[float], transpose: bool = False
) -> list[float]:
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
    if transpose:
        if len(vector) != row_count:
            raise ValueError("vector length does not match the number of rows")
        column_count = len(matrix[0]) if row_count else 0
        if any(len(row) != column_count for row in matrix):
            raise ValueError("matrix rows must have equal length")
        return [
            sum(vector[i] * matrix[i][j] for i in range(row_count))
            for j in range(column_count)
        ]

    vector_length = len(vector)
    if any(len(row) != vector_length for row in matrix):
        raise ValueError("vector length does not match the number of columns")
    return [
        sum(row[j] * vector[j] for j in range(vector_length))
        for row in matrix
    ]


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
    if any(len(row) != n for row in matrix):
        raise ValueError("matrix must be square")

    # Work on a symmetric copy, using both triangles of the argument.
    a = [
        [(matrix[i][j] + matrix[j][i]) * 0.5 for j in range(n)]
        for i in range(n)
    ]
    basis = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    # Cyclic Jacobi rotations.  The rotation on (p, q) is
    # [[c, s], [-s, c]], and basis is multiplied by the same rotation.
    for _ in range(100):
        off_diagonal = max(
            (abs(a[i][j]) for i in range(n) for j in range(i + 1, n)),
            default=0.0,
        )
        scale = max(abs(value) for row in a for value in row)
        if off_diagonal == 0.0 or (
            scale > 0.0 and off_diagonal <= 1e-15 * scale
        ):
            break

        rotated = False
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if apq == 0.0:
                    continue

                app = a[p][p]
                aqq = a[q][q]
                denominator = 2.0 * apq
                if denominator == 0.0:
                    # The coupling is below the resolution of the arithmetic.
                    a[p][q] = a[q][p] = 0.0
                    rotated = True
                    continue

                tau = (aqq - app) / denominator
                # Use the smaller root of t^2 + 2*tau*t - 1 = 0.
                if tau >= 0.0:
                    t = 1.0 / (tau + math.hypot(1.0, tau))
                else:
                    t = -1.0 / (-tau + math.hypot(1.0, tau))
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c

                # These forms avoid forming the large diagonal entries again.
                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = a[q][p] = 0.0

                for k in range(n):
                    if k == p or k == q:
                        continue
                    akp = a[k][p]
                    akq = a[k][q]
                    a[k][p] = a[p][k] = c * akp - s * akq
                    a[k][q] = a[q][k] = s * akp + c * akq

                for i in range(n):
                    bip = basis[i][p]
                    biq = basis[i][q]
                    basis[i][p] = c * bip - s * biq
                    basis[i][q] = s * bip + c * biq
                rotated = True

        if not rotated:
            break

    order = sorted(range(n), key=lambda k: a[k][k])
    eigenvalues = [a[k][k] for k in order]
    ordered_basis = [
        [basis[i][k] for k in order]
        for i in range(n)
    ]
    return eigenvalues, ordered_basis
