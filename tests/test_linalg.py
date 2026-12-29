"""Unit tests of cmaregen.linalg."""

from cmaregen.linalg import dot, eigh, eye, minus, plus


def test_a_vector_plus_and_minus_another_is_itself():
    assert minus(plus([1.0, 2.0], [0.5, 0.25]), [0.5, 0.25]) == [1.0, 2.0]


def test_the_identity_keeps_a_vector_and_has_the_eigenvalue_one():
    assert dot(eye(3), [1.0, 2.0, 3.0]) == [1.0, 2.0, 3.0]
    assert eigh(eye(3))[0] == [1.0, 1.0, 1.0]
