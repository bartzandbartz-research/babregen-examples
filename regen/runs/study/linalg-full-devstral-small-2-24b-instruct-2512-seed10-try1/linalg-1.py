"""Vectors and matrices as lists: sums, products and the eigenvalues of a symmetric matrix."""

from collections.abc import Sequence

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
        raise ValueError("Matrix must have at least one row.")
    n_rows = len(matrix)
    n_cols = len(matrix[0])
    if any(len(row) != n_cols for row in matrix):
        raise ValueError("All rows must have the same length.")
    if transpose:
        if len(vector) != n_rows:
            raise ValueError("Vector length does not match the number of rows.")
        return [sum(row[i] * vector[i] for i in range(n_rows)) for row in matrix]
    else:
        if len(vector) != n_cols:
            raise ValueError("Vector length does not match the number of columns.")
        return [sum(row[j] * vector[j] for j in range(n_cols)) for row in matrix]

def _jacobi_rotation(a: float, b: float) -> tuple[float, float]:
    """Return (cos, sin) for the Jacobi rotation that zeros b."""
    if a == 0.0:
        return (1.0, -1.0)
    tau = b / a
    t = 2 * tau / (1 + tau**2)
    c = 1 / (1 + t * tau)**0.5
    s = -t * c
    return (c, s)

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
        raise ValueError("Matrix must have at least one row.")
    n = len(matrix)
    if any(len(row) != n for row in matrix):
        raise ValueError("Matrix must be square.")
    # Symmetrize the matrix
    symmetrized = [[(matrix[i][j] + matrix[j][i]) / 2 for j in range(n)] for i in range(n)]
    # Initialize the eigenvectors as identity
    basis = eye(n)
    eigenvalues = [0.0] * n
    # Cyclic Jacobi rotations to diagonalize the matrix
    converged = False
    while not converged:
        converged = True
        for p in range(n):
            for q in range(p + 1, n):
                # Compute the off-diagonal element
                apq = symmetrized[p][q]
                if abs(apq) < 1e-10:
                    continue
                converged = False
                # Compute the rotation angles
                c, s = _jacobi_rotation(symmetrized[p][p], apq)
                # Apply the rotation to rows p and q of symmetrized
                for r in range(n):
                    sp, sq = c * symmetrized[r][p] - s * symmetrized[r][q], s * symmetrized[r][p] + c * symmetrized[r][q]
                    symmetrized[r][p], symmetrized[r][q] = sp, sq
                # Apply the rotation to columns p and q of symmetrized (same as rows)
                for r in range(n):
                    sp, sq = c * symmetrized[p][r] - s * symmetrized[q][r], s * symmetrized[p][r] + c * symmetrized[q][r]
                    symmetrized[p][r], symmetrized[q][r] = sp, sq
                # Update the eigenvalues for rows p and q
                eigenvalues[p], eigenvalues[q] = symmetrized[p][p], symmetrized[q][q]
                # Apply the rotation to columns p and q of basis
                for r in range(n):
                    sp, sq = c * basis[r][p] - s * basis[r][q], s * basis[r][p] + c * basis[r][q]
                    basis[r][p], basis[r][q] = sp, sq
    # Sort eigenvalues and corresponding eigenvectors in increasing order
    sorted_indices = sorted(range(n), key=lambda i: eigenvalues[i])
    eigenvalues_sorted = [eigenvalues[i] for i in sorted_indices]
    basis_sorted = [[basis[r][i] for i in sorted_indices] for r in range(n)]
    return eigenvalues_sorted, basis_sorted
