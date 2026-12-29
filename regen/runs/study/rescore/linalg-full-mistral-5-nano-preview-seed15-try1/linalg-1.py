"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence
from math import copysign, hypot, sqrt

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
    rows = len(matrix)
    columns = len(matrix[0]) if rows else 0
    if any(len(row) != columns for row in matrix):
        raise ValueError("matrix rows must have equal length")

    if transpose:
        if len(vector) != rows:
            raise ValueError("vector length does not fit the transposed matrix")
        return [
            sum(vector[i] * matrix[i][j] for i in range(rows))
            for j in range(columns)
        ]

    if len(vector) != columns:
        raise ValueError("vector length does not fit the matrix")
    return [
        sum(vector[j] * matrix[i][j] for j in range(columns))
        for i in range(rows)
    ]


def _rotation(app: float, aqq: float, apq: float) -> tuple[float, float, float]:
    """Return cosine, sine and tangent for a Jacobi rotation."""
    delta = aqq - app
    if delta == 0.0:
        t = 1.0
    else:
        # Scaling avoids overflow in tau*tau and in the calculation of hypot.
        scale = max(abs(delta), abs(apq))
        scaled_delta = delta / scale
        scaled_apq = apq / scale
        diagonal = hypot(scaled_delta, 2.0 * scaled_apq)
        denominator = scaled_delta + copysign(diagonal, delta)
        t = (2.0 * scaled_apq) / denominator

    c = 1.0 / sqrt(1.0 + t * t)
    return c, t * c, t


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
    if n == 0:
        raise ValueError("matrix must not be empty")
    if any(len(row) != n for row in matrix):
        raise ValueError("matrix must be square")

    # Work on a symmetric copy; the input rows are never modified.
    a = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            value = (matrix[i][j] + matrix[j][i]) * 0.5
            a[i][j] = value
            a[j][i] = value

    if n == 1:
        return [a[0][0]], [[1.0]]

    # Columns of vectors are the eigenvectors during the Jacobi sweeps.
    vectors = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    # Cyclic Jacobi rotations.  A rotation is applied as A <- R^T A R and
    # vectors <- vectors R, so the final columns have the required convention.
    for _ in range(100):
        off_diagonal = max(
            (abs(a[i][j]) for i in range(n) for j in range(i + 1, n)),
            default=0.0,
        )
        if off_diagonal == 0.0:
            break

        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if apq == 0.0:
                    continue

                app = a[p][p]
                aqq = a[q][q]
                c, s, t = _rotation(app, aqq, apq)

                for r in range(n):
                    if r == p or r == q:
                        continue
                    arp = a[r][p]
                    arq = a[r][q]
                    new_rp = c * arp - s * arq
                    new_rq = s * arp + c * arq
                    a[r][p] = a[p][r] = new_rp
                    a[r][q] = a[q][r] = new_rq

                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = a[q][p] = 0.0

                for r in range(n):
                    vrp = vectors[r][p]
                    vrq = vectors[r][q]
                    vectors[r][p] = c * vrp - s * vrq
                    vectors[r][q] = s * vrp + c * vrq

    order = sorted(range(n), key=lambda k: a[k][k])
    eigenvalues = [a[k][k] for k in order]
    basis = [[vectors[i][k] for k in order] for i in range(n)]
    return eigenvalues, basis
