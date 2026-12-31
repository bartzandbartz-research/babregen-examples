"""The strategy parameters of the CMA-ES: the numbers that are fixed before the first step."""

from dataclasses import dataclass
from math import log

__all__ = ["StrategyParameters", "strategy_parameters"]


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


def strategy_parameters(dimension: int, popsize: int | None = None) -> StrategyParameters:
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
    if isinstance(dimension, bool) or not isinstance(dimension, int):
        raise TypeError("dimension must be an int")
    if popsize is not None and (
        isinstance(popsize, bool) or not isinstance(popsize, int)
    ):
        raise TypeError("popsize must be an int or None")

    if dimension < 1:
        raise ValueError("dimension must be at least 1")
    if popsize is not None and popsize < 2:
        raise ValueError("popsize must be at least 2")

    if popsize is None:
        popsize = 4 + int(3 * log(dimension))

    mu = popsize // 2
    top = log(popsize / 2 + 0.5)
    unnormalized_weights = [top - log(k + 1) for k in range(mu)]
    weight_sum = sum(unnormalized_weights)
    weights = tuple(weight / weight_sum for weight in unnormalized_weights)

    mueff = 1 / sum(weight**2 for weight in weights)
    cc = (4 + mueff / dimension) / (
        dimension + 4 + 2 * mueff / dimension
    )
    cs = (mueff + 2) / (dimension + mueff + 5)
    c1 = 2 / ((dimension + 1.3) ** 2 + mueff)
    cmu = min(
        1 - c1,
        2 * (mueff - 2 + 1 / mueff) / ((dimension + 2) ** 2 + mueff),
    )
    damps = 2 * mueff / popsize + 0.3 + cs

    return StrategyParameters(
        dimension=dimension,
        popsize=popsize,
        mu=mu,
        weights=weights,
        mueff=mueff,
        cc=cc,
        cs=cs,
        c1=c1,
        cmu=cmu,
        damps=damps,
    )
