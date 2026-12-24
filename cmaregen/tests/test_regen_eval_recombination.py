"""Durable evaluations of the unit cmaregen.recombination (regen/units/recombination.toml).

They use the two public functions only. Where a test needs weights that are easy to
compute with, it builds the parameters by hand; `made` does that.
"""

from itertools import permutations
from math import isclose

import pytest

from cmaregen.parameters import StrategyParameters, strategy_parameters
from cmaregen.recombination import new_mean, ranked

pytestmark = pytest.mark.regen


def made(dimension, popsize, weights):
    """Parameters with the given weights; the learning rates are not read here."""
    return StrategyParameters(
        dimension=dimension,
        popsize=popsize,
        mu=len(weights),
        weights=tuple(weights),
        mueff=1 / sum(weight**2 for weight in weights),
        cc=0.5,
        cs=0.5,
        c1=0.1,
        cmu=0.1,
        damps=1.0,
    )


POINTS = [[4.0, 0.0], [0.0, 8.0], [9.0, 9.0], [2.0, 2.0]]
VALUES = [3.0, 1.0, 9.0, 2.0]


def test_the_smallest_fitness_comes_first():
    assert ranked(POINTS, VALUES) == [[0.0, 8.0], [2.0, 2.0], [4.0, 0.0], [9.0, 9.0]]
    assert ranked([[1], [2], [3]], [-1.0, -3.0, -2.0]) == [[2], [3], [1]]
    assert ranked([], []) == []


def test_solutions_of_equal_fitness_keep_their_order():
    points = [["a"], ["b"], ["c"], ["d"], ["e"]]
    assert ranked(points, [2.0, 1.0, 2.0, 1.0, 2.0]) == [
        ["b"],
        ["d"],
        ["a"],
        ["c"],
        ["e"],
    ]
    assert ranked(points, [0.0] * 5) == points


def test_ranked_returns_a_new_list_and_changes_no_argument():
    points = [[4.0, 0.0], [0.0, 8.0], [2.0, 2.0]]
    values = [3.0, 1.0, 2.0]
    result = ranked(points, values)
    assert type(result) is list and result is not points
    assert points == [[4.0, 0.0], [0.0, 8.0], [2.0, 2.0]]
    assert values == [3.0, 1.0, 2.0]
    assert ranked(tuple(map(tuple, points)), tuple(values))[0] == (0.0, 8.0)


def test_the_mean_is_the_weighted_sum_of_the_best_solutions():
    assert new_mean(POINTS, VALUES, made(2, 4, [0.75, 0.25])) == [0.5, 6.5]
    assert new_mean(POINTS, VALUES, made(2, 4, [0.5, 0.25, 0.25])) == [1.5, 4.5]
    assert new_mean(POINTS, VALUES, made(2, 4, [1.0])) == [0.0, 8.0]


def test_the_mean_uses_the_weights_of_the_default_parameters():
    parameters = strategy_parameters(3)
    points = [
        [float(k * k - 3 * i) for i in range(3)] for k in range(parameters.popsize)
    ]
    values = [float((5 * k) % 7) for k in range(parameters.popsize)]
    order = sorted(range(len(values)), key=lambda k: (values[k], k))
    expected = [
        sum(parameters.weights[r] * points[order[r]][i] for r in range(parameters.mu))
        for i in range(3)
    ]
    result = new_mean(points, values, parameters)
    assert type(result) is list and len(result) == 3
    assert all(
        isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) for a, b in zip(result, expected)
    )


def test_only_the_mu_best_solutions_count():
    parameters = made(2, 4, [0.75, 0.25])
    moved = [[4.0, 0.0], [0.0, 8.0], [-50.0, 70.0], [2.0, 2.0]]
    assert new_mean(moved, VALUES, parameters) == new_mean(POINTS, VALUES, parameters)
    far = [[1e9, -1e9], [0.0, 8.0], [9.0, 9.0], [2.0, 2.0]]
    assert new_mean(far, VALUES, parameters) == [0.5, 6.5]


def test_the_order_of_the_solutions_does_not_matter():
    parameters = made(2, 4, [0.5, 0.25, 0.25])
    for order in permutations(range(4)):
        points = [POINTS[k] for k in order]
        values = [VALUES[k] for k in order]
        assert new_mean(points, values, parameters) == [1.5, 4.5]


def test_a_tie_at_the_edge_is_decided_by_the_order_of_the_solutions():
    parameters = made(1, 4, [0.75, 0.25])
    assert new_mean([[8.0], [4.0], [0.0], [2.0]], [1.0, 5.0, 5.0, 9.0], parameters) == [
        7.0
    ]
    assert new_mean([[8.0], [0.0], [4.0], [2.0]], [1.0, 5.0, 5.0, 9.0], parameters) == [
        6.0
    ]


def test_the_mean_lies_between_the_best_solutions():
    parameters = strategy_parameters(2, 6)
    same = [[1.25, -3.5]] * 6
    result = new_mean(same, [float(k) for k in range(6)], parameters)
    assert isclose(result[0], 1.25, rel_tol=1e-12) and isclose(
        result[1], -3.5, rel_tol=1e-12
    )
    points = [[float(k), float(10 - 3 * k)] for k in range(6)]
    result = new_mean(points, [float(k) for k in range(6)], parameters)
    best = points[: parameters.mu]
    for i in range(2):
        column = [point[i] for point in best]
        assert min(column) < result[i] < max(column)
    assert result[0] < 1.0


def test_new_mean_changes_no_argument():
    points = [list(point) for point in POINTS]
    values = list(VALUES)
    new_mean(points, values, made(2, 4, [0.75, 0.25]))
    assert points == POINTS and values == VALUES


def test_numbers_that_do_not_fit_raise_value_error():
    parameters = made(2, 4, [0.75, 0.25])
    with pytest.raises(ValueError):
        ranked(POINTS, VALUES[:3])
    with pytest.raises(ValueError):
        new_mean(POINTS, VALUES[:3], parameters)
    with pytest.raises(ValueError):
        new_mean(POINTS[:3], VALUES[:3], parameters)
    with pytest.raises(ValueError):
        new_mean(POINTS + [[1.0, 1.0]], VALUES + [4.0], parameters)
    with pytest.raises(ValueError):
        new_mean([[4.0, 0.0], [0.0, 8.0], [9.0, 9.0], [2.0]], VALUES, parameters)
    with pytest.raises(ValueError):
        new_mean([[9.0, 9.0, 9.0]] + POINTS[1:], [9.0] + VALUES[1:], parameters)


def test_the_mean_of_integer_points_holds_floats():
    result = new_mean(
        [[4, 0], [0, 8], [9, 9], [2, 2]], [3, 1, 9, 2], made(2, 4, [0.75, 0.25])
    )
    assert result == [0.5, 6.5]
    assert all(type(value) is float for value in result)
