# Regeneration bundle: cmaregen.parameters

Write `src/cmaregen/parameters.py` from scratch. You do not get the current implementation. Keep every public name and signature of the contract below, satisfy every intent item, and import nothing outside `depends_on`.

## Purpose

The strategy parameters of the CMA-ES, `strategy_parameters(dimension, popsize=None)`: the population size, the recombination weights and the learning rates, as a frozen dataclass `StrategyParameters`. The module is one function and one class without state. The values are the defaults of the module purecma of pycma.

Pace: fast (the durable evaluations (make regen-eval) and a clean babregen check).

## Architecture (compilation target)

- `allowed`, what `parameters` may import: nothing inside the package
- `depends_on`, what this unit may import: nothing inside the package
- convention: Python >= 3.13, standard library only: [project].dependencies stays empty
- convention: one module per unit; the package __init__ re-exports the public names
- convention: numbers are Python floats; an evaluation states the tolerance of every comparison that is not exact
- convention: a vector is a sequence of numbers and a matrix a sequence of rows; a function returns new lists or tuples and changes no argument
- convention: the state and the parameters are frozen dataclasses; a function that advances them returns a new object
- convention: the objective is minimised: the smallest value is the best
- convention: Google-style docstring with a live ```{python} Examples block for every public name
- open choice: the method of the eigendecomposition (Jacobi rotations, tridiagonal form and QL)
- open choice: loops, comprehensions or helper functions for the sums over coordinates
- open choice: private helpers and their names
- open choice: the names of local variables
- open choice: the wording of error messages

## Intent

### PAR-1

- scope: strategy_parameters
- invariant: Without `popsize` the population size is `4 + int(3 * log(N))` with the natural logarithm: 6 for 2 dimensions, 10 for 10, 15 for 40. A given `popsize` is kept. `mu` is `popsize // 2`, an `int`.
- reason: The logarithm of base 2 or 10 gives a plausible population size that is wrong, and `popsize / 2` gives a float that fails as the bound of a range in another unit.
- evaluations: test_the_default_population_size_grows_with_the_logarithm_of_the_dimension, test_mu_is_half_of_the_population_size_rounded_down
- decisions: follows-purecma

### PAR-2

- scope: strategy_parameters
- invariant: `weights` is a `tuple` of `mu` floats. Weight `k` is proportional to `log(popsize / 2 + 0.5) - log(k + 1)`. The weights are positive, decrease strictly and sum to 1.
- reason: Weights that are not divided by their sum move the mean by a multiple of the step, and the update of the covariance matrix assumes the sum 1. Weights of length `popsize` with zeros would change `mueff` for a reader that sums over all of them.
- evaluations: test_the_weights_are_positive_decrease_and_sum_to_one, test_the_weights_follow_the_logarithm_of_the_rank, test_the_weights_have_the_reference_values
- decisions: follows-purecma, floats-with-tolerance

### PAR-3

- scope: strategy_parameters
- invariant: `mueff` is `1 / sum(w**2 for w in weights)`. It lies between 1 and `mu`.
- reason: Every learning rate depends on `mueff`. The inverse of this number, or the sum of the squares without the inverse, still gives learning rates between 0 and 1, and the optimiser runs and converges slowly.
- evaluations: test_mueff_is_the_inverse_of_the_sum_of_the_squared_weights
- decisions: follows-purecma, floats-with-tolerance

### PAR-4

- scope: strategy_parameters
- invariant: `cc`, `cs`, `c1`, `cmu` and `damps` have the values of the formulas in the docstring, which are those of purecma, within a relative tolerance of 1e-12. `c1 + cmu` is at most 1: for a large population in few dimensions `cmu` is `1 - c1`, and for `mu == 1` it is 0.
- reason: The constants 1.3, 0.3, 4 and 5 of these formulas are tuned defaults that no derivation gives. A generator that writes them from memory mixes the versions of several papers, and only a comparison of numbers shows it.
- evaluations: test_the_learning_rates_have_the_reference_values, test_the_learning_rates_of_the_covariance_matrix_sum_to_one_at_most
- decisions: follows-purecma, floats-with-tolerance

### PAR-5

- scope: strategy_parameters
- invariant: A dimension below 1 and a population size below 2 raise `ValueError`. A dimension that is not an `int`, and a population size that is neither `None` nor an `int`, raise `TypeError`; a `bool` is not an `int` here.
- reason: This function is the one place where the two counts enter the package. `True` as a dimension would give a search space of one coordinate, and 2.0 would give weights and then fail in a `range`.
- evaluations: test_a_dimension_or_population_size_out_of_range_raises_value_error, test_an_argument_that_is_not_an_int_raises_type_error, test_a_dimension_below_one_raises_value_error_with_an_explicit_population_size
- decisions: argument-errors

### PAR-6

- scope: StrategyParameters
- invariant: The result is a `StrategyParameters` that cannot be changed: an assignment to a field raises `FrozenInstanceError`. Two results from equal arguments are equal.
- reason: The parameters are shared by every step of a run. A unit that could change the population size during a run would make the count of evaluations wrong for the others.
- evaluations: test_the_parameters_are_a_value_that_cannot_be_changed
- decisions: follows-purecma

## Provenance

### argument-errors: Counts are checked where they enter, lengths where they are combined

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: The units pass vectors and counts to each other. A check in every function would triple the code, and no check at all would let a wrong population size surface as an IndexError three units later.
- decision: (1) The dimension and the population size enter in strategy_parameters. It raises TypeError for a value that is not an int (a bool is not an int here) and ValueError for a value out of range. (2) A function that combines sequences raises ValueError when their lengths do not fit: the solutions and their fitness values, a solution and the dimension, a vector and a matrix. (3) A start without coordinates and a step size that is not positive raise ValueError in initial_state. (4) The numbers inside a vector are not checked. An int is as good as a float, and a value that is not a number fails in the arithmetic.
- rejected: check every number of every vector (the check would cost more than the arithmetic and would need a rule for NaN and infinity that the algorithm does not have)
- evidence: file:src/cmaregen/parameters.py
- evidence: file:src/cmaregen/recombination.py
- assumes: the callers are the units of this package and scripts of a person, and no service that receives untrusted input

### floats-with-tolerance: Evaluations compare floats with a stated tolerance or check a property

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: A regenerated module may add the same numbers in another order, and the last digits of a float then differ. An evaluation that asks for equal floats rejects a correct module, and one with a wide tolerance accepts a wrong constant.
- decision: (1) A value that is exact in binary arithmetic for every order of the operations is compared with ==: sums and products of small integers and of halves and quarters. (2) Every other value is compared with math.isclose and a relative tolerance: 1e-12 for a closed formula, 1e-9 for the state after several steps and for an eigendecomposition. The evaluation names the tolerance at the comparison. (3) Where many methods are correct, an evaluation checks a property and no value: the basis of eigh is orthonormal and rebuilds the matrix, the weights sum to 1, the covariance matrix stays positive definite, fmin reaches the minimum for several seeds. (4) No evaluation depends on the order in which a module draws random numbers.
- rejected: fractions.Fraction in place of float (the logarithm, the square root and the exponential have no exact value, and an optimiser that people use computes with floats)
- rejected: one tolerance of 1e-6 for every comparison (a learning rate with a constant 1.32 in place of 1.3 would pass in high dimensions)
- evidence: file:tests/test_regen_eval_parameters.py
- evidence: file:tests/test_regen_eval_linalg.py
- evidence: file:tests/test_regen_eval_strategy.py
- assumes: IEEE 754 double precision, the float of every Python that runs the examples

### follows-purecma: cmaregen follows the CMA-ES of the module purecma of pycma

- status: active, date 2026-12-22, approved by bartzbeielstein
- driver: The examples so far compute with integers, and every wrong result is wrong by a whole number. A third example shall be a numerical algorithm that people use, with constants that a generator cannot guess and with units that build on each other. The CMA-ES has a reference implementation in plain Python that is meant to be read: the module cma/more_algorithms/purecma.py of pycma.
- decision: (1) cmaregen implements the CMA-ES with positive recombination weights as purecma does: the default population size, the weights, the learning rates, the order of the updates in one step and the reasons to stop are those of the classes CMAESParameters and CMAES. (2) The code is written anew from the formulas, as six modules of functions on values. It is no copy of the file, and it leaves out what purecma has beyond the algorithm: negative weights, the delayed eigendecomposition, the logger and the plots. (3) The eigendecomposition is the cyclic Jacobi method in place of the tridiagonal method of purecma, because it is a tenth of the length. (4) Where an evaluation needs a number that only the formulas give, it compares with the value of purecma, as a literal with a relative tolerance. scripts/reference.py computes these values with pycma 4.6.0 and prints the largest difference to cmaregen: 8.4e-16 for the parameters of nine settings, 1.8e-15 for the state after four to six steps in 2, 3 and 5 dimensions. (5) pycma is no dependency. The README names pycma, its authors and its licence, the BSD 3-Clause License.
- rejected: depend on pycma and regenerate a wrapper (the units would hold no algorithm, and the examples use the standard library only)
- rejected: the formulas of the tutorial of Hansen (arXiv:1604.00772) in place of purecma (the tutorial gives another damping of the step size and negative weights; a runnable reference with the same defaults makes every number checkable)
- rejected: a class CMAES with the methods ask and tell, as in purecma (one class would be one unit; functions on frozen values give units that are small enough for one model session and that have dependencies)
- evidence: url:https://github.com/CMA-ES/pycma
- evidence: url:https://arxiv.org/abs/1604.00772
- evidence: file:scripts/reference.py
- assumes: the search spaces of the examples have at most about ten coordinates, so that two eigendecompositions for each step cost nothing that matters
- assumes: pycma 4.6.0: a later version may change a default, and the literals of the evaluations then state the version that they follow

## Public contract (signatures and docstrings, no bodies)

```python
"""The strategy parameters of the CMA-ES: the numbers that are fixed before the first step."""


@dataclass(frozen=True)
class StrategyParameters:
    """The fixed numbers of one CMA-ES for a search space of `dimension` coordinates.

    The object is a value: it cannot be changed, and two objects with equal fields are
    equal. `strategy_parameters` computes it; the class itself checks nothing.

    Args:
        dimension: Number of coordinates of a point, called N below.
        popsize: Number of points that are sampled in one step.
        mu: Number of the best points that form the new mean, ``popsize // 2``.
        weights: The `mu` recombination weights as a ``tuple``, the largest first. They
            are positive and sum to 1.
        mueff: The variance effective selection mass, ``1 / sum(w**2 for w in weights)``.
        cc: Learning rate of the evolution path of the covariance matrix.
        cs: Learning rate of the evolution path of the step size.
        c1: Learning rate of the rank-one update of the covariance matrix.
        cmu: Learning rate of the rank-mu update of the covariance matrix.
        damps: Damping of the step size.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters

        parameters = strategy_parameters(10)
        print(parameters.popsize, parameters.mu, round(parameters.mueff, 3))
        ```
    """
    dimension: int
    popsize: int
    mu: int
    weights: tuple[float, ...]
    mueff: float
    cc: float
    cs: float
    c1: float
    cmu: float
    damps: float


def strategy_parameters(dimension: int, popsize: int | None=None) -> StrategyParameters:
    """Return the default strategy parameters for a search space of `dimension` coordinates.

    With N for `dimension` and ``log`` for the natural logarithm, the fields are:

    - ``popsize``: the argument, or ``4 + int(3 * log(N))`` if it is ``None``;
    - ``mu = popsize // 2``;
    - ``weights``: weight ``k`` (from 0 to ``mu - 1``) is
      ``log(popsize / 2 + 0.5) - log(k + 1)``, divided by the sum of these `mu` numbers;
    - ``mueff = 1 / sum(w**2 for w in weights)``;
    - ``cc = (4 + mueff / N) / (N + 4 + 2 * mueff / N)``;
    - ``cs = (mueff + 2) / (N + mueff + 5)``;
    - ``c1 = 2 / ((N + 1.3)**2 + mueff)``;
    - ``cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((N + 2)**2 + mueff))``;
    - ``damps = 2 * mueff / popsize + 0.3 + cs``.

    Args:
        dimension: Number of coordinates of a point, an ``int`` of at least 1.
        popsize: Number of points sampled in one step, an ``int`` of at least 2, or
            ``None`` for the default.

    Returns:
        StrategyParameters: The parameters, with `weights` as a ``tuple`` of `mu` floats.

    Raises:
        TypeError: If `dimension` is not an ``int``, or if `popsize` is neither ``None``
            nor an ``int``. A ``bool`` is not an ``int`` here.
        ValueError: If `dimension` is smaller than 1 or `popsize` is smaller than 2.

    Examples:
        ```{python}
        from cmaregen.parameters import strategy_parameters

        parameters = strategy_parameters(2)
        print(parameters.popsize, [round(w, 4) for w in parameters.weights])
        ```
    """
    ...
```

## Durable evaluations

`tests/test_regen_eval_parameters.py`

```python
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
```

## Consumers (must keep working)

- `src/cmaregen/__init__.py` (code): re-exports both names
- `src/cmaregen/recombination.py` (code): reads mu, weights, popsize and dimension
- `src/cmaregen/update.py` (code): reads every field
- `src/cmaregen/strategy.py` (code): computes the parameters of a run and reads popsize
- `scripts/reference.py` (code): compares the parameters with purecma
- `tests/test_regen_eval_recombination.py` (code): the evaluations of recombination build parameters by hand and with strategy_parameters
- `tests/test_recombination.py` (code): the unit tests of recombination need parameters
- `tests/test_regen_eval_update.py` (code): the evaluations of update need parameters and read the weights and the learning rates
- `tests/test_update.py` (code): the unit test of update needs parameters
- `tests/test_regen_eval_strategy.py` (code): the evaluations of strategy need parameters for ask
- `README.md` (doc): shows the default population size
