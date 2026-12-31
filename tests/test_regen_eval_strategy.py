"""Durable evaluations of the unit cmaregen.strategy (regen/units/strategy.toml).

They use the three public names only. The tests of `ask` pass a generator of their own
that returns fixed numbers, or they look at many points; the tests of `fmin` state what
every correct CMA-ES reaches, and no value depends on the order of the random numbers.
"""

import random
from math import isclose

import pytest

from cmaregen.objectives import elli, rosenbrock, sphere
from cmaregen.parameters import strategy_parameters
from cmaregen.strategy import Result, ask, fmin
from cmaregen.update import State, initial_state

pytestmark = pytest.mark.regen

REASONS = {"ftarget", "maxfevals", "condition", "tolfun", "tolx"}


class Fixed:
    """A generator that returns the same number for every standard normal draw."""

    def __init__(self, value):
        self.value = value
        self.calls = []

    def normalvariate(self, mu, sigma):
        self.calls.append((mu, sigma))
        return self.value


def state_with(covariance, mean=(1.0, -2.0), sigma=0.5):
    n = len(mean)
    return State(tuple(mean), sigma, covariance, (0.0,) * n, (0.0,) * n, 0)


def test_ask_returns_one_point_for_each_member_of_the_population():
    for dimension, popsize in ((1, None), (2, None), (5, None), (3, 12)):
        parameters = strategy_parameters(dimension, popsize)
        state = initial_state([0.5] * dimension, 0.3)
        result = ask(state, parameters, random.Random(3))
        assert type(result) is list and len(result) == parameters.popsize
        assert all(type(point) is list and len(point) == dimension for point in result)
        assert all(type(value) is float for point in result for value in point)
        assert len({tuple(point) for point in result}) == parameters.popsize


def test_ask_draws_one_standard_normal_number_for_each_coordinate():
    parameters = strategy_parameters(3)
    rng = Fixed(0.0)
    result = ask(initial_state([1.0, -2.0, 4.0], 0.5), parameters, rng)
    assert rng.calls == [(0, 1)] * (3 * parameters.popsize)
    assert result == [[1.0, -2.0, 4.0]] * parameters.popsize


def test_a_point_is_the_mean_plus_sigma_times_the_scaled_draws():
    parameters = strategy_parameters(2)
    identity = ((1.0, 0.0), (0.0, 1.0))
    for point in ask(state_with(identity), parameters, Fixed(1.0)):
        assert isclose(point[0], 1.5, rel_tol=1e-12)
        assert isclose(point[1], -1.5, rel_tol=1e-12)
    stretched = ((9.0, 0.0), (0.0, 4.0))
    for point in ask(state_with(stretched), parameters, Fixed(1.0)):
        assert isclose(abs(point[0] - 1.0), 0.5 * 3.0, rel_tol=1e-9)
        assert isclose(abs(point[1] + 2.0), 0.5 * 2.0, rel_tol=1e-9)


def test_the_points_have_the_covariance_of_the_state():
    covariance = ((4.0, 1.5), (1.5, 1.0))
    state = state_with(covariance, mean=(10.0, -10.0), sigma=2.0)
    parameters = strategy_parameters(2, popsize=4000)
    cloud = ask(state, parameters, random.Random(5))
    centre = [sum(point[i] for point in cloud) / len(cloud) for i in range(2)]
    assert abs(centre[0] - 10.0) < 0.4 and abs(centre[1] + 10.0) < 0.2
    for i in range(2):
        for j in range(2):
            moment = sum((p[i] - centre[i]) * (p[j] - centre[j]) for p in cloud) / len(
                cloud
            )
            assert isclose(moment, 4.0 * covariance[i][j], rel_tol=0.15)


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_fmin_finds_the_minimum_of_the_test_functions(seed):
    for objective, start, optimum in (
        (sphere, [1.0] * 5, 0.0),
        (elli, [1.0] * 5, 0.0),
        (rosenbrock, [0.0, 0.0], 1.0),
    ):
        result = fmin(objective, start, 0.5, seed=seed)
        assert isinstance(result, Result)
        assert result.f < 1e-10
        assert all(abs(value - optimum) < 1e-4 for value in result.x)
        assert result.stop in REASONS
        assert type(result.x) is tuple and len(result.x) == len(start)


def test_the_result_reports_the_best_point_of_all_evaluations():
    seen = []

    def objective(x):
        assert type(x) is list and len(x) == 3
        seen.append((rosenbrock(x), tuple(x)))
        return seen[-1][0]

    result = fmin(objective, [0.0, 0.0, 0.0], 0.5, seed=4, maxfevals=400)
    assert result.evaluations == len(seen)
    assert result.evaluations == result.iterations * strategy_parameters(3).popsize
    best = min(seen)
    assert result.f == best[0] and result.x == best[1]


def test_equal_arguments_give_an_equal_result():
    first = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=7, maxfevals=300)
    assert fmin(rosenbrock, [0.0, 0.0], 0.5, seed=7, maxfevals=300) == first
    assert fmin(rosenbrock, [0.0, 0.0], 0.5, seed=8, maxfevals=300).x != first.x


def test_a_target_value_ends_the_loop_early():
    full = fmin(sphere, [1.0, 1.0, 1.0], 0.5, seed=1)
    early = fmin(sphere, [1.0, 1.0, 1.0], 0.5, seed=1, ftarget=1e-3)
    assert early.stop == "ftarget" and early.f <= 1e-3
    assert early.evaluations < full.evaluations
    assert fmin(sphere, [0.0, 0.0], 0.5, seed=1, ftarget=1e9).iterations == 1


def test_the_budget_of_evaluations_ends_the_loop_after_a_full_step():
    result = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=50)
    assert result.stop == "maxfevals"
    assert result.evaluations == 54 and result.iterations == 9
    result = fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=48, popsize=12)
    assert result.evaluations == 48 and result.iterations == 4
    assert fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=1).evaluations == 6


def test_equal_values_or_a_tiny_step_size_end_the_loop():
    flat = fmin(lambda x: 7.0, [1.0, 1.0], 0.5, seed=1)
    assert flat.stop == "tolfun" and flat.iterations == 1 and flat.f == 7.0
    for seed in (1, 2, 3):
        result = fmin(lambda x: sphere(x) ** 0.25, [1.0, 1.0], 0.5, seed=seed)
        assert result.stop == "tolx"
        assert result.f < 1e-4


def test_arguments_out_of_range_raise_the_errors_of_the_units_below():
    with pytest.raises(ValueError):
        fmin(sphere, [], 0.5)
    with pytest.raises(ValueError):
        fmin(sphere, [1.0, 1.0], 0.0)
    with pytest.raises(ValueError):
        fmin(sphere, [1.0, 1.0], 0.5, popsize=1)
    with pytest.raises(TypeError):
        fmin(sphere, [1.0, 1.0], 0.5, popsize=6.0)


def test_fmin_defaults_to_seed_one():
    implicit = fmin(rosenbrock, [0.0, 0.0], 0.5, maxfevals=300)
    assert implicit == fmin(rosenbrock, [0.0, 0.0], 0.5, seed=1, maxfevals=300)
    assert implicit != fmin(rosenbrock, [0.0, 0.0], 0.5, seed=2, maxfevals=300)


def test_a_step_value_equal_to_the_target_ends_with_ftarget():
    result = fmin(lambda x: 7.0, [1.0, 1.0], 0.5, seed=1, ftarget=7.0)
    assert result.stop == "ftarget"
    assert result.iterations == 1


def test_condition_uses_a_strict_largest_eigenvalue_threshold():
    patch = pytest.MonkeyPatch()
    identity = [[1.0, 0.0], [0.0, 1.0]]

    def run(smallest, largest):
        calls = []

        def fake_eigh(matrix):
            calls.append(matrix)
            if len(calls) == 1:
                return [1.0, 1.0], identity
            return [smallest, largest], identity

        patch.setattr("cmaregen.strategy.eigh", fake_eigh)
        return fmin(
            lambda x: 7.0,
            [0.0, 0.0],
            0.5,
            seed=1,
            popsize=4,
            maxfevals=100,
        )

    try:
        assert run(0.001, 100000000000.0005).stop == "condition"
        assert run(1.0, 100000000000000.0).stop == "tolfun"
    finally:
        patch.undo()
