"""Unit tests of cmaregen.recombination."""

from cmaregen.parameters import strategy_parameters
from cmaregen.recombination import new_mean, ranked


def test_the_best_point_is_first():
    assert ranked([[1], [2]], [2.0, 1.0])[0] == [2]


def test_with_one_parent_the_mean_is_the_best_point():
    parameters = strategy_parameters(1, popsize=2)
    assert new_mean([[5.0], [3.0]], [1.0, 0.5], parameters) == [3.0]
