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
    row_count = len(matrix)
    column_count = len(matrix[0]) if row_count else 0
    if any(len(row) != column_count for row in matrix):
        raise ValueError("matrix rows must have equal length")

    if transpose:
        if len(vector) != row_count:
            raise ValueError("vector length does not fit the transposed matrix")
        product = []
        for j in range(column_count):
            total = 0.0
            for i in range(row_count):
                total += vector[i] * matrix[i][j]
            product.append(total)
        return product

    if len(vector) != column_count:
        raise ValueError("vector length does not fit the matrix")
    product = []
    for row in matrix:
        total = 0.0
        for j in range(column_count):
            total += row[j] * vector[j]
        product.append(total)
    return product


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
        raise ValueError("matrix must be non-empty and square")

    # Work on a symmetrized copy; the input may be only symmetric up to rounding.
    a = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        a[i][i] = matrix[i][i] + 0.0
        for j in range(i + 1, n):
            value = (matrix[i][j] + matrix[j][i]) * 0.5
            a[i][j] = value
            a[j][i] = value

    # Columns of this matrix are the eigenvectors found by the rotations.
    basis = [
        [1.0 if i == j else 0.0 for j in range(n)]
        for i in range(n)
    ]

    if n > 1:
        scale = max(abs(value) for row in a for value in row)
        if scale != 0.0:
            # Cyclic Jacobi rotations.  The smaller root of the rotation
            # equation is used, which avoids an unnecessary large angle.
            for _ in range(100):
                off_diagonal = max(
                    abs(a[i][j])
                    for i in range(n)
                    for j in range(i + 1, n)
                )
                if off_diagonal <= 1e-14 * scale:
                    break

                rotated = False
                for p in range(n - 1):
                    for q in range(p + 1, n):
                        apq = a[p][q]
                        if apq == 0.0:
                            continue

                        app = a[p][p]
                        aqq = a[q][q]
                        tau = (aqq - app) / (2.0 * apq)
                        if tau == 0.0:
                            t = 1.0
                        else:
                            t = copysign(
                                1.0 / (abs(tau) + hypot(1.0, tau)), tau
                            )
                        c = 1.0 / sqrt(1.0 + t * t)
                        s = t * c

                        # Apply the rotation to the rows and columns of a.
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

                        # Apply the same rotation to the eigenvector basis.
                        for k in range(n):
                            vkp = basis[k][p]
                            vkq = basis[k][q]
                            basis[k][p] = c * vkp - s * vkq
                            basis[k][q] = s * vkp + c * vkq
                        rotated = True

                if not rotated:
                    break

    order = sorted(range(n), key=lambda k: a[k][k])
    eigenvalues = [a[k][k] for k in order]
    sorted_basis = [[basis[i][k] for k in order] for i in range(n)]
    return eigenvalues, sorted_basis
