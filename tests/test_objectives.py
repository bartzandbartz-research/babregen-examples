"""Unit tests of cmaregen.objectives."""

from cmaregen.objectives import elli, rosenbrock, sphere, tablet


def test_the_functions_agree_at_a_point_with_one_coordinate_set():
    assert sphere([2, 0]) == 4
    assert tablet([0, 2]) == 4
    assert elli([2, 0]) == 4
    assert rosenbrock([1, 1]) == 0
