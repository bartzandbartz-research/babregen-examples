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
    column_count = len(matrix[0]) if row_count else 0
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
    if n == 0 or any(len(row) != n for row in matrix):
        raise ValueError("matrix must be non-empty and square")

    # Work on a symmetric copy, using the mean of the two triangles.
    work = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            value = (matrix[i][j] + matrix[j][i]) / 2.0
            work[i][j] = value
            work[j][i] = value

    # Columns of basis accumulate the Jacobi rotations.
    basis = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    # Cyclic Jacobi diagonalization.  The relative stopping criterion also
    # works when all entries are very small or very large.
    for _ in range(100):
        scale = max(abs(value) for row in work for value in row)
        off_diagonal = max(
            (
                abs(work[i][j])
                for i in range(n)
                for j in range(i + 1, n)
            ),
            default=0.0,
        )
        if off_diagonal == 0.0 or (
            scale > 0.0 and off_diagonal <= 1e-15 * scale
        ):
            break

        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = work[p][q]
                if apq == 0.0:
                    continue

                app = work[p][p]
                aqq = work[q][q]
                tau = (aqq - app) / (2.0 * apq)
                if tau >= 0.0:
                    t = 1.0 / (tau + math.hypot(1.0, tau))
                else:
                    t = -1.0 / (-tau + math.hypot(1.0, tau))

                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c

                for r in range(n):
                    if r == p or r == q:
                        continue
                    arp = work[r][p]
                    arq = work[r][q]
                    new_p = c * arp - s * arq
                    new_q = s * arp + c * arq
                    work[r][p] = work[p][r] = new_p
                    work[r][q] = work[q][r] = new_q

                work[p][p] = app - t * apq
                work[q][q] = aqq + t * apq
                work[p][q] = work[q][p] = 0.0

                for r in range(n):
                    vrp = basis[r][p]
                    vrq = basis[r][q]
                    basis[r][p] = c * vrp - s * vrq
                    basis[r][q] = s * vrp + c * vrq

    order = sorted(range(n), key=lambda k: work[k][k])
    eigenvalues = [work[k][k] for k in order]
    basis = [[basis[i][k] for k in order] for i in range(n)]
    return eigenvalues, basis
