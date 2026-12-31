"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

import math
from collections.abc import Sequence

Matrix = Sequence[Sequence[float]]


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
    rows = tuple(matrix)
    if not rows:
        if len(vector) != 0:
            raise ValueError("vector length does not fit the matrix")
        return []

    columns = len(rows[0])
    if any(len(row) != columns for row in rows):
        raise ValueError("matrix rows must have equal length")

    expected = len(rows) if transpose else columns
    if len(vector) != expected:
        raise ValueError("vector length does not fit the matrix")

    if transpose:
        return [
            sum(vector[i] * rows[i][j] for i in range(len(rows)))
            for j in range(columns)
        ]
    return [
        sum(row[j] * vector[j] for j in range(columns))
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
    rows = tuple(matrix)
    n = len(rows)
    if n == 0 or any(len(row) != n for row in rows):
        raise ValueError("matrix must be non-empty and square")

    # Work on a symmetrized copy; the input rows are never modified.
    a = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        a[i][i] = float(rows[i][i])
        for j in range(i + 1, n):
            value = (rows[i][j] + rows[j][i]) / 2.0
            a[i][j] = value
            a[j][i] = value

    if n == 1:
        return [a[0][0]], [[1.0]]

    # Columns of basis are the eigenvectors during the Jacobi iterations.
    basis = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    scale = max(abs(value) for row in a for value in row)
    tolerance = 1e-15 * scale

    # Cyclic Jacobi rotations.  The rotation is chosen with hypot so that even
    # very large or very small diagonal differences do not overflow tau**2.
    for _sweep in range(100):
        largest = max(
            abs(a[p][q])
            for p in range(n - 1)
            for q in range(p + 1, n)
        )
        if largest <= tolerance:
            break

        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if apq == 0.0:
                    continue

                app = a[p][p]
                aqq = a[q][q]
                difference = aqq - app
                if math.isfinite(difference):
                    delta = 0.5 * difference
                else:
                    delta = 0.5 * aqq - 0.5 * app

                if delta == 0.0:
                    t = 1.0
                else:
                    denominator = abs(delta) + math.hypot(delta, apq)
                    t = abs(apq) / denominator
                    if (delta < 0.0) != (apq < 0.0):
                        t = -t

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
                    vip = basis[i][p]
                    viq = basis[i][q]
                    basis[i][p] = c * vip - s * viq
                    basis[i][q] = s * vip + c * viq

    order = sorted(range(n), key=lambda k: a[k][k])
    eigenvalues = [a[k][k] for k in order]
    sorted_basis = [
        [basis[i][k] for k in order]
        for i in range(n)
    ]
    return eigenvalues, sorted_basis
