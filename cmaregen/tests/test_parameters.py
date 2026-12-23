"""Unit tests of cmaregen.parameters."""

from cmaregen.parameters import strategy_parameters


def test_two_dimensions_have_six_points_and_three_weights():
    parameters = strategy_parameters(2)
    assert (parameters.popsize, parameters.mu) == (6, 3)
    assert len(parameters.weights) == 3


def test_a_given_population_size_is_kept():
    assert strategy_parameters(2, popsize=20).mu == 10
