"""Durable evaluations of the unit cmaregen.objectives (regen/units/objectives.toml).

They use the four public functions only and compare with values that were computed by
hand, so they stay valid when the module is deleted and written again.
"""

from math import isclose

import pytest

from cmaregen.objectives import elli, rosenbrock, sphere, tablet

pytestmark = pytest.mark.regen


def test_sphere_is_the_sum_of_the_squares():
    assert sphere([3, 4]) == 25
    assert sphere([-2.0]) == 4.0
    assert sphere((0.5, -0.5, 1.5)) == 2.75


def test_elli_weights_the_coordinates_from_one_to_a_million():
    assert isclose(elli([1, 0]), 1.0, rel_tol=1e-12)
    assert isclose(elli([0, 1]), 1e6, rel_tol=1e-12)
    assert isclose(elli([1, 1, 1]), 1001001.0, rel_tol=1e-12)
    assert isclose(elli([2, 0, 0, 0, 3]), 4 + 9e6, rel_tol=1e-12)
    assert isclose(elli([0, 0, 1, 0, 0]), 1e3, rel_tol=1e-12)


def test_tablet_weights_the_first_coordinate_with_a_million():
    assert isclose(tablet([1, 2]), 1e6 + 4, rel_tol=1e-12)
    assert tablet([0, 3, 4]) == 25
    assert isclose(tablet([2]), 4e6, rel_tol=1e-12)


def test_rosenbrock_has_its_known_values():
    assert rosenbrock([0, 0]) == 1
    assert rosenbrock([-1, 1]) == 4
    assert rosenbrock([0, 0, 0]) == 2
    assert rosenbrock([1, 2, 3]) == 201
    assert isclose(rosenbrock([0.5, 0.5]), 6.5, rel_tol=1e-12)


def test_every_function_is_zero_at_its_minimum_and_positive_elsewhere():
    for dimension in (2, 3, 7):
        assert sphere([0] * dimension) == 0
        assert elli([0] * dimension) == 0
        assert tablet([0] * dimension) == 0
        assert rosenbrock([1] * dimension) == 0
        for function in (sphere, elli, tablet):
            assert function([0] * (dimension - 1) + [1e-3]) > 0
            assert function([-1e-3] + [0] * (dimension - 1)) > 0
        assert rosenbrock([1] * (dimension - 1) + [1.001]) > 0
        assert rosenbrock([0.999] + [1] * (dimension - 1)) > 0


def test_a_point_with_too_few_coordinates_raises_value_error():
    for function in (sphere, tablet, elli, rosenbrock):
        with pytest.raises(ValueError):
            function([])
    for function in (elli, rosenbrock):
        with pytest.raises(ValueError):
            function([1.0])
    assert sphere([2]) == 4
