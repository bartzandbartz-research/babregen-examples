"""Durable evaluations of the unit cmaregen.parameters (regen/units/parameters.toml).

They use the two public names only. REFERENCE holds the values that the class
CMAESParameters of pycma 4.6.0 (cma.purecma) gives for five settings, with (dimension,
popsize) as the key; regen/decisions/follows-purecma.toml says how they were obtained.
The other tests compute what they expect with their own arithmetic.
"""

from dataclasses import FrozenInstanceError
from itertools import pairwise
from math import isclose, log

import pytest

from cmaregen.parameters import StrategyParameters, strategy_parameters

pytestmark = pytest.mark.regen

REFERENCE = {
    (2, None): {
        "popsize": 6,
        "mu": 3,
        "weights": (0.6370425712412167, 0.2845702574380329, 0.07838717132075033),
        "mueff": 2.028611464610062,
        "cc": 0.6245545390268264,
        "cs": 0.44620498737831715,
        "c1": 0.1548153998964136,
        "cmu": 0.05785908507191633,
        "damps": 1.4224088089150044,
    },
    (10, None): {
        "popsize": 10,
        "mu": 5,
        "weights": (
            0.45627264690340585,
            0.2707530970017851,
            0.16223111715866975,
            0.08523354710016445,
            0.02550959183597477,
        ),
        "mueff": 3.1672992814107035,
        "cc": 0.29499038303562225,
        "cs": 0.2844285879463675,
        "c1": 0.015283824524751714,
        "cmu": 0.02015428276120839,
        "damps": 1.2178884442285083,
    },
    (3, 12): {
        "popsize": 12,
        "mu": 6,
        "weights": (
            0.40240294281871275,
            0.2533890840328866,
            0.16622156455542056,
            0.10437522524706054,
            0.05640347757632511,
            0.017207705769594468,
        ),
        "mueff": 3.7294589343030666,
        "cc": 0.552707555744932,
        "cs": 0.4884674533065745,
        "c1": 0.09001119270786292,
        "cmu": 0.13906244101264995,
        "damps": 1.4100439423570856,
    },
    (6, 2): {
        "popsize": 2,
        "mu": 1,
        "weights": (1.0,),
        "mueff": 1.0,
        "cc": 0.40322580645161293,
        "cs": 0.25,
        "c1": 0.03683919690550746,
        "cmu": 0.0,
        "damps": 1.55,
    },
    (1, 100): {
        "popsize": 100,
        "mu": 50,
        "mueff": 26.96665506465105,
        "cc": 0.5254524987092858,
        "cs": 0.878665275802001,
        "c1": 0.06200270908410868,
        "cmu": 0.9379972909158913,
        "damps": 1.717998377095022,
    },
}

SETTINGS = [(1, None), (2, None), (3, None), (5, None), (10, None), (40, None)]
SETTINGS += [(3, 12), (4, 7), (6, 2), (1, 100), (20, 3)]


def test_the_default_population_size_grows_with_the_logarithm_of_the_dimension():
    expected = {1: 4, 2: 6, 3: 7, 5: 8, 10: 10, 40: 15, 100: 17, 1000: 24}
    for dimension, popsize in expected.items():
        parameters = strategy_parameters(dimension)
        assert parameters.popsize == popsize
        assert parameters.dimension == dimension
        assert type(parameters.popsize) is int


def test_mu_is_half_of_the_population_size_rounded_down():
    for dimension, popsize in SETTINGS:
        parameters = strategy_parameters(dimension, popsize)
        assert type(parameters.mu) is int
        assert parameters.mu == parameters.popsize // 2
    assert strategy_parameters(4, 7).mu == 3
    assert strategy_parameters(4, popsize=12).popsize == 12


def test_the_weights_are_positive_decrease_and_sum_to_one():
    for dimension, popsize in SETTINGS:
        parameters = strategy_parameters(dimension, popsize)
        weights = parameters.weights
        assert type(weights) is tuple
        assert len(weights) == parameters.mu
        assert all(type(weight) is float and weight > 0 for weight in weights)
        assert all(a > b for a, b in pairwise(weights))
        assert isclose(sum(weights), 1.0, rel_tol=1e-12)


def test_the_weights_follow_the_logarithm_of_the_rank():
    for dimension, popsize in SETTINGS:
        parameters = strategy_parameters(dimension, popsize)
        top = log(parameters.popsize / 2 + 0.5)
        for k, weight in enumerate(parameters.weights):
            expected = (top - log(k + 1)) / top
            assert isclose(weight / parameters.weights[0], expected, rel_tol=1e-10)


def test_the_weights_have_the_reference_values():
    for (dimension, popsize), reference in REFERENCE.items():
        if "weights" not in reference:
            continue
        weights = strategy_parameters(dimension, popsize).weights
        assert len(weights) == len(reference["weights"])
        for weight, expected in zip(weights, reference["weights"]):
            assert isclose(weight, expected, rel_tol=1e-12)
    assert strategy_parameters(6, 2).weights == (1.0,)


def test_mueff_is_the_inverse_of_the_sum_of_the_squared_weights():
    for dimension, popsize in SETTINGS:
        parameters = strategy_parameters(dimension, popsize)
        expected = 1 / sum(weight**2 for weight in parameters.weights)
        assert isclose(parameters.mueff, expected, rel_tol=1e-12)
        assert 1 - 1e-12 <= parameters.mueff <= parameters.mu + 1e-12
    for key, reference in REFERENCE.items():
        assert isclose(
            strategy_parameters(*key).mueff, reference["mueff"], rel_tol=1e-12
        )


@pytest.mark.parametrize("name", ["cc", "cs", "c1", "cmu", "damps"])
def test_the_learning_rates_have_the_reference_values(name):
    for key, reference in REFERENCE.items():
        value = getattr(strategy_parameters(*key), name)
        assert type(value) is float
        assert isclose(value, reference[name], rel_tol=1e-12, abs_tol=1e-15)


def test_the_learning_rates_of_the_covariance_matrix_sum_to_one_at_most():
    for dimension, popsize in SETTINGS + [(1, 30), (2, 200)]:
        parameters = strategy_parameters(dimension, popsize)
        assert parameters.c1 > 0 and parameters.cmu >= 0
        assert parameters.c1 + parameters.cmu <= 1 + 1e-12
        assert 0 < parameters.cc <= 1 and 0 < parameters.cs < 1
    capped = strategy_parameters(1, 100)
    assert isclose(capped.cmu, 1 - capped.c1, rel_tol=1e-12)
    assert strategy_parameters(6, 2).cmu == 0.0


def test_a_dimension_or_population_size_out_of_range_raises_value_error():
    for dimension in (0, -1, -10):
        with pytest.raises(ValueError):
            strategy_parameters(dimension)
    for popsize in (1, 0, -4):
        with pytest.raises(ValueError):
            strategy_parameters(3, popsize)
    assert strategy_parameters(1).dimension == 1
    assert strategy_parameters(3, 2).popsize == 2


@pytest.mark.parametrize("value", [2.0, "2", [2], True, False])
def test_an_argument_that_is_not_an_int_raises_type_error(value):
    with pytest.raises(TypeError):
        strategy_parameters(value)
    with pytest.raises(TypeError):
        strategy_parameters(3, value)
    with pytest.raises(TypeError):
        strategy_parameters(None)


def test_the_parameters_are_a_value_that_cannot_be_changed():
    parameters = strategy_parameters(5)
    assert isinstance(parameters, StrategyParameters)
    assert parameters == strategy_parameters(5, 8)
    assert parameters != strategy_parameters(5, 9)
    with pytest.raises(FrozenInstanceError):
        parameters.popsize = 20
    with pytest.raises(FrozenInstanceError):
        parameters.weights = (1.0,)


def test_a_dimension_below_one_raises_value_error_with_an_explicit_population_size():
    for dimension in (0, -1):
        with pytest.raises(ValueError):
            strategy_parameters(dimension, 6)
