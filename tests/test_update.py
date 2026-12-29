"""Unit tests of cmaregen.update."""

from cmaregen.parameters import strategy_parameters
from cmaregen.update import initial_state, tell


def test_a_step_keeps_the_dimension_of_every_field():
    parameters = strategy_parameters(3)
    state = initial_state([0.0, 0.0, 0.0], 1.0)
    points = [[float(k), float(-k), 0.5 * k] for k in range(parameters.popsize)]
    state = tell(
        state, points, [float(k) for k in range(parameters.popsize)], parameters
    )
    assert len(state.mean) == len(state.path_sigma) == len(state.path_c) == 3
    assert len(state.covariance) == 3 and state.evaluations == parameters.popsize
