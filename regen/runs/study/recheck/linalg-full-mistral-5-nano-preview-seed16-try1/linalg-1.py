"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence
from math import hypot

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
    rows = [list(row) for row in matrix]
    if not rows:
        if len(vector) != 0:
            raise ValueError("vector length does not fit the matrix")
        return []

    column_count = len(rows[0])
    if any(len(row) != column_count for row in rows):
        raise ValueError("matrix rows must have equal lengths")

    if transpose:
        if len(vector) != len(rows):
            raise ValueError("vector length does not fit the transposed matrix")
        return [
            sum(vector[i] * rows[i][j] for i in range(len(rows)))
            for j in range(column_count)
        ]

    if len(vector) != column_count:
        raise ValueError("vector length does not fit the matrix")
    return [
        sum(row[j] * vector[j] for j in range(column_count))
        for row in rows
    ]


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
    n = len(matrix)
    if n == 0 or any(len(row) != n for row in matrix):
        raise ValueError("matrix must be nonempty and square")

    # Work on a symmetric copy; in particular, do not read just one triangle.
    a = [
        [0.5 * (matrix[i][j] + matrix[j][i]) for j in range(n)]
        for i in range(n)
    ]
    basis = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    # Cyclic Jacobi rotations.  The columns of `basis` are accumulated so that
    # they remain eigenvectors while the diagonal of `a` is formed.
    for _ in range(100):
        off_diagonal = max(
            (abs(a[i][j]) for i in range(n) for j in range(i + 1, n)),
            default=0.0,
        )
        if off_diagonal == 0.0:
            break
        scale = max(max(abs(a[i][i]) for i in range(n)), off_diagonal)
        if off_diagonal <= 1e-15 * scale:
            break

        rotated = False
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if apq == 0.0:
                    continue
                rotated = True
                app = a[p][p]
                aqq = a[q][q]

                # This form of the tangent avoids squaring a large tau.
                tau = (aqq - app) / (2.0 * apq)
                if tau >= 0.0:
                    t = 1.0 / (tau + hypot(1.0, tau))
                else:
                    t = -1.0 / (-tau + hypot(1.0, tau))
                c = 1.0 / hypot(1.0, t)
                s = t * c

                for k in range(n):
                    if k == p or k == q:
                        continue
                    akp = a[k][p]
                    akq = a[k][q]
                    new_kp = c * akp - s * akq
                    new_kq = s * akp + c * akq
                    a[k][p] = a[p][k] = new_kp
                    a[k][q] = a[q][k] = new_kq

                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = a[q][p] = 0.0

                for k in range(n):
                    vkp = basis[k][p]
                    vkq = basis[k][q]
                    basis[k][p] = c * vkp - s * vkq
                    basis[k][q] = s * vkp + c * vkq

        if not rotated:
            break

    order = sorted(range(n), key=lambda k: a[k][k])
    eigenvalues = [a[k][k] for k in order]
    basis = [[basis[i][k] for k in order] for i in range(n)]
    return eigenvalues, basis
