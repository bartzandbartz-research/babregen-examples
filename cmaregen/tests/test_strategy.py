"""Unit tests of cmaregen.strategy."""

from cmaregen.objectives import sphere
from cmaregen.strategy import fmin


def test_the_sphere_is_minimised_in_one_dimension():
    result = fmin(sphere, [3.0], 1.0, seed=2)
    assert result.f < 1e-10 and abs(result.x[0]) < 1e-4
