"""Durable evaluations of the unit cmaregen.update (regen/units/update.toml).

They use the three public names only. REFERENCE holds the state that the class CMAES of
pycma 4.6.0 (cma.purecma) reaches after some steps from the same points, with the
dimension as the key; regen/decisions/follows-purecma.toml says how it was obtained. The
points of a step are no random numbers: `points` computes them from the state, so the
test needs no generator. The other tests compute what they expect with their own
arithmetic.
"""

from dataclasses import FrozenInstanceError
from math import e, isclose, sin

import pytest

from cmaregen.objectives import rosenbrock
from cmaregen.parameters import strategy_parameters
from cmaregen.update import State, initial_state, tell

pytestmark = pytest.mark.regen

REFERENCE = {
    2: {
        "start": [0.5, -0.5],
        "steps": 6,
        "mean": [0.29888714192392063, 0.17044460817757828],
        "sigma": 0.2742243786821375,
        "path_sigma": [-1.2032778978408851, 0.7215358364659952],
        "path_c": [-0.9386913162551414, 0.169996214333055],
        "covariance": [
            [0.601565582294262, 0.12814238117250532],
            [0.12814238117250532, 0.8077674384733478],
        ],
        "evaluations": 36,
    },
    3: {
        "start": [0.0, 0.0, 0.0],
        "steps": 6,
        "mean": [0.006393986379275203, 0.012716200991426079, 0.01277955880896223],
        "sigma": 0.1962437823642613,
        "path_sigma": [-1.3828308645689749, -0.6674757120120709, 0.3764079765583708],
        "path_c": [-1.405004683602104, -0.7580794529754256, 0.261969066463079],
        "covariance": [
            [0.9077083159556696, 0.3666789577706957, 0.028613690998997538],
            [0.3666789577706957, 0.7079933447346406, 0.12268129273478333],
            [0.028613690998997538, 0.12268129273478333, 0.5398075365055158],
        ],
        "evaluations": 42,
    },
    5: {
        "start": [1.0, 0.0, -1.0, 0.5, 2.0],
        "steps": 4,
        "mean": [
            0.65040124284587,
            0.2811969517915022,
            -0.2264112111057116,
            1.3852237119727202,
            2.5611555152144754,
        ],
        "sigma": 0.38079050383685314,
        "path_sigma": [
            -1.2981323335605293,
            -0.04018589145840856,
            1.23753986523395,
            1.90615407993758,
            1.6365678507473067,
        ],
        "path_c": [
            -1.3242505076280329,
            -0.029784887433041418,
            1.2793407200657703,
            1.9587805932945845,
            1.6741174900316356,
        ],
        "covariance": [
            [
                0.8643401968357949,
                0.03896740067445841,
                -0.10605224512790778,
                -0.1988734540346553,
                -0.19381004552362474,
            ],
            [
                0.03896740067445841,
                0.8986892997722271,
                0.26132177424957925,
                0.1948655789384141,
                0.03249742426158778,
            ],
            [
                -0.10605224512790777,
                0.26132177424957925,
                1.1996071238385486,
                0.4926926525458225,
                0.24280980834594842,
            ],
            [
                -0.19887345403465534,
                0.19486557893841408,
                0.4926926525458225,
                1.2475513532460836,
                0.333612299515765,
            ],
            [
                -0.19381004552362474,
                0.03249742426158778,
                0.24280980834594842,
                0.333612299515765,
                0.9597450502963705,
            ],
        ],
        "evaluations": 32,
    },
}


def points(state, popsize, step):
    """The points of one step: the mean plus sigma times a fixed pattern of sines."""
    return [
        [
            state.mean[i] + state.sigma * sin(1 + 3 * k + 7 * i + 11 * step)
            for i in range(len(state.mean))
        ]
        for k in range(popsize)
    ]


def run(dimension):
    reference = REFERENCE[dimension]
    parameters = strategy_parameters(dimension)
    state = initial_state(reference["start"], 0.3)
    for step in range(reference["steps"]):
        solutions = points(state, parameters.popsize, step)
        state = tell(state, solutions, [rosenbrock(x) for x in solutions], parameters)
    return state, reference


def close(a, b):
    return isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)


def first_step(far=1.0):
    """One step in two dimensions from the origin; `far` scales the points."""
    parameters = strategy_parameters(2, popsize=4)
    solutions = [[far, 0.0], [0.0, far], [-far, 0.0], [0.0, -far]]
    state = tell(
        initial_state([0, 0], 0.5), solutions, [1.0, 2.0, 3.0, 4.0], parameters
    )
    return parameters, state


def test_the_initial_state_is_the_identity_with_paths_of_zero():
    state = initial_state([3, 4, 5], 2)
    assert isinstance(state, State)
    assert state.mean == (3.0, 4.0, 5.0) and type(state.mean[0]) is float
    assert state.sigma == 2.0 and type(state.sigma) is float
    assert state.covariance == ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
    assert state.path_sigma == (0.0, 0.0, 0.0) and state.path_c == (0.0, 0.0, 0.0)
    assert state.evaluations == 0


def test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error():
    with pytest.raises(ValueError):
        initial_state([], 1.0)
    for sigma in (0, 0.0, -1.0):
        with pytest.raises(ValueError):
            initial_state([1.0, 2.0], sigma)


def test_a_state_cannot_be_changed_and_tell_returns_a_new_one():
    parameters = strategy_parameters(2, popsize=4)
    before = initial_state([0, 0], 0.5)
    solutions = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    after = tell(before, solutions, [1.0, 2.0, 3.0, 4.0], parameters)
    assert before == initial_state([0, 0], 0.5) and after != before
    assert solutions == [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    with pytest.raises(FrozenInstanceError):
        after.sigma = 1.0
    assert type(after.mean) is tuple and type(after.covariance) is tuple
    assert all(type(row) is tuple for row in after.covariance)
    assert type(after.path_sigma) is tuple and type(after.path_c) is tuple


def test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points():
    parameters, state = first_step()
    w0, w1 = parameters.weights
    assert state.evaluations == 4
    assert close(state.mean[0], w0) and close(state.mean[1], w1)
    again = tell(state, [[9.0, 9.0]] * 4, [1.0] * 4, parameters)
    assert again.evaluations == 8
    assert close(again.mean[0], 9.0) and close(again.mean[1], 9.0)


def test_the_first_step_from_the_identity_follows_the_formulas():
    p, state = first_step()
    w0, w1 = p.weights
    y = (w0, w1)
    csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
    ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
    square = sum((csn * value) ** 2 for value in y)
    assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
    for i in range(2):
        assert close(state.path_sigma[i], csn * y[i])
        assert close(state.path_c[i], ccn * y[i])
    assert close(
        state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
    )
    steps = ((1.0, 0.0), (0.0, 1.0))
    for i in range(2):
        for j in range(2):
            expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
            expected += p.c1 * ccn * y[i] * ccn * y[j]
            expected += (
                p.cmu
                * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
                / 0.25
            )
            assert close(state.covariance[i][j], expected)


def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
    p, state = first_step(far=100.0)
    w0, w1 = p.weights
    assert state.path_c == (0.0, 0.0)
    assert close(state.sigma, 0.5 * e)
    c1a = p.c1 * (1 - p.cc * (2 - p.cc))
    steps = ((100.0, 0.0), (0.0, 100.0))
    for i in range(2):
        for j in range(2):
            expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
            expected += (
                p.cmu
                * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
                / 0.25
            )
            assert close(state.covariance[i][j], expected)


@pytest.mark.parametrize("dimension", [2, 3, 5])
def test_several_steps_reach_the_reference_state(dimension):
    state, reference = run(dimension)
    assert state.evaluations == reference["evaluations"]
    assert close(state.sigma, reference["sigma"])
    for name in ("mean", "path_sigma", "path_c"):
        for value, expected in zip(getattr(state, name), reference[name], strict=True):
            assert close(value, expected)
    for row, expected_row in zip(
        state.covariance, reference["covariance"], strict=True
    ):
        for value, expected in zip(row, expected_row, strict=True):
            assert close(value, expected)


@pytest.mark.parametrize("dimension", [2, 3, 5])
def test_the_covariance_matrix_stays_symmetric_and_positive_definite(dimension):
    state, _reference = run(dimension)
    c = [list(row) for row in state.covariance]
    for i in range(dimension):
        for j in range(dimension):
            assert isclose(c[i][j], c[j][i], rel_tol=1e-12, abs_tol=1e-15)
    for k in range(dimension):  # every pivot of the elimination is positive
        assert c[k][k] > 0
        for i in range(k + 1, dimension):
            factor = c[i][k] / c[k][k]
            for j in range(k, dimension):
                c[i][j] -= factor * c[k][j]
    assert state.sigma > 0


def test_parameters_or_points_that_do_not_fit_the_state_raise_value_error():
    state = initial_state([0.0, 0.0], 0.5)
    solutions = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
    values = [1.0, 2.0, 3.0, 4.0]
    with pytest.raises(ValueError):
        tell(state, solutions, values, strategy_parameters(3, popsize=4))
    with pytest.raises(ValueError):
        tell(state, solutions[:3], values[:3], strategy_parameters(2, popsize=4))
    with pytest.raises(ValueError):
        tell(state, solutions, values[:3], strategy_parameters(2, popsize=4))
    with pytest.raises(ValueError):
        tell(
            state,
            [[1.0], [0.0], [-1.0], [0.5]],
            values,
            strategy_parameters(2, popsize=4),
        )


def test_a_single_coordinate_start_is_accepted():
    state = initial_state([3], 2)
    assert state.mean == (3.0,)
    assert state.sigma == 2.0
    assert state.covariance == ((1.0,),)
    assert state.path_sigma == (0.0,) and state.path_c == (0.0,)
    assert state.evaluations == 0


def test_tell_rejects_a_dimension_mismatch_before_reading_the_solutions():
    state = initial_state([0.0, 0.0], 0.5)
    with pytest.raises(ValueError):
        tell(state, None, [], strategy_parameters(3, popsize=4))
