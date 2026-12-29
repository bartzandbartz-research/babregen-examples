"""A small CMA-ES, kept regenerable with babregen."""

from cmaregen.linalg import dot, eigh, eye, minus, plus
from cmaregen.objectives import elli, rosenbrock, sphere, tablet
from cmaregen.parameters import StrategyParameters, strategy_parameters
from cmaregen.recombination import new_mean, ranked
from cmaregen.strategy import Result, ask, fmin
from cmaregen.update import State, initial_state, tell

__all__ = [
    "Result",
    "State",
    "StrategyParameters",
    "ask",
    "dot",
    "eigh",
    "elli",
    "eye",
    "fmin",
    "initial_state",
    "minus",
    "new_mean",
    "plus",
    "ranked",
    "rosenbrock",
    "sphere",
    "strategy_parameters",
    "tablet",
    "tell",
]
