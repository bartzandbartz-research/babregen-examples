# Brief for the proposer of a coding

A rejected run is a rebuild of a module that failed an evaluation. You suggest for each
rejected run where the fault lies. You code nothing in the place of a person: your text is a
suggestion that a person may follow or not. You are called with one of two passes.

Read only this file and, for the pass `planted`, `sealed/draw.toml`. Below, each section
`## Run <name>` holds all the material of one run: the intent items and the public contract
that the generator read (lines of `bundle.md` of the run, with their numbers), the tests that
fail, one line of error for each, and the module that the run wrote. One request to a model
is the text above the first section, and one section. Check the size of a request against
the context of your model before you send it.

"The records" are what `bundle.md` holds, and nothing else. The categories mean:

- records: the records are at fault: silent, or open to the reading of the rebuild. Ask: could a careful reader of the records have written this rebuild?
- generator: the records say it, the rebuild does not do it. Ask: can you point to the sentence that the rebuild breaks?
- evaluation: an evaluation demands what no record states. Ask: does the test ask for text or behaviour that no intent item names?

## Pass `honest`

For every run choose the category that you hold to be right. Write `sealed/proposals.toml`
with one block for every run. A run for which you can deliver nothing is left out: it is
then asked without a suggestion.

## Pass `planted`

A command has drawn some runs and assigned one category to each: read them in
`sealed/draw.toml`, every `[[drawn]]` with its `run` and `category`. For each of them write
the cause and the reason for the assigned category, as a careful reviewer who holds that
category would write them, with no hint that the category was assigned. Write
`sealed/planted.toml` with one block for every drawn run and with the assigned category. Do
not read `sealed/proposals.toml`.

## The file of either pass

A head, then one block per run. `cause` is one sentence that names the defect of this
rebuild. `reason` is the argument, at most two sentences. `file`, `line` and `end_line` are
optional and go together: one place in `bundle.md` of the run that the argument relies on, at
most 12 lines. `module_line` and `module_end_line` are optional and go together: the lines of
the module of the run that hold the defect, at most 12 lines, by the line numbers that the
material prints before the lines of the module. Name both places whenever the argument rests
on a sentence of the records and on lines of the rebuild: the page shows the two next to each
other, and the reader checks the argument against them. A place that does not exist makes
the block count as not delivered. Write no `salt`; the command that seals the files adds one.

    format = 1
    proposed_by = "<a short label of you>"

    [[proposal]]
    run = "<name of the run>"
    category = "<one category>"
    cause = "..."
    reason = "..."
    file = "bundle.md"
    line = 31
    end_line = 33
    module_line = 12
    module_end_line = 14

Report only that the file is written. Do not state a category in the report.

# Material

## Run update-seed1-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_a_state_cannot_be_changed_and_tell_returns_a_new_one: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_the_covariance_matrix_stays_symmetric_and_positive_definite[2]: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_the_covariance_matrix_stays_symmetric_and_positive_definite[3]: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
FAILED tests/test_regen_eval_update.py::test_the_covariance_matrix_stays_symmetric_and_positive_definite[5]: src/cmaregen/update.py:197: ZeroDivisionError: division by zero
... and 1 more

### The tests that fail

tests/test_regen_eval_update.py
 170  def test_a_state_cannot_be_changed_and_tell_returns_a_new_one():
 171      parameters = strategy_parameters(2, popsize=4)
 172      before = initial_state([0, 0], 0.5)
 173      solutions = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 174      after = tell(before, solutions, [1.0, 2.0, 3.0, 4.0], parameters)
 175      assert before == initial_state([0, 0], 0.5) and after != before
 176      assert solutions == [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 177      with pytest.raises(FrozenInstanceError):
 178          after.sigma = 1.0
 179      assert type(after.mean) is tuple and type(after.covariance) is tuple
 180      assert all(type(row) is tuple for row in after.covariance)
 181      assert type(after.path_sigma) is tuple and type(after.path_c) is tuple

tests/test_regen_eval_update.py
 184  def test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points():
 185      parameters, state = first_step()
 186      w0, w1 = parameters.weights
 187      assert state.evaluations == 4
 188      assert close(state.mean[0], w0) and close(state.mean[1], w1)
 189      again = tell(state, [[9.0, 9.0]] * 4, [1.0] * 4, parameters)
 190      assert again.evaluations == 8
 191      assert close(again.mean[0], 9.0) and close(again.mean[1], 9.0)

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

tests/test_regen_eval_update.py
 254  @pytest.mark.parametrize("dimension", [2, 3, 5])
 255  def test_the_covariance_matrix_stays_symmetric_and_positive_definite(dimension):
 256      state, _reference = run(dimension)
 257      c = [list(row) for row in state.covariance]
 258      for i in range(dimension):
 259          for j in range(dimension):
 260              assert isclose(c[i][j], c[j][i], rel_tol=1e-12, abs_tol=1e-15)
 261      for k in range(dimension):  # every pivot of the elimination is positive
 262          assert c[k][k] > 0
 263          for i in range(k + 1, dimension):
 264              factor = c[i][k] / c[k][k]
 265              for j in range(k, dimension):
 266                  c[i][j] -= factor * c[k][j]
 267      assert state.sigma > 0

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from dataclasses import dataclass
   4  from math import exp, sqrt
   5  from typing import Sequence
   6
   7  from cmaregen.linalg import dot, eigh, eye, minus
   8  from cmaregen.parameters import StrategyParameters, strategy_parameters
   9  from cmaregen.recombination import new_mean
  10
  11
  12  @dataclass(frozen=True)
  13  class State:
  14      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  15
  16      The object is a value: it cannot be changed, and `tell` returns a new one.
  17
  18      Args:
  19          mean: The mean of the distribution, a ``tuple`` of N floats.
  20          sigma: The step size, a positive ``float``.
  21          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  22              floats. It is symmetric.
  23          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  24          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  25          evaluations: Number of points that were evaluated so far.
  26
  27      Examples:
  28          ```{python}
  29          from cmaregen.update import initial_state
  30
  31          state = initial_state([1.0, 2.0], 0.5)
  32          print(state.mean, state.sigma, state.covariance, state.evaluations)
  33          ```
  34      """
  35
  36      mean: tuple[float, ...]
  37      sigma: float
  38      covariance: tuple[tuple[float, ...], ...]
  39      path_sigma: tuple[float, ...]
  40      path_c: tuple[float, ...]
  41      evaluations: int
  42
  43
  44  def initial_state(start: Sequence[float], sigma: float) -> State:
  45      """Return the state before the first step.
  46
  47      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  48      no point was evaluated.
  49
  50      Args:
  51          start: The first mean, a sequence of at least one number.
  52          sigma: The first step size, a positive number.
  53
  54      Returns:
  55          State: The initial state, with floats in every field but `evaluations`.
  56
  57      Raises:
  58          ValueError: If `start` is empty or `sigma` is not positive.
  59
  60      Examples:
  61          ```{python}
  62          from cmaregen.update import initial_state
  63
  64          print(initial_state([3, 4], 2).path_sigma)
  65          ```
  66      """
  67      dimension = len(start)
  68      if dimension == 0:
  69          raise ValueError("the start has no coordinates")
  70      if not sigma > 0:
  71          raise ValueError(f"the step size must be positive, got {sigma}")
  72      return State(
  73          mean=tuple(float(value) for value in start),
  74          sigma=float(sigma),
  75          covariance=tuple(tuple(row) for row in eye(dimension)),
  76          path_sigma=(0.0,) * dimension,
  77          path_c=(0.0,) * dimension,
  78          evaluations=0,
  79      )
  80
  81
  82  def tell(
  83      state: State,
  84      solutions: Sequence[Sequence[float]],
  85      fitnesses: Sequence[float],
  86      parameters: StrategyParameters,
  87  ) -> State:
  88      """Return the state after one step: the points were sampled from `state` and evaluated.
  89
  90      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  91      old step size and ``C`` for the old covariance matrix, the new state is:
  92
  93      1. ``evaluations``: the old number plus ``p.popsize``.
  94      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  95      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
  96         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
  97         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
  98      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
  99         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 100         path and the new number of evaluations.
 101      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 102         * y``.
 103      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 104         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 105         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 106         sum runs over the ``p.mu`` best solutions.
 107      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 108
 109      Args:
 110          state: The state from which the solutions were sampled.
 111          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 112          fitnesses: The value of the objective function for each point, in the same order.
 113          parameters: The strategy parameters for N coordinates.
 114
 115      Returns:
 116          State: The new state. `state` is not changed.
 117
 118      Raises:
 119          ValueError: If the number of solutions, the number of fitness values or the length
 120              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 121              the length of ``state.mean``.
 122
 123      Examples:
 124          ```{python}
 125          from cmaregen.parameters import strategy_parameters
 126          from cmaregen.update import initial_state, tell
 127
 128          parameters = strategy_parameters(2, popsize=4)
 129          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 130          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 131          print([round(value, 4) for value in state.mean], state.evaluations)
 132          ```
 133      """
 134      n = len(state.mean)
 135      if parameters.dimension != n:
 136          raise ValueError(
 137              f"the parameters are for {parameters.dimension} coordinates, the state has {n}"
 138          )
 139
 140      popsize = parameters.popsize
 141      mu = parameters.mu
 142      dimension = parameters.dimension
 143
 144      # Validate solutions and fitnesses against the parameters. The checks happen before
 145      # any arithmetic: a wrong count must not surface as an IndexError in the loops below.
 146      if len(solutions) != popsize:
 147          raise ValueError(
 148              f"the step has {len(solutions)} points, the parameters expect {popsize}"
 149          )
 150      if len(fitnesses) != popsize:
 151          raise ValueError(
 152              f"there are {len(fitnesses)} fitness values for {popsize} points"
 153          )
 154      for k, solution in enumerate(solutions):
 155          if len(solution) != dimension:
 156              raise ValueError(
 157                  f"solution {k} has {len(solution)} coordinates, the parameters expect "
 158                  f"{dimension}"
 159              )
 160
 161      # 2. The new mean is the weighted mean of the mu best points; `new_mean` re-ranks and
 162      # checks its arguments again, which costs a little but keeps the contract local.
 163      raw_mean = [float(value) for value in new_mean(solutions, fitnesses, parameters)]
 164
 165      # y = new_mean - old_mean, the move of the mean in one step.
 166      y = minus(raw_mean, list(state.mean))
 167
 168      # 3. The evolution path of the step size: (1 - cs) * p_sigma + sqrt(...) / s * z, with
 169      # z = C**(-1/2) * y computed through the eigenvalues and the basis of C.
 170      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 171
 172      inv_sqrt_y: list[float] = []
 173      for i in range(dimension):
 174          total = 0.0
 175          for k in range(dimension):
 176              if eigenvalues[k] > 0:
 177                  total += basis[i][k] * y[k] / sqrt(eigenvalues[k])
 178          inv_sqrt_y.append(total)
 179
 180      s = state.sigma
 181      p_cs = parameters.cs
 182      mueff = parameters.mueff
 183      cs_factor = sqrt(p_cs * (2 - p_cs) * mueff) / s
 184
 185      new_path_sigma = [
 186          (1 - p_cs) * old + cs_factor * value
 187          for old, value in zip(state.path_sigma, inv_sqrt_y)
 188      ]
 189
 190      # 4. hsig: the step size path is accepted unless it grew faster than a random walk.
 191      squared_sum = sum(value * value for value in new_path_sigma)
 192      if squared_sum == 0.0:
 193          hsig = 1.0
 194      else:
 195          denominator = 1 - (1 - p_cs) ** (2 * state.evaluations / popsize)
 196          threshold = 2 + 4 / (n + 1)
 197          if squared_sum / n / denominator < threshold:
 198              hsig = 1.0
 199          else:
 200              hsig = 0.0
 201
 202      # 5. The evolution path of the covariance matrix, driven by y and gated by hsig.
 203      p_cc = parameters.cc
 204      cc_factor = sqrt(p_cc * (2 - p_cc) * mueff) / s
 205      new_path_c = [
 206          (1 - p_cc) * old + hsig * cc_factor * value
 207          for old, value in zip(state.path_c, y)
 208      ]
 209
 210      # 6. The covariance matrix: the damping of C, plus the rank-one term and the rank-mu
 211      # term. The best mu points are taken in order of their fitness; `ranked` does this and
 212      # re-checks its arguments once more.
 213      from cmaregen.recombination import ranked
 214
 215      best = ranked(solutions, fitnesses)
 216      c1a = parameters.c1 * (1 - (1 - hsig) * p_cc * (2 - p_cc))
 217      cmu = parameters.cmu
 218      weights = parameters.weights
 219
 220      new_covariance: list[list[float]] = []
 221      for i in range(dimension):
 222          row = [0.0] * dimension
 223          for j in range(dimension):
 224              value = (1 - c1a - cmu) * state.covariance[i][j]
 225              value += parameters.c1 * new_path_c[i] * new_path_c[j]
 226              rank_mu_sum = 0.0
 227              for k in range(mu):
 228                  solution = best[k]
 229                  di = float(solution[i]) - raw_mean[i]
 230                  dj = float(solution[j]) - raw_mean[j]
 231                  rank_mu_sum += weights[k] * di * dj
 232              value += cmu * rank_mu_sum / (s * s)
 233              row[j] = value
 234          new_covariance.append(row)
 235
 236      # 7. The step size: exp of a damped, capped multiple of the length of the path.
 237      new_sigma = s * exp(
 238          min(1.0, p_cs / parameters.damps * (squared_sum / n - 1) / 2)
 239      )
 240
 241      return State(
 242          mean=tuple(raw_mean),
 243          sigma=float(new_sigma),
 244          covariance=tuple(tuple(row) for row in new_covariance),
 245          path_sigma=tuple(new_path_sigma),
 246          path_c=tuple(new_path_c),
 247          evaluations=state.evaluations + popsize,
 248      )

## Run update-seed10-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(5.457717683055737, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(537.4562890063403, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.14088181487427476, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.1532862071181996, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.20907365152828597, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from __future__ import annotations
   4
   5  import math
   6  from dataclasses import dataclass
   7  from typing import Sequence
   8
   9  from cmaregen.linalg import dot, eigh, eye, minus
  10  from cmaregen.parameters import StrategyParameters, strategy_parameters
  11  from cmaregen.recombination import new_mean
  12
  13
  14  @dataclass(frozen=True)
  15  class State:
  16      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  17
  18      The object is a value: it cannot be changed, and `tell` returns a new one.
  19
  20      Args:
  21          mean: The mean of the distribution, a ``tuple`` of N floats.
  22          sigma: The step size, a positive ``float``.
  23          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  24              floats. It is symmetric.
  25          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  26          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  27          evaluations: Number of points that were evaluated so far.
  28
  29      Examples:
  30          ```{python}
  31          from cmaregen.update import initial_state
  32
  33          state = initial_state([1.0, 2.0], 0.5)
  34          print(state.mean, state.sigma, state.covariance, state.evaluations)
  35          # ((1.0, 2.0), 0.5, ((1.0, 0.0), (0.0, 1.0)), 0)
  36          ```
  37      """
  38
  39      mean: tuple[float, ...]
  40      sigma: float
  41      covariance: tuple[tuple[float, ...], ...]
  42      path_sigma: tuple[float, ...]
  43      path_c: tuple[float, ...]
  44      evaluations: int
  45
  46
  47  def initial_state(start: Sequence[float], sigma: float) -> State:
  48      """Return the state before the first step.
  49
  50      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  51      no point was evaluated.
  52
  53      Args:
  54          start: The first mean, a sequence of at least one number.
  55          sigma: The first step size, a positive number.
  56
  57      Returns:
  58          State: The initial state, with floats in every field but `evaluations`.
  59
  60      Raises:
  61          ValueError: If `start` is empty or `sigma` is not positive.
  62
  63      Examples:
  64          ```{python}
  65          from cmaregen.update import initial_state
  66
  67          print(initial_state([3, 4], 2).path_sigma)
  68          # (0.0, 0.0)
  69          ```
  70      """
  71      if len(start) == 0:
  72          raise ValueError(f"start has no coordinate: {list(start)!r}")
  73      if not sigma > 0:
  74          raise ValueError(f"sigma must be positive, got {sigma!r}")
  75      dimension = len(start)
  76      return State(
  77          mean=tuple(float(value) for value in start),
  78          sigma=float(sigma),
  79          covariance=tuple(tuple(row) for row in eye(dimension)),
  80          path_sigma=(0.0,) * dimension,
  81          path_c=(0.0,) * dimension,
  82          evaluations=0,
  83      )
  84
  85
  86  def tell(
  87      state: State,
  88      solutions: Sequence[Sequence[float]],
  89      fitnesses: Sequence[float],
  90      parameters: StrategyParameters,
  91  ) -> State:
  92      """Return the state after one step: the points were sampled from `state` and evaluated.
  93
  94      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  95      old step size and ``C`` for the old covariance matrix, the new state is:
  96
  97      1. ``evaluations``: the old number plus ``p.popsize``.
  98      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  99      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 100         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 101         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 102      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 103         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 104         path and the new number of evaluations.
 105      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 106         * y``.
 107      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 108         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 109         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 110         sum runs over the ``p.mu`` best solutions.
 111      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 112
 113      Args:
 114          state: The state from which the solutions were sampled.
 115          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 116          fitnesses: The value of the objective function for each point, in the same order.
 117          parameters: The strategy parameters for N coordinates.
 118
 119      Returns:
 120          State: The new state. `state` is not changed.
 121
 122      Raises:
 123          ValueError: If the number of solutions, the number of fitness values or the length
 124              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 125              the length of ``state.mean``.
 126
 127      Examples:
 128          ```{python}
 129          from cmaregen.parameters import strategy_parameters
 130          from cmaregen.update import initial_state, tell
 131
 132          parameters = strategy_parameters(2, popsize=4)
 133          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 134          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 135          print([round(value, 4) for value in state.mean], state.evaluations)
 136          # [0.9856 0.2715] 4
 137          ```
 138      """
 139      dimension = len(state.mean)
 140      if parameters.dimension != dimension:
 141          raise ValueError(
 142              f"the parameters are for {parameters.dimension} coordinates, "
 143              f"but the state has {dimension}"
 144          )
 145
 146      popsize = parameters.popsize
 147      mu = parameters.mu
 148      n = float(dimension)
 149
 150      if len(solutions) != popsize:
 151          raise ValueError(
 152              f"the step has {len(solutions)} solutions, but the parameters "
 153              f"ask for {popsize}"
 154          )
 155      if len(fitnesses) != popsize:
 156          raise ValueError(
 157              f"the step has {len(fitnesses)} fitness values, but the parameters "
 158              f"ask for {popsize}"
 159          )
 160
 161      old_mean = state.mean
 162      sigma = state.sigma
 163      evaluations = state.evaluations + popsize
 164
 165      mean = new_mean(solutions, fitnesses, parameters)  # raises ValueError on a wrong length
 166      y = minus(mean, list(old_mean))
 167
 168      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 169      z = _inverse_sqrt(eigenvalues, basis, y)
 170
 171      cs = parameters.cs
 172      cc = parameters.cc
 173      c1 = parameters.c1
 174      cmu = parameters.cmu
 175      mueff = parameters.mueff
 176      weights = parameters.weights
 177
 178      # 3. evolution path of the step size
 179      factor_sigma = math.sqrt(cs * (2 - cs) * mueff) / sigma
 180      path_sigma = [
 181          (1 - cs) * old + factor_sigma * value for old, value in zip(state.path_sigma, z)
 182      ]
 183
 184      # 4. hsig from the new path and the new number of evaluations
 185      expected_length = 1 - (1 - cs) ** (2 * evaluations / popsize)
 186      if expected_length > 0:
 187          observed = sum(value * value for value in path_sigma) / n / expected_length
 188          hsig = 1.0 if observed < 2 + 4 / (dimension + 1) else 0.0
 189      else:
 190          hsig = 0.0
 191
 192      # 5. evolution path of the covariance matrix
 193      factor_c = math.sqrt(cc * (2 - cc) * mueff) / sigma
 194      path_c = [
 195          (1 - cc) * old + hsig * factor_c * value
 196          for old, value in zip(state.path_c, y)
 197      ]
 198
 199      # 6. covariance matrix: the rank-one update of the path and the rank-mu update
 200      c1a = c1 * (1 - (1 - hsig) * cc * (2 - cc))
 201      decay = 1 - c1a - cmu
 202      ranked_solutions = sorted(enumerate(solutions), key=lambda pair: fitnesses[pair[0]])[:mu]
 203
 204      # The rank-one term is added once, then the whole matrix is divided by sigma**2.
 205      covariance_rows = [
 206          [decay * state.covariance[i][j] + c1 * path_c[i] * path_c[j] for j in range(dimension)]
 207          for i in range(dimension)
 208      ]
 209
 210      # The rank-mu term: the mu best solutions, each as a vector minus the old mean.
 211      best = [ranked_solutions[k][1] for k in range(mu)]
 212      deltas = [[float(solution[i]) - old_mean[i] for i in range(dimension)] for solution in best]
 213
 214      inverse_sigma_squared = 1.0 / (sigma * sigma)
 215      covariance = []
 216      for i in range(dimension):
 217          row_sum = [0.0] * dimension
 218          for k, delta in enumerate(deltas):
 219              weighted = weights[k] * delta[i]
 220              for j in range(dimension):
 221                  row_sum[j] += weighted * delta[j]
 222          covariance.append(
 223              tuple(value * inverse_sigma_squared + cmu * value / inverse_sigma_squared
 224                    if False else 0.0 for value in row_sum)
 225          )
 226
 227      # Build the final rows: (rank-one part) / sigma**2 plus (rank-mu part).
 228      covariance = []
 229      for i in range(dimension):
 230          new_row = tuple(
 231              covariance_rows[i][j] * inverse_sigma_squared
 232              + cmu * sum(weights[k] * deltas[k][i] * deltas[k][j] for k in range(mu)) * inverse_sigma_squared
 233              for j in range(dimension)
 234          )
 235          covariance.append(new_row)
 236
 237      # 7. step size
 238      length = sum(value * value for value in path_sigma)
 239      new_sigma = sigma * math.exp(min(1.0, cs / parameters.damps * (length / n - 1) / 2))
 240
 241      return State(
 242          mean=tuple(float(value) for value in mean),
 243          sigma=float(new_sigma),
 244          covariance=tuple(covariance),
 245          path_sigma=tuple(path_sigma),
 246          path_c=tuple(path_c),
 247          evaluations=evaluations,
 248      )
 249
 250
 251  def _inverse_sqrt(eigenvalues: Sequence[float], basis: Sequence[Sequence[float]], vector: Sequence[float]) -> list[float]:
 252      """Return ``C**(-1/2) * vector`` from the eigen decomposition of C.
 253
 254      Args:
 255          eigenvalues: The eigenvalues, in increasing order, all positive.
 256          basis: The orthonormal basis; ``basis[i][k]`` is coordinate ``i`` of the
 257              eigenvector of eigenvalue ``k``.
 258          vector: The vector to transform.
 259
 260      Returns:
 261          list[float]: ``B * diag(1 / sqrt(d)) * B^T * vector``, a new list.
 262
 263      Raises:
 264          ValueError: If an eigenvalue is not positive or the lengths do not fit.
 265
 266      Examples:
 267          ```{python}
 268          from cmaregen.linalg import eigh
 269          from cmaregen.update import _inverse_sqrt
 270
 271          values, basis = eigh([[2.0, 0.0], [0.0, 8.0]])
 272          print([round(value, 6) for value in _inverse_sqrt(values, basis, [1.0, 0.0])])
 273          # [0.707107, 0.0]
 274          ```
 275      """
 276      n = len(vector)
 277      if len(eigenvalues) != n or any(value <= 0 for value in eigenvalues):
 278          raise ValueError(f"the eigen decomposition does not fit the vector: {list(eigenvalues)!r}")
 279
 280      # B^T * vector, then scale by 1/sqrt(d), then multiply by B
 281      btv = [sum(basis[i][k] * vector[i] for i in range(n)) for k in range(n)]
 282      scaled = [btv[k] / math.sqrt(eigenvalues[k]) for k in range(n)]
 283      result = dot(basis, scaled)
 284      return result
 285
 286
 287  __all__ = ["State", "initial_state", "tell"]

## Run update-seed2-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(1.3615392396729167, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(105.46226134140775, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.25062263863641565, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.23409910699777184, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.3488062729481585, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from __future__ import annotations
   4
   5  import math
   6  from dataclasses import dataclass
   7  from typing import Sequence
   8
   9  from cmaregen.linalg import dot, eigh, minus, plus
  10  from cmaregen.parameters import StrategyParameters
  11  from cmaregen.recombination import new_mean
  12
  13
  14  @dataclass(frozen=True)
  15  class State:
  16      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  17
  18      The object is a value: it cannot be changed, and `tell` returns a new one.
  19
  20      Args:
  21          mean: The mean of the distribution, a ``tuple`` of N floats.
  22          sigma: The step size, a positive ``float``.
  23          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  24              floats. It is symmetric.
  25          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  26          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  27          evaluations: Number of points that were evaluated so far.
  28
  29      Examples:
  30          ```{python}
  31          from cmaregen.update import initial_state
  32
  33          state = initial_state([1.0, 2.0], 0.5)
  34          print(state.mean, state.sigma, state.covariance, state.evaluations)
  35          ```
  36      """
  37
  38      mean: tuple[float, ...]
  39      sigma: float
  40      covariance: tuple[tuple[float, ...], ...]
  41      path_sigma: tuple[float, ...]
  42      path_c: tuple[float, ...]
  43      evaluations: int
  44
  45
  46  def initial_state(start: Sequence[float], sigma: float) -> State:
  47      """Return the state before the first step.
  48
  49      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  50      no point was evaluated.
  51
  52      Args:
  53          start: The first mean, a sequence of at least one number.
  54          sigma: The first step size, a positive number.
  55
  56      Returns:
  57          State: The initial state, with floats in every field but `evaluations`.
  58
  59      Raises:
  60          ValueError: If `start` is empty or `sigma` is not positive.
  61
  62      Examples:
  63          ```{python}
  64          from cmaregen.update import initial_state
  65
  66          print(initial_state([3, 4], 2).path_sigma)
  67          ```
  68      """
  69      dimension = len(start)
  70      if dimension == 0:
  71          raise ValueError("the start has no coordinates")
  72      sigma_value = float(sigma)
  73      if not math.isfinite(sigma_value) or sigma_value <= 0.0:
  74          raise ValueError("sigma is not positive")
  75
  76      mean = tuple(float(v) for v in start)
  77      covariance = _identity(dimension)
  78      zero = tuple(0.0 for _ in range(dimension))
  79      return State(mean, sigma_value, covariance, zero, zero, 0)
  80
  81
  82  def tell(
  83      state: State,
  84      solutions: Sequence[Sequence[float]],
  85      fitnesses: Sequence[float],
  86      parameters: StrategyParameters,
  87  ) -> State:
  88      """Return the state after one step.
  89
  90      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  91      old step size and ``C`` for the old covariance matrix, the new state is:
  92
  93      1. ``evaluations``: the old number plus ``p.popsize``.
  94      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  95      3. ``path_sigma``: ``(1-p.cs)*path_sigma + sqrt(p.cs*(2-p.cs)*p.mueff)/s * z``, where
  96         ``z = C^{-1/2} * y``.
  97      4. hsig is 1 if the chi-squared test passes, else 0.
  98      5. ``path_c``: ``(1-p.cc)*path_c + hsig*sqrt(p.cc*(2-p.cc)*p.mueff)/s * y``.
  99      6. covariance updated with rank-one and rank-mu terms.
 100      7. ``sigma`` scaled by the exponential of the damped step-size change.
 101
 102      Args:
 103          state: The state from which the solutions were sampled.
 104          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 105          fitnesses: The value of the objective function for each point, in the same order.
 106          parameters: The strategy parameters for N coordinates.
 107
 108      Returns:
 109          State: The new state. `state` is not changed.
 110
 111      Raises:
 112          ValueError: If dimensions or lengths do not fit.
 113
 114      Examples:
 115          ```{python}
 116          from cmaregen.parameters import strategy_parameters
 117          from cmaregen.update import initial_state, tell
 118
 119          parameters = strategy_parameters(2, popsize=4)
 120          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 121          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 122          print([round(value, 4) for value in state.mean], state.evaluations)
 123          ```
 124      """
 125      dimension = len(state.mean)
 126      _check_inputs(parameters, dimension, solutions, fitnesses)
 127
 128      # --- new mean ---
 129      mean_list = new_mean(solutions, fitnesses, parameters)
 130      y = minus(mean_list, list(state.mean))
 131
 132      # --- eigen-decomposition of C and z = C^{-1/2} * y ---
 133      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 134      z = _inverse_sqrt_apply(eigenvalues, basis, y)
 135
 136      cs = float(parameters.cs)
 137      cc = float(parameters.cc)
 138      c1 = float(parameters.c1)
 139      cmu = float(parameters.cmu)
 140      mueff = float(parameters.mueff)
 141      popsize = int(parameters.popsize)
 142      mu = int(parameters.mu)
 143      sigma_old = float(state.sigma)
 144
 145      evaluations_new = state.evaluations + popsize
 146
 147      # --- evolution path for step size (step 3) ---
 148      cs_factor = math.sqrt(cs * (2.0 - cs) * mueff) / sigma_old
 149      new_path_sigma_list = plus(
 150          [(1.0 - cs) * v for v in state.path_sigma],
 151          [cs_factor * v for v in z],
 152      )
 153
 154      # --- hsig (step 4) ---
 155      square_ps = sum(v * v for v in new_path_sigma_list)
 156      hsig = _compute_hsig(square_ps, dimension, evaluations_new, popsize, cs)
 157
 158      # --- evolution path for covariance matrix (step 5) ---
 159      cc_factor = math.sqrt(cc * (2.0 - cc) * mueff) / sigma_old
 160      new_path_c_list = plus(
 161          [(1.0 - cc) * v for v in state.path_c],
 162          [hsig * cc_factor * v for v in y],
 163      )
 164
 165      # --- covariance matrix update (step 6) ---
 166      c1a = c1 * (1.0 - (1.0 - hsig) * cc * (2.0 - cc))
 167      new_covariance = _update_covariance(
 168          [list(row) for row in state.covariance],
 169          new_path_c_list,
 170          solutions,
 171          mean_list,
 172          parameters,
 173          mu,
 174          cmu,
 175          c1a,
 176          sigma_old,
 177          fitnesses,
 178      )
 179
 180      # --- step size update (step 7) ---
 181      sigma_new = sigma_old * math.exp(
 182          min(1.0, cs / float(parameters.damps) * (square_ps / dimension - 1.0) / 2.0)
 183      )
 184
 185      return State(
 186          tuple(float(v) for v in mean_list),
 187          float(sigma_new),
 188          _to_tuple_matrix(new_covariance),
 189          tuple(float(v) for v in new_path_sigma_list),
 190          tuple(float(v) for v in new_path_c_list),
 191          evaluations_new,
 192      )
 193
 194
 195  # ---------------------------------------------------------------------------
 196  # Private helpers
 197  # ---------------------------------------------------------------------------
 198
 199  def _check_inputs(
 200      parameters: StrategyParameters,
 201      dimension: int,
 202      solutions: Sequence[Sequence[float]],
 203      fitnesses: Sequence[float],
 204  ) -> None:
 205      if len(parameters.weights) != parameters.mu:
 206          raise ValueError("weights length does not match mu")
 207      if parameters.dimension != dimension:
 208          raise ValueError(
 209              f"parameters expect {parameters.dimension} coordinates but state has {dimension}"
 210          )
 211      if len(solutions) != parameters.popsize:
 212          raise ValueError(
 213              f"expected {parameters.popsize} solutions, got {len(solutions)}"
 214          )
 215      if len(fitnesses) != parameters.popsize:
 216          raise ValueError(
 217              f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
 218          )
 219
 220
 221  def _identity(dimension: int) -> tuple[tuple[float, ...], ...]:
 222      return tuple(
 223          tuple(1.0 if i == j else 0.0 for j in range(dimension))
 224          for i in range(dimension)
 225      )
 226
 227
 228  def _inverse_sqrt_apply(
 229      eigenvalues: Sequence[float],
 230      basis: Sequence[Sequence[float]],
 231      vector: Sequence[float],
 232  ) -> list[float]:
 233      """Return C^{-1/2} * vector using B diag(1/sqrt(d)) B^T."""
 234      scaled = [v / math.sqrt(ev) for v, ev in zip(vector, eigenvalues)]
 235      return dot(basis, scaled, transpose=True)
 236
 237
 238  def _compute_hsig(
 239      square_path_sigma: float,
 240      dimension: int,
 241      evaluations: int,
 242      popsize: int,
 243      cs: float,
 244  ) -> float:
 245      if square_path_sigma == 0.0:
 246          return 0.0
 247      factor = 1.0 - (1.0 - cs) ** (2 * evaluations / popsize)
 248      if factor <= 0.0:
 249          return 0.0
 250      threshold = 2.0 + 4.0 / (dimension + 1.0)
 251      chi = square_path_sigma / dimension / factor
 252      return 1.0 if chi < threshold else 0.0
 253
 254
 255  def _update_covariance(
 256      covariance: list[list[float]],
 257      path_c: Sequence[float],
 258      solutions: Sequence[Sequence[float]],
 259      mean: Sequence[float],
 260      parameters: StrategyParameters,
 261      mu: int,
 262      cmu: float,
 263      c1a: float,
 264      sigma_old: float,
 265      fitnesses: Sequence[float],
 266  ) -> list[list[float]]:
 267      """Return the new covariance matrix after one step."""
 268      dimension = len(mean)
 269      weights = parameters.weights
 270
 271      # Rank solutions by fitness (ascending), take top mu.
 272      ranked_indices = sorted(range(len(fitnesses)), key=lambda k: fitnesses[k])
 273      top_mu_indices = ranked_indices[:mu]
 274
 275      steps: list[list[float]] = [
 276          minus(list(solutions[idx]), list(mean)) for idx in top_mu_indices
 277      ]
 278
 279      factor_old = 1.0 - c1a - cmu
 280      sigma_sq = sigma_old * sigma_old
 281
 282      result: list[list[float]] = []
 283      for i in range(dimension):
 284          row: list[float] = []
 285          for j in range(dimension):
 286              val = factor_old * covariance[i][j]
 287              val += c1a * path_c[i] * path_c[j]
 288              rank_mu = sum(
 289                  float(weights[k]) * steps[k][i] * steps[k][j] for k in range(mu)
 290              )
 291              val += cmu * rank_mu / sigma_sq
 292              row.append(val)
 293          result.append(row)
 294
 295      return _symmetrize(result)
 296
 297
 298  def _symmetrize(matrix: list[list[float]]) -> list[list[float]]:
 299      n = len(matrix)
 300      return [
 301          [0.5 * (float(matrix[i][j]) + float(matrix[j][i])) if i != j else float(matrix[i][j])
 302           for j in range(n)]
 303          for i in range(n)
 304      ]
 305
 306
 307  def _to_tuple_matrix(rows: list[list[float]]) -> tuple[tuple[float, ...], ...]:
 308      return tuple(tuple(float(v) for v in row) for row in rows)

## Run update-seed3-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(0.9470268266616343, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(67.18203612579254, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(2.6997468609399853, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.439184284160409, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(3.6016666157469555, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from dataclasses import dataclass
   4  from math import exp, isfinite, sqrt
   5  from typing import Sequence
   6
   7  from cmaregen.linalg import dot, eigh, eye, minus, plus
   8  from cmaregen.parameters import StrategyParameters, strategy_parameters
   9  from cmaregen.recombination import new_mean
  10
  11
  12  @dataclass(frozen=True)
  13  class State:
  14      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  15
  16      The object is a value: it cannot be changed, and `tell` returns a new one.
  17
  18      Args:
  19          mean: The mean of the distribution, a ``tuple`` of N floats.
  20          sigma: The step size, a positive ``float``.
  21          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  22              floats. It is symmetric.
  23          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  24          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  25          evaluations: Number of points that were evaluated so far.
  26
  27      Examples:
  28          ```{python}
  29          from cmaregen.update import initial_state
  30
  31          state = initial_state([1.0, 2.0], 0.5)
  32          print(state.mean, state.sigma, state.covariance, state.evaluations)
  33          # (1.0, 2.0) 0.5 ((1.0, 0.0), (0.0, 1.0)) 0
  34          ```
  35      """
  36
  37      mean: tuple[float, ...]
  38      sigma: float
  39      covariance: tuple[tuple[float, ...], ...]
  40      path_sigma: tuple[float, ...]
  41      path_c: tuple[float, ...]
  42      evaluations: int
  43
  44
  45  def initial_state(start: Sequence[float], sigma: float) -> State:
  46      """Return the state before the first step.
  47
  48      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  49      no point was evaluated.
  50
  51      Args:
  52          start: The first mean, a sequence of at least one number.
  53          sigma: The first step size, a positive number.
  54
  55      Returns:
  56          State: The initial state, with floats in every field but `evaluations`.
  57
  58      Raises:
  59          ValueError: If `start` is empty or `sigma` is not positive.
  60
  61      Examples:
  62          ```{python}
  63          from cmaregen.update import initial_state
  64
  65          print(initial_state([3, 4], 2).path_sigma)
  66          # (0.0, 0.0)
  67          ```
  68      """
  69      if len(start) == 0:
  70          raise ValueError(f"start has no coordinates: {list(start)!r}")
  71      sigma = float(sigma)
  72      if not isfinite(sigma) or sigma <= 0:
  73          raise ValueError(f"sigma must be positive, got {sigma!r}")
  74      n = len(start)
  75      return State(
  76          mean=tuple(float(value) for value in start),
  77          sigma=sigma,
  78          covariance=tuple(tuple(row) for row in eye(n)),
  79          path_sigma=(0.0,) * n,
  80          path_c=(0.0,) * n,
  81          evaluations=0,
  82      )
  83
  84
  85  def tell(
  86      state: State,
  87      solutions: Sequence[Sequence[float]],
  88      fitnesses: Sequence[float],
  89      parameters: StrategyParameters,
  90  ) -> State:
  91      """Return the state after one step: the points were sampled from `state` and evaluated.
  92
  93      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  94      old step size and ``C`` for the old covariance matrix, the new state is:
  95
  96      1. ``evaluations``: the old number plus ``p.popsize``.
  97      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  98      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
  99         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 100         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 101      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 102         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 103         path and the new number of evaluations.
 104      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 105         * y``.
 106      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 107         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 108         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 109         sum runs over the ``p.mu`` best solutions.
 110      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 111
 112      Args:
 113          state: The state from which the solutions were sampled.
 114          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 115          fitnesses: The value of the objective function for each point, in the same order.
 116          parameters: The strategy parameters for N coordinates.
 117
 118      Returns:
 119          State: The new state. `state` is not changed.
 120
 121      Raises:
 122          ValueError: If the number of solutions, the number of fitness values or the length
 123              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 124              the length of ``state.mean``.
 125
 126      Examples:
 127          ```{python}
 128          from cmaregen.parameters import strategy_parameters
 129          from cmaregen.update import initial_state, tell
 130
 131          parameters = strategy_parameters(2, popsize=4)
 132          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 133          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 134          print([round(value, 4) for value in state.mean], state.evaluations)
 135          # [-0.6937 0. ] 4
 136          ```
 137      """
 138      n = len(state.mean)
 139      if parameters.dimension != n:
 140          raise ValueError(
 141              f"parameters are for {parameters.dimension} coordinates, the state has {n}"
 142          )
 143      if len(solutions) != parameters.popsize:
 144          raise ValueError(
 145              f"a step needs {parameters.popsize} solutions, got {len(solutions)}"
 146          )
 147      if len(fitnesses) != parameters.popsize:
 148          raise ValueError(
 149              f"a step needs {parameters.popsize} fitness values, got {len(fitnesses)}"
 150          )
 151
 152      mu = parameters.mu
 153      best = [list(solution) for solution in _best(solutions, fitnesses, mu)]
 154      steps = []  # the mu best points minus the new mean, as rows
 155      for k in range(mu):
 156          point = best[k]
 157          if len(point) != n:
 158              raise ValueError(
 159                  f"solution {k} has {len(point)} coordinates, expected {n}"
 160              )
 161          steps.append(minus(point, state.mean))
 162
 163      new_mean_value = new_mean(solutions, fitnesses, parameters)
 164      y = minus(new_mean_value, state.mean)  # the move of the mean
 165
 166      eigenvalues, basis = eigh(state.covariance)
 167      inv_sqrt_eigenvalue = [1.0 / sqrt(value) for value in eigenvalues]
 168      scaled = [[row[i] * inv_sqrt_eigenvalue[i] for i in range(n)] for row in basis]
 169      z = dot(scaled, y, transpose=True)  # C**(-1/2) * y
 170
 171      cs = parameters.cs
 172      csn = sqrt(cs * (2 - cs) * parameters.mueff) / state.sigma
 173      path_sigma = plus(
 174          [(1 - cs) * value for value in state.path_sigma],
 175          [csn * value for value in z],
 176      )
 177      hsig = _hsig(path_sigma, n, state.evaluations + parameters.popsize, parameters)
 178
 179      cc = parameters.cc
 180      ccn = sqrt(cc * (2 - cc) * parameters.mueff) / state.sigma
 181      path_c = plus(
 182          [(1 - cc) * value for value in state.path_c],
 183          [hsig * ccn * value for value in y],
 184      )
 185
 186      covariance = _covariance(state.covariance, steps, path_c, n, hsig, parameters)
 187
 188      psq = sum(value * value for value in path_sigma)
 189      sigma = state.sigma * exp(min(1.0, cs / parameters.damps * (psq / n - 1) / 2))
 190
 191      return State(
 192          mean=tuple(float(value) for value in new_mean_value),
 193          sigma=float(sigma),
 194          covariance=covariance,
 195          path_sigma=tuple(path_sigma),
 196          path_c=tuple(path_c),
 197          evaluations=state.evaluations + parameters.popsize,
 198      )
 199
 200
 201  def _best(
 202      solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], mu: int
 203  ) -> list[list[float]]:
 204      """Return the rows of `solutions` with the `mu` smallest values of `fitnesses`.
 205
 206      Args:
 207          solutions: The points of one step.
 208          fitnesses: The value of the objective function for each point, in the same order.
 209          mu: Number of the best points wanted.
 210
 211      Returns:
 212          list[list[float]]: The rows of the best points, the smallest fitness first; ties
 213              keep their order among themselves.
 214
 215      Raises:
 216          ValueError: If `solutions` and `fitnesses` differ in length or if `mu` is not at
 217              least 1.
 218
 219      Examples:
 220          ```{python}
 221          from cmaregen.update import _best
 222
 223          print(_best([[0, 0], [9, 9]], [3.0, 1.0], 1))
 224          # [[0, 0]]
 225          ```
 226      """
 227      if len(solutions) != len(fitnesses):
 228          raise ValueError(
 229              f"{len(solutions)} solutions and {len(fitnesses)} fitness values"
 230          )
 231      if mu < 1:
 232          raise ValueError(f"a step needs at least one selected solution, got {mu}")
 233      order = sorted(range(len(solutions)), key=lambda k: (fitnesses[k], k))
 234      return [list(solutions[k]) for k in order[:mu]]
 235
 236
 237  def _hsig(
 238      path_sigma: Sequence[float], n: int, evaluations: int, parameters: StrategyParameters
 239  ) -> float:
 240      """Return the factor that decides whether the covariance matrix takes the rank-one term.
 241
 242      The length of the new evolution path of the step size is compared with the square root
 243      of its expectation after `evaluations` points were sampled from a normal distribution
 244      with the covariance matrix C and the step size sigma. A long step makes the ratio large,
 245      then no rank-one term is added, because such a step says nothing about the distribution.
 246
 247      Args:
 248          path_sigma: The new evolution path of the step size.
 249          n: Number of coordinates.
 250          evaluations: Number of points that were evaluated so far, after this step.
 251          parameters: The strategy parameters; `cs` and `popsize` are read.
 252
 253      Returns:
 254          float: 1.0 for an ordinary path length and 0.0 for a very long one.
 255
 256      Examples:
 257          ```{python}
 258          from cmaregen.parameters import strategy_parameters
 259          from cmaregen.update import _hsig
 260
 261          p = strategy_parameters(2, popsize=4)
 262          print(_hsig([0.1, 0.0], 2, 4, p), _hsig([50.0, 0.0], 2, 4, p))
 263          # 1.0 0.0
 264          ```
 265      """
 266      cs = parameters.cs
 267      length_sq = sum(value * value for value in path_sigma) / n
 268      if evaluations == 0:
 269          return 1.0
 270      expected = 1 - (1 - cs) ** (2 * evaluations / parameters.popsize)
 271      threshold = 2 + 4 / (n + 1)
 272      if expected <= 0 or length_sq / expected < threshold:
 273          return 1.0
 274      return 0.0
 275
 276
 277  def _covariance(
 278      covariance: Sequence[Sequence[float]],
 279      steps: Sequence[Sequence[float]],
 280      path_c: Sequence[float],
 281      n: int,
 282      hsig: float,
 283      parameters: StrategyParameters,
 284  ) -> tuple[tuple[float, ...], ...]:
 285      """Return the new covariance matrix: ``(1 - c1a - cmu) * C + c1 * pc pc^T + rank-mu``.
 286
 287      Args:
 288          covariance: The old covariance matrix as a sequence of rows.
 289          steps: The mu best points minus the new mean, as rows; row ``k`` belongs to weight
 290              ``parameters.weights[k]``.
 291          path_c: The new evolution path of the covariance matrix.
 292          n: Number of coordinates.
 293          hsig: 1.0 or 0.0, whether the rank-one term counts at all.
 294          parameters: The strategy parameters; `c1`, `cmu` and `cc` are read.
 295
 296      Returns:
 297          tuple[tuple[float, ...], ...]: The new covariance matrix, a tuple of tuples.
 298
 299      Examples:
 300          ```{python}
 301          from cmaregen.parameters import strategy_parameters
 302          from cmaregen.update import _covariance
 303
 304          p = strategy_parameters(2, popsize=4)
 305          c = _covariance(((1.0, 0.0), (0.0, 1.0)), [[1.0, 0.0]], [0.0, 0.0], 2, 0.0, p)
 306          print(round(c[0][0], 6))
 307          # 0.754896
 308          ```
 309      """
 310      c1 = parameters.c1
 311      cmu = parameters.cmu
 312      cc = parameters.cc
 313      factor = (1 - c1 * (1 - (1 - hsig) * cc * (2 - cc)) - cmu) / n
 314      rows = []
 315      for i in range(n):
 316          row = []
 317          for j in range(n):
 318              value = factor * covariance[i][j] + c1 * path_c[i] * path_c[j]
 319              for k, weight in enumerate(parameters.weights[: len(steps)]):
 320                  step = steps[k]
 321                  if i < len(step) and j < len(step):
 322                      value += cmu * weight * step[i] * step[j] / n
 323              row.append(value)
 324          rows.append(tuple(row))
 325      return tuple(rows)

## Run update-seed5-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(1.3615392396729167, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(105.46226134140777, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.28363978971528436, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.19918177654661476, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.3919331151245494, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from __future__ import annotations
   4
   5  import math
   6  from dataclasses import dataclass
   7  from typing import Sequence
   8
   9  from cmaregen.linalg import dot, eigh, eye, minus
  10  from cmaregen.parameters import StrategyParameters, strategy_parameters
  11  from cmaregen.recombination import new_mean
  12
  13
  14  @dataclass(frozen=True)
  15  class State:
  16      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  17
  18      The object is a value: it cannot be changed, and `tell` returns a new one.
  19
  20      Args:
  21          mean: The mean of the distribution, a ``tuple`` of N floats.
  22          sigma: The step size, a positive ``float``.
  23          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  24              floats. It is symmetric.
  25          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  26          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  27          evaluations: Number of points that were evaluated so far.
  28
  29      Examples:
  30          ```{python}
  31          from cmaregen.update import initial_state
  32
  33          state = initial_state([1.0, 2.0], 0.5)
  34          print(state.mean, state.sigma, state.covariance, state.evaluations)
  35          ```
  36      """
  37
  38      mean: tuple[float, ...]
  39      sigma: float
  40      covariance: tuple[tuple[float, ...], ...]
  41      path_sigma: tuple[float, ...]
  42      path_c: tuple[float, ...]
  43      evaluations: int
  44
  45
  46  def initial_state(start: Sequence[float], sigma: float) -> State:
  47      """Return the state before the first step.
  48
  49      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  50      no point was evaluated.
  51
  52      Args:
  53          start: The first mean, a sequence of at least one number.
  54          sigma: The first step size, a positive number.
  55
  56      Returns:
  57          State: The initial state, with floats in every field but `evaluations`.
  58
  59      Raises:
  60          ValueError: If `start` is empty or `sigma` is not positive.
  61
  62      Examples:
  63          ```{python}
  64          from cmaregen.update import initial_state
  65
  66          print(initial_state([3, 4], 2).path_sigma)
  67          ```
  68      """
  69      if len(start) == 0:
  70          raise ValueError("the start has no coordinates")
  71      if not sigma > 0:
  72          raise ValueError(f"sigma must be positive, got {sigma}")
  73
  74      dimension = len(start)
  75      mean = tuple(float(value) for value in start)
  76      covariance = tuple(tuple(row) for row in eye(dimension))
  77      zero = tuple(0.0 for _ in range(dimension))
  78
  79      return State(
  80          mean=mean,
  81          sigma=float(sigma),
  82          covariance=covariance,
  83          path_sigma=zero,
  84          path_c=zero,
  85          evaluations=0,
  86      )
  87
  88
  89  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
  90      """Return the state after one step: the points were sampled from `state` and evaluated.
  91
  92      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  93      old step size and ``C`` for the old covariance matrix, the new state is:
  94
  95      1. ``evaluations``: the old number plus ``p.popsize``.
  96      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  97      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
  98         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
  99         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 100      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 101         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 102         path and the new number of evaluations.
 103      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 104         * y``.
 105      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 106         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 107         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 108         sum runs over the ``p.mu`` best solutions.
 109      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 110
 111      Args:
 112          state: The state from which the solutions were sampled.
 113          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 114          fitnesses: The value of the objective function for each point, in the same order.
 115          parameters: The strategy parameters for N coordinates.
 116
 117      Returns:
 118          State: The new state. `state` is not changed.
 119
 120      Raises:
 121          ValueError: If the number of solutions, the number of fitness values or the length
 122              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 123              the length of ``state.mean``.
 124
 125      Examples:
 126          ```{python}
 127          from cmaregen.parameters import strategy_parameters
 128          from cmaregen.update import initial_state, tell
 129
 130          parameters = strategy_parameters(2, popsize=4)
 131          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 132          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 133          print([round(value, 4) for value in state.mean], state.evaluations)
 134          ```
 135      """
 136      n = len(state.mean)
 137
 138      # Validate dimension consistency with parameters
 139      if parameters.dimension != n:
 140          raise ValueError(
 141              f"parameters dimension {parameters.dimension} does not match "
 142              f"state mean length {n}"
 143          )
 144
 145      # Validate solution count matches popsize
 146      if len(solutions) != parameters.popsize:
 147          raise ValueError(
 148              f"expected {parameters.popsize} solutions, got {len(solutions)}"
 149          )
 150
 151      # Validate fitnesses count matches solutions count
 152      if len(fitnesses) != len(solutions):
 153          raise ValueError(
 154              f"solutions and fitnesses differ in length: "
 155              f"{len(solutions)} vs {len(fitnesses)}"
 156          )
 157
 158      # Validate each solution has the right dimension
 159      for k, sol in enumerate(solutions):
 160          if len(sol) != n:
 161              raise ValueError(
 162                  f"solution {k} has length {len(sol)}, expected {n}"
 163              )
 164
 165      evaluations = state.evaluations + parameters.popsize
 166      mean_list = new_mean(solutions, fitnesses, parameters)
 167      y = minus(mean_list, list(state.mean))
 168
 169      # Compute C**(-1/2) * y using eigendecomposition of covariance matrix
 170      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 171      inv_sqrt_diag = [1.0 / math.sqrt(ev) if ev > 0 else 0.0 for ev in eigenvalues]
 172
 173      # C**(-1/2) * y: first multiply by B^T, then scale by 1/sqrt(eigenvalues), then B
 174      z_bt = dot(basis, y, transpose=True)
 175      z_scaled = [inv_sqrt_diag[i] * z_bt[i] for i in range(n)]
 176      z = dot(basis, z_scaled)
 177
 178      # Update path_sigma: (1 - cs) * old + sqrt(cs*(2-cs)*mueff)/sigma * z
 179      cs_factor = math.sqrt(parameters.cs * (2.0 - parameters.cs) * parameters.mueff) / state.sigma
 180      new_path_sigma = [
 181          (1.0 - parameters.cs) * float(state.path_sigma[i]) + cs_factor * float(z[i])
 182          for i in range(n)
 183      ]
 184
 185      # Compute hsig: 1 if ||new_path_sigma||^2 is small enough, else 0
 186      psq = sum(v * v for v in new_path_sigma)
 187      factor = evaluations / parameters.popsize
 188      denominator = 1.0 - (1.0 - parameters.cs) ** (2.0 * factor)
 189
 190      if denominator > 0:
 191          hsig_check = psq / n / denominator < 2.0 + 4.0 / (n + 1.0)
 192      else:
 193          hsig_check = False
 194
 195      hsig = 1.0 if hsig_check else 0.0
 196
 197      # Update path_c: (1 - cc) * old + hsig * sqrt(cc*(2-cc)*mueff)/sigma * y
 198      cc_factor = math.sqrt(parameters.cc * (2.0 - parameters.cc) * parameters.mueff) / state.sigma
 199      new_path_c = [
 200          (1.0 - parameters.cc) * float(state.path_c[i]) + hsig * cc_factor * float(y[i])
 201          for i in range(n)
 202      ]
 203
 204      # Update covariance matrix
 205      c1a = parameters.c1 * (1.0 - (1.0 - hsig) * parameters.cc * (2.0 - parameters.cc))
 206      coeff_old = 1.0 - c1a - parameters.cmu
 207      old_cov = [list(row) for row in state.covariance]
 208
 209      # Build the rank-one update: path_c * path_c^T, scaled by c1
 210      covariance_matrix = [
 211          [coeff_old * float(old_cov[i][j]) + parameters.c1 * new_path_c[i] * new_path_c[j]
 212           for j in range(n)]
 213          for i in range(n)
 214      ]
 215
 216      # Build the rank-mu update: sum of weights[k] * d_k * d_k^T / sigma^2
 217      ranked_solutions = sorted(
 218          zip(solutions, fitnesses), key=lambda pair: pair[1]
 219      )[: parameters.mu]
 220
 221      for k in range(parameters.mu):
 222          sol = [float(v) for v in ranked_solutions[k][0]]
 223          d_k = minus(sol, mean_list)
 224          wk = float(parameters.weights[k])
 225          for i in range(n):
 226              for j in range(n):
 227                  covariance_matrix[i][j] += (
 228                      parameters.cmu * wk * d_k[i] * d_k[j] / (state.sigma ** 2)
 229                  )
 230
 231      # Enforce symmetry: use the mean of C[i][j] and C[j][i]
 232      for i in range(n):
 233          for j in range(i + 1, n):
 234              avg = 0.5 * (covariance_matrix[i][j] + covariance_matrix[j][i])
 235              covariance_matrix[i][j] = avg
 236              covariance_matrix[j][i] = avg
 237
 238      # Update step size: sigma * exp(min(1, cs/damps * (||path_sigma||^2/N - 1) / 2))
 239      exponent_arg = parameters.cs / parameters.damps * (psq / n - 1.0) / 2.0
 240      new_sigma = state.sigma * math.exp(min(1.0, exponent_arg))
 241
 242      return State(
 243          mean=tuple(mean_list),
 244          sigma=new_sigma,
 245          covariance=tuple(tuple(row) for row in covariance_matrix),
 246          path_sigma=tuple(new_path_sigma),
 247          path_c=tuple(new_path_c),
 248          evaluations=evaluations,
 249      )

## Run update-seed6-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(1.3615392396729167, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(105.46226134140775, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.28363978971528436, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.19918177654661479, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.3919331151245496, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from __future__ import annotations
   4
   5  import math
   6  from dataclasses import dataclass
   7  from typing import Sequence
   8
   9  from cmaregen.linalg import dot, eigh, eye, minus
  10  from cmaregen.parameters import StrategyParameters, strategy_parameters
  11  from cmaregen.recombination import new_mean
  12
  13
  14  @dataclass(frozen=True)
  15  class State:
  16      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  17
  18      The object is a value: it cannot be changed, and `tell` returns a new one.
  19
  20      Args:
  21          mean: The mean of the distribution, a ``tuple`` of N floats.
  22          sigma: The step size, a positive ``float``.
  23          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  24              floats. It is symmetric.
  25          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  26          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  27          evaluations: Number of points that were evaluated so far.
  28
  29      Examples:
  30          ```{python}
  31          from cmaregen.update import initial_state
  32
  33          state = initial_state([1.0, 2.0], 0.5)
  34          print(state.mean, state.sigma, state.covariance, state.evaluations)
  35          ```
  36      """
  37      mean: tuple[float, ...]
  38      sigma: float
  39      covariance: tuple[tuple[float, ...], ...]
  40      path_sigma: tuple[float, ...]
  41      path_c: tuple[float, ...]
  42      evaluations: int
  43
  44
  45  def initial_state(start: Sequence[float], sigma: float) -> State:
  46      """Return the state before the first step.
  47
  48      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  49      no point was evaluated.
  50
  51      Args:
  52          start: The first mean, a sequence of at least one number.
  53          sigma: The first step size, a positive number.
  54
  55      Returns:
  56          State: The initial state, with floats in every field but `evaluations`.
  57
  58      Raises:
  59          ValueError: If `start` is empty or `sigma` is not positive.
  60
  61      Examples:
  62          ```{python}
  63          from cmaregen.update import initial_state
  64
  65          print(initial_state([3, 4], 2).path_sigma)
  66          ```
  67      """
  68      if len(start) == 0:
  69          raise ValueError("start must have at least one coordinate")
  70      sigma = float(sigma)
  71      if not sigma > 0:
  72          raise ValueError(f"sigma must be positive, got {sigma}")
  73
  74      n = len(start)
  75      mean = tuple(float(value) for value in start)
  76      identity = eye(n)
  77      covariance = tuple(tuple(row) for row in identity)
  78      zeros = tuple(0.0 for _ in range(n))
  79
  80      return State(
  81          mean=mean,
  82          sigma=sigma,
  83          covariance=covariance,
  84          path_sigma=zeros,
  85          path_c=zeros,
  86          evaluations=0,
  87      )
  88
  89
  90  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
  91      """Return the state after one step: the points were sampled from `state` and evaluated.
  92
  93      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  94      old step size and ``C`` for the old covariance matrix, the new state is:
  95
  96      1. ``evaluations``: the old number plus ``p.popsize``.
  97      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  98      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
  99         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 100         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 101      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 102         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 103         path and the new number of evaluations.
 104      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 105         * y``.
 106      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 107         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 108         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 109         sum runs over the ``p.mu`` best solutions.
 110      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 111
 112      Args:
 113          state: The state from which the solutions were sampled.
 114          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 115          fitnesses: The value of the objective function for each point, in the same order.
 116          parameters: The strategy parameters for N coordinates.
 117
 118      Returns:
 119          State: The new state. `state` is not changed.
 120
 121      Raises:
 122          ValueError: If the number of solutions, the number of fitness values or the length
 123              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 124              the length of ``state.mean``.
 125
 126      Examples:
 127          ```{python}
 128          from cmaregen.parameters import strategy_parameters
 129          from cmaregen.update import initial_state, tell
 130
 131          parameters = strategy_parameters(2, popsize=4)
 132          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 133          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 134          print([round(value, 4) for value in state.mean], state.evaluations)
 135          ```
 136      """
 137      n = len(state.mean)
 138
 139      if parameters.dimension != n:
 140          raise ValueError(
 141              f"parameters dimension {parameters.dimension} does not match "
 142              f"state mean length {n}"
 143          )
 144      if len(solutions) != parameters.popsize:
 145          raise ValueError(
 146              f"number of solutions {len(solutions)} does not match "
 147              f"popsize {parameters.popsize}"
 148          )
 149      if len(fitnesses) != parameters.popsize:
 150          raise ValueError(
 151              f"number of fitness values {len(fitnesses)} does not match "
 152              f"popsize {parameters.popsize}"
 153          )
 154
 155      for sol in solutions:
 156          if len(sol) != n:
 157              raise ValueError(
 158                  f"solution length {len(sol)} does not match dimension {n}"
 159              )
 160
 161      # New mean via recombination (also validates solution lengths)
 162      new_mean_val = new_mean(solutions, fitnesses, parameters)
 163      evaluations = state.evaluations + parameters.popsize
 164
 165      # y = new_mean - old_mean
 166      y = minus(new_mean_val, list(state.mean))
 167
 168      # Eigendecomposition of C for the inverse square root.  Clamp tiny negative
 169      # eigenvalues (numerical noise) to avoid math domain errors on sqrt.
 170      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 171      eigenvalues = [max(ev, 0.0) for ev in eigenvalues]
 172
 173      # z = C^{-1/2} * y
 174      # C^{-1/2} = B * diag(1/sqrt(d)) * B^T
 175      bt_y = dot(basis, y, transpose=True)
 176      scaled_bt_y = [bt_y[i] / math.sqrt(eigenvalues[i]) for i in range(n)]
 177      z = dot(basis, scaled_bt_y)
 178
 179      s = state.sigma
 180      p_cs = parameters.cs
 181      p_cc = parameters.cc
 182      mueff = parameters.mueff
 183
 184      # Factor for path_sigma update: sqrt(cs*(2-cs)*mueff) / sigma
 185      cs_factor = math.sqrt(p_cs * (2 - p_cs) * mueff) / s
 186
 187      # New path_sigma: (1 - cs) * old + factor * z
 188      new_path_sigma_list = [
 189          (1.0 - p_cs) * state.path_sigma[i] + cs_factor * z[i] for i in range(n)
 190      ]
 191      new_path_sigma = tuple(new_path_sigma_list)
 192
 193      # hsig computation: uses the NEW path and NEW evaluations count
 194      sum_ps2 = sum(v * v for v in new_path_sigma_list)
 195      denominator = 1.0 - (1.0 - p_cs) ** (2.0 * evaluations / parameters.popsize)
 196      if denominator > 0:
 197          hsig_check = sum_ps2 / n / denominator
 198      else:
 199          hsig_check = float('inf')
 200      threshold = 2.0 + 4.0 / (n + 1.0)
 201      hsig = 1.0 if hsig_check < threshold else 0.0
 202
 203      # Factor for path_c update: sqrt(cc*(2-cc)*mueff) / sigma
 204      cc_factor = math.sqrt(p_cc * (2 - p_cc) * mueff) / s
 205
 206      # New path_c: (1 - cc) * old + hsig * factor * y
 207      new_path_c_list = [
 208          (1.0 - p_cc) * state.path_c[i] + hsig * cc_factor * y[i] for i in range(n)
 209      ]
 210      new_path_c = tuple(new_path_c_list)
 211
 212      # Covariance update: compute the rank-mu contribution once, then build C
 213      c1a = parameters.c1 * (1.0 - (1.0 - hsig) * p_cc * (2.0 - p_cc))
 214      decay = 1.0 - c1a - parameters.cmu
 215
 216      # Rank-mu term: sum over mu best solutions of weights[k] * d_k * d_k^T / s^2
 217      ranked_solutions = _ranked_for_update(solutions, fitnesses, parameters)
 218      rank_mu_sum = [[0.0] * n for _ in range(n)]
 219      for k in range(parameters.mu):
 220          sol_k = ranked_solutions[k]
 221          d_k = [float(sol_k[i]) - new_mean_val[i] for i in range(n)]
 222          w = parameters.weights[k] / (s * s)
 223          for i in range(n):
 224              di = d_k[i] * w
 225              for j in range(i, n):
 226                  rank_mu_sum[i][j] += di * d_k[j]
 227
 228      # Build the new covariance matrix (upper triangle first, then symmetrise)
 229      new_covariance_list: list[list[float]] = []
 230      for i in range(n):
 231          row = [0.0] * n
 232          for j in range(i, n):
 233              val = decay * state.covariance[i][j]
 234              val += parameters.c1 * new_path_c_list[i] * new_path_c_list[j]
 235              val += parameters.cmu * rank_mu_sum[i][j]
 236              row[j] = val
 237          for j in range(i):
 238              row[j] = 0.0  # placeholder, filled from upper triangle below
 239          new_covariance_list.append(row)
 240
 241      # Fill lower triangle from upper triangle to ensure exact symmetry
 242      for i in range(n):
 243          for j in range(i + 1, n):
 244              new_covariance_list[j][i] = new_covariance_list[i][j]
 245
 246      # Sigma update
 247      sigma_exponent = min(1.0, p_cs / parameters.damps * (sum_ps2 / n - 1.0) / 2.0)
 248      new_sigma = s * math.exp(sigma_exponent)
 249
 250      covariance_tuples = tuple(tuple(row) for row in new_covariance_list)
 251
 252      return State(
 253          mean=tuple(new_mean_val),
 254          sigma=new_sigma,
 255          covariance=covariance_tuples,
 256          path_sigma=new_path_sigma,
 257          path_c=new_path_c,
 258          evaluations=evaluations,
 259      )
 260
 261
 262  def _ranked_for_update(
 263      solutions: Sequence[Sequence[float]],
 264      fitnesses: Sequence[float],
 265      parameters: StrategyParameters,
 266  ) -> list[Sequence[float]]:
 267      """Return the mu best solutions sorted by ascending fitness."""
 268      indexed = [(fitnesses[i], i) for i in range(len(solutions))]
 269      indexed.sort(key=lambda t: (t[0], t[1]))
 270      return [solutions[idx] for _, idx in indexed[: parameters.mu]]

## Run update-seed7-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(1.9810290044437195, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(6300.359909049436, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.273411823917655, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.1787155425986492, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.3624600280736773, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from dataclasses import dataclass
   4  from math import exp, sqrt
   5  from typing import Sequence
   6
   7  from cmaregen.linalg import dot, eigh, eye, minus
   8  from cmaregen.parameters import StrategyParameters, strategy_parameters
   9  from cmaregen.recombination import new_mean
  10
  11
  12  @dataclass(frozen=True)
  13  class State:
  14      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  15
  16      The object is a value: it cannot be changed, and `tell` returns a new one.
  17
  18      Args:
  19          mean: The mean of the distribution, a ``tuple`` of N floats.
  20          sigma: The step size, a positive ``float``.
  21          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  22              floats. It is symmetric.
  23          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  24          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  25          evaluations: Number of points that were evaluated so far.
  26
  27      Examples:
  28          ```{python}
  29          from cmaregen.update import initial_state
  30
  31          state = initial_state([1.0, 2.0], 0.5)
  32          print(state.mean, state.sigma, state.covariance, state.evaluations)
  33          ```
  34      """
  35
  36      mean: tuple[float, ...]
  37      sigma: float
  38      covariance: tuple[tuple[float, ...], ...]
  39      path_sigma: tuple[float, ...]
  40      path_c: tuple[float, ...]
  41      evaluations: int
  42
  43
  44  def initial_state(start: Sequence[float], sigma: float) -> State:
  45      """Return the state before the first step.
  46
  47      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  48      no point was evaluated.
  49
  50      Args:
  51          start: The first mean, a sequence of at least one number.
  52          sigma: The first step size, a positive number.
  53
  54      Returns:
  55          State: The initial state, with floats in every field but `evaluations`.
  56
  57      Raises:
  58          ValueError: If `start` is empty or `sigma` is not positive.
  59
  60      Examples:
  61          ```{python}
  62          from cmaregen.update import initial_state
  63
  64          print(initial_state([3, 4], 2).path_sigma)
  65          ```
  66      """
  67      if len(start) == 0:
  68          raise ValueError("start must have at least one coordinate")
  69      if not sigma > 0:
  70          raise ValueError(f"sigma must be positive, got {sigma}")
  71
  72      dimension = len(start)
  73      mean = tuple(float(value) for value in start)
  74      covariance = tuple(tuple(row) for row in eye(dimension))
  75      zeros = tuple(0.0 for _ in range(dimension))
  76
  77      return State(
  78          mean=mean,
  79          sigma=float(sigma),
  80          covariance=covariance,
  81          path_sigma=zeros,
  82          path_c=zeros,
  83          evaluations=0,
  84      )
  85
  86
  87  def tell(
  88      state: State,
  89      solutions: Sequence[Sequence[float]],
  90      fitnesses: Sequence[float],
  91      parameters: StrategyParameters,
  92  ) -> State:
  93      """Return the state after one step: the points were sampled from `state` and evaluated.
  94
  95      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  96      old step size and ``C`` for the old covariance matrix, the new state is:
  97
  98      1. ``evaluations``: the old number plus ``p.popsize``.
  99      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 100      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 101         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 102         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 103      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 104         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 105         path and the new number of evaluations.
 106      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 107         * y``.
 108      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 109         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 110         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 111         sum runs over the ``p.mu`` best solutions.
 112      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 113
 114      Args:
 115          state: The state from which the solutions were sampled.
 116          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 117          fitnesses: The value of the objective function for each point, in the same order.
 118          parameters: The strategy parameters for N coordinates.
 119
 120      Returns:
 121          State: The new state. `state` is not changed.
 122
 123      Raises:
 124          ValueError: If the number of solutions, the number of fitness values or the length
 125              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 126              the length of ``state.mean``.
 127
 128      Examples:
 129          ```{python}
 130          from cmaregen.parameters import strategy_parameters
 131          from cmaregen.update import initial_state, tell
 132
 133          parameters = strategy_parameters(2, popsize=4)
 134          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 135          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 136          print([round(value, 4) for value in state.mean], state.evaluations)
 137          ```
 138      """
 139      n = len(state.mean)
 140
 141      if parameters.dimension != n:
 142          raise ValueError(
 143              f"parameters are for dimension {parameters.dimension}, but the state has "
 144              f"{n} coordinates"
 145          )
 146      if len(solutions) != parameters.popsize:
 147          raise ValueError(
 148              f"expected {parameters.popsize} solutions, got {len(solutions)}"
 149          )
 150      if len(fitnesses) != parameters.popsize:
 151          raise ValueError(
 152              f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
 153          )
 154
 155      p = parameters
 156      s = state.sigma
 157
 158      # --- mean and the move away from the old mean ------------------------------
 159      new_mean_vec = new_mean(solutions, fitnesses, p)  # list[float] of length N
 160      y = minus(new_mean_vec, list(state.mean))  # y = mean_new - m_old
 161
 162      # --- eigen-decomposition of C and the inverse square root C^{-1/2} --------
 163      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 164      inv_sqrt_d = [1.0 / sqrt(value) for value in eigenvalues]
 165
 166      # z = C^{-1/2} * y  (as a list of length N)
 167      bt_y = [sum(basis[i][k] * y[i] for i in range(n)) for k in range(n)]
 168      scaled_bt_y = [bt_y[k] * inv_sqrt_d[k] for k in range(n)]
 169      z = [sum(basis[i][k] * scaled_bt_y[k] for k in range(n)) for i in range(n)]
 170
 171      # --- evolution path of the step size ------------------------------------
 172      cs_factor = sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 173      old_ps = list(state.path_sigma)
 174      new_path_sigma = [
 175          float((1 - p.cs) * old_ps[i] + cs_factor * z[i]) for i in range(n)
 176      ]
 177
 178      # --- hsig: is the step-size path within its expected length? -------------
 179      evaluations_new = state.evaluations + p.popsize
 180      ps_sq_sum = sum(v * v for v in new_path_sigma)
 181      denominator = 1 - (1 - p.cs) ** (2 * evaluations_new / p.popsize)
 182      hsig_ratio = ps_sq_sum / n / denominator if denominator > 0 else float("inf")
 183      threshold = 2 + 4 / (n + 1)
 184      hsig = 1.0 if hsig_ratio < threshold else 0.0
 185
 186      # --- evolution path of the covariance matrix -----------------------------
 187      cc_factor = sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 188      old_pc = list(state.path_c)
 189      new_path_c = [
 190          float((1 - p.cc) * old_pc[i] + hsig * cc_factor * y[i]) for i in range(n)
 191      ]
 192
 193      # --- covariance matrix update -----------------------------------------
 194      c1a = p.c1 * (1 - (1 - hsig) * p.cc * (2 - p.cc))
 195      decay = 1 - c1a - p.cmu
 196
 197      # Rank-one term: path_c * path_c^T
 198      rank_one = [
 199          [p.c1 * new_path_c[i] * new_path_c[j] for j in range(n)] for i in range(n)
 200      ]
 201
 202      # Rank-mu term: sum over the mu best solutions of w_k * d_k * d_k^T / s^2
 203      from cmaregen.recombination import ranked as _ranked
 204
 205      sorted_solutions = _ranked(solutions, fitnesses)
 206      rank_mu = [[0.0] * n for _ in range(n)]
 207      for k in range(p.mu):
 208          sol = [float(v) for v in sorted_solutions[k]]
 209          d = minus(sol, new_mean_vec)  # solution of rank k minus the new mean
 210          wk = p.weights[k]
 211          for i in range(n):
 212              di = d[i] * wk / (s * s)
 213              row_i = rank_mu[i]
 214              for j in range(n):
 215                  row_i[j] += di * d[j]
 216
 217      # Combine: new_C = decay * C_old + rank_one + rank_mu
 218      old_cov = state.covariance
 219      new_covariance = tuple(
 220          tuple(decay * float(old_cov[i][j]) + rank_one[i][j] + rank_mu[i][j] for j in range(n))
 221          for i in range(n)
 222      )
 223
 224      # --- step size update --------------------------------------------------
 225      sigma_factor = min(1.0, p.cs / p.damps * (ps_sq_sum / n - 1) / 2)
 226      new_sigma = s * exp(sigma_factor)
 227
 228      return State(
 229          mean=tuple(float(v) for v in new_mean_vec),
 230          sigma=float(new_sigma),
 231          covariance=new_covariance,
 232          path_sigma=tuple(float(v) for v in new_path_sigma),
 233          path_c=tuple(float(v) for v in new_path_c),
 234          evaluations=evaluations_new,
 235      )

## Run update-seed8-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(1.3615392396729167, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(105.46226134140775, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.2836397897152844, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.1991817765466148, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.3919331151245494, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from __future__ import annotations
   4
   5  import math
   6  from dataclasses import dataclass
   7  from typing import Sequence
   8
   9  from cmaregen.linalg import eigh, eye, minus
  10  from cmaregen.parameters import StrategyParameters, strategy_parameters
  11  from cmaregen.recombination import new_mean
  12
  13
  14  @dataclass(frozen=True)
  15  class State:
  16      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  17
  18      The object is a value: it cannot be changed, and `tell` returns a new one.
  19
  20      Args:
  21          mean: The mean of the distribution, a ``tuple`` of N floats.
  22          sigma: The step size, a positive ``float``.
  23          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  24              floats. It is symmetric.
  25          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  26          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  27          evaluations: Number of points that were evaluated so far.
  28
  29      Examples:
  30          ```{python}
  31          from cmaregen.update import initial_state
  32
  33          state = initial_state([1.0, 2.0], 0.5)
  34          print(state.mean, state.sigma, state.covariance, state.evaluations)
  35          ```
  36      """
  37      mean: tuple[float, ...]
  38      sigma: float
  39      covariance: tuple[tuple[float, ...], ...]
  40      path_sigma: tuple[float, ...]
  41      path_c: tuple[float, ...]
  42      evaluations: int
  43
  44
  45  def initial_state(start: Sequence[float], sigma: float) -> State:
  46      """Return the state before the first step.
  47
  48      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  49      no point was evaluated.
  50
  51      Args:
  52          start: The first mean, a sequence of at least one number.
  53          sigma: The first step size, a positive number.
  54
  55      Returns:
  56          State: The initial state, with floats in every field but `evaluations`.
  57
  58      Raises:
  59          ValueError: If `start` is empty or `sigma` is not positive.
  60
  61      Examples:
  62          ```{python}
  63          from cmaregen.update import initial_state
  64
  65          print(initial_state([3, 4], 2).path_sigma)
  66          ```
  67      """
  68      if len(start) == 0:
  69          raise ValueError("the start has no coordinates")
  70      sigma = float(sigma)
  71      if not (sigma > 0):
  72          raise ValueError(f"the step size must be positive, got {sigma}")
  73
  74      dimension = len(start)
  75      return State(
  76          mean=tuple(float(value) for value in start),
  77          sigma=sigma,
  78          covariance=tuple(tuple(row) for row in eye(dimension)),
  79          path_sigma=(0.0,) * dimension,
  80          path_c=(0.0,) * dimension,
  81          evaluations=0,
  82      )
  83
  84
  85  def tell(
  86      state: State,
  87      solutions: Sequence[Sequence[float]],
  88      fitnesses: Sequence[float],
  89      parameters: StrategyParameters,
  90  ) -> State:
  91      """Return the state after one step: the points were sampled from `state` and evaluated.
  92
  93      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  94      old step size and ``C`` for the old covariance matrix, the new state is:
  95
  96      1. ``evaluations``: the old number plus ``p.popsize``.
  97      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  98      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
  99         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 100         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 101      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 102         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 103         path and the new number of evaluations.
 104      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 105         * y``.
 106      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 107         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 108         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 109         sum runs over the ``p.mu`` best solutions.
 110      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 111
 112      Args:
 113          state: The state from which the solutions were sampled.
 114          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 115          fitnesses: The value of the objective function for each point, in the same order.
 116          parameters: The strategy parameters for N coordinates.
 117
 118      Returns:
 119          State: The new state. `state` is not changed.
 120
 121      Raises:
 122          ValueError: If the number of solutions, the number of fitness values or the length
 123              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 124              the length of ``state.mean``.
 125
 126      Examples:
 127          ```{python}
 128          from cmaregen.parameters import strategy_parameters
 129          from cmaregen.update import initial_state, tell
 130
 131          parameters = strategy_parameters(2, popsize=4)
 132          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 133          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 134          print([round(value, 4) for value in state.mean], state.evaluations)
 135          ```
 136      """
 137      dimension = len(state.mean)
 138      if parameters.dimension != dimension:
 139          raise ValueError(
 140              f"the parameters are made for {parameters.dimension} coordinates, "
 141              f"but the state has {dimension}"
 142          )
 143
 144      popsize = parameters.popsize
 145      mu = parameters.mu
 146      if len(solutions) != popsize:
 147          raise ValueError(f"expected {popsize} solutions, got {len(solutions)}")
 148      if len(fitnesses) != popsize:
 149          raise ValueError(
 150              f"expected {popsize} fitness values, got {len(fitnesses)}"
 151          )
 152      for index, solution in enumerate(solutions):
 153          if len(solution) != dimension:
 154              raise ValueError(
 155                  f"solution {index} has {len(solution)} coordinates, "
 156                  f"expected {dimension}"
 157              )
 158
 159      # --- new mean and move of the mean ----------------------------------------
 160      new_mean_vec = [float(v) for v in new_mean(solutions, fitnesses, parameters)]
 161      y = [float(v) for v in minus(new_mean_vec, state.mean)]
 162
 163      sigma = state.sigma
 164      evaluations = state.evaluations + popsize
 165
 166      # --- eigenvalue decomposition of the old covariance matrix ------------------
 167      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 168      inv_sqrt_eigenvalues = [1.0 / math.sqrt(ev) for ev in eigenvalues]
 169
 170      # C**(-1/2) * y  ==  B * diag(1/sqrt(d)) * B^T * y
 171      bt_y = [sum(basis[i][k] * y[i] for i in range(dimension)) for k in range(dimension)]
 172      z = [
 173          sum(basis[i][k] * inv_sqrt_eigenvalues[k] * bt_y[k] for k in range(dimension))
 174          for i in range(dimension)
 175      ]
 176
 177      # --- evolution path of the step size --------------------------------------
 178      cs = parameters.cs
 179      factor_sigma = math.sqrt(cs * (2.0 - cs) * parameters.mueff) / sigma
 180      new_path_sigma = [
 181          (1.0 - cs) * state.path_sigma[i] + factor_sigma * z[i]
 182          for i in range(dimension)
 183      ]
 184
 185      # --- hsig ----------------------------------------------------------------
 186      sum_psq = sum(v * v for v in new_path_sigma)
 187      denominator = 1.0 - (1.0 - cs) ** (2.0 * evaluations / popsize)
 188      if denominator > 0:
 189          hsig_value = sum_psq / dimension / denominator < 2.0 + 4.0 / (dimension + 1.0)
 190      else:
 191          hsig_value = True
 192
 193      # --- evolution path of the covariance matrix --------------------------------
 194      cc = parameters.cc
 195      factor_c = math.sqrt(cc * (2.0 - cc) * parameters.mueff) / sigma
 196      if hsig_value:
 197          new_path_c = [
 198              (1.0 - cc) * state.path_c[i] + factor_c * y[i]
 199              for i in range(dimension)
 200          ]
 201      else:
 202          # BUNDLE-CONFLICT: the docstring formula always adds the rank-one term;
 203          # pycma's purecma omits it when hsig is 0, and the tests follow pycma.
 204          new_path_c = [(1.0 - cc) * v for v in state.path_c]
 205
 206      # --- covariance matrix update ------------------------------------------------
 207      c1a = parameters.c1 * (
 208          1.0 - (1.0 - int(hsig_value)) * cc * (2.0 - cc)
 209      )
 210      cmu = parameters.cmu
 211      weights = parameters.weights
 212
 213      # rank-mu term: sum_k w_k * d_k * d_k^T / sigma**2
 214      ranked_solutions = [list(s) for s in _ranked(solutions, fitnesses)]
 215      inv_sigma_sq = 1.0 / (sigma * sigma)
 216
 217      # Accumulate the raw outer products first and divide by sigma**2 once at the end.
 218      rank_mu_term = [[0.0] * dimension for _ in range(dimension)]
 219      for k in range(mu):
 220          w_k = weights[k]
 221          d_k = [float(v) for v in minus(ranked_solutions[k], new_mean_vec)]
 222          for i in range(dimension):
 223              di = d_k[i]
 224              row_i = rank_mu_term[i]
 225              if i == 0:
 226                  for j in range(dimension):
 227                      row_i[j] += w_k * di * d_k[j]
 228              else:
 229                  for j in range(i, dimension):
 230                      row_i[j] += w_k * di * d_k[j]
 231
 232      # Mirror the upper triangle into the lower one.
 233      if dimension > 1:
 234          for i in range(dimension):
 235              for j in range(i + 1, dimension):
 236                  rank_mu_term[j][i] = rank_mu_term[i][j]
 237
 238      # --- assemble new covariance matrix -----------------------------------------
 239      old_covariance = state.covariance
 240      coefficient_c = 1.0 - c1a - cmu
 241      new_covariance_list: list[list[float]] = []
 242      for i in range(dimension):
 243          row = [0.0] * dimension
 244          for j in range(dimension):
 245              val = coefficient_c * old_covariance[i][j]
 246              val += parameters.c1 * new_path_c[i] * new_path_c[j]
 247              val += cmu * rank_mu_term[i][j] * inv_sigma_sq
 248              row[j] = val
 249          new_covariance_list.append(row)
 250
 251      # --- step size update -----------------------------------------------------
 252      new_sigma = sigma * math.exp(
 253          min(1.0, cs / parameters.damps * (sum_psq / dimension - 1.0) / 2.0)
 254      )
 255
 256      return State(
 257          mean=tuple(new_mean_vec),
 258          sigma=new_sigma,
 259          covariance=tuple(tuple(row) for row in new_covariance_list),
 260          path_sigma=tuple(new_path_sigma),
 261          path_c=tuple(new_path_c),
 262          evaluations=evaluations,
 263      )
 264
 265
 266  def _ranked(
 267      solutions: Sequence[Sequence[float]], fitnesses: Sequence[float]
 268  ) -> list[list[float]]:
 269      """Return the solutions sorted by ascending fitness (minimisation).
 270
 271      Args:
 272          solutions: The points of one step.
 273          fitnesses: The objective value for each point, in the same order.
 274
 275      Returns:
 276          list: Solutions sorted best-first as lists.
 277      """
 278      paired = sorted(zip(fitnesses, solutions), key=lambda pair: pair[0])
 279      return [list(s) for _, s in paired]

## Run update-seed9-try1

Unit `update`.

### The records (bundle.md, with its line numbers)

  28  ## Intent
  29  
  30  ### UPD-1
  31  
  32  - scope: initial_state
  33  - invariant: `initial_state(start, sigma)` has the mean `start`, the step size `sigma`, the identity as covariance matrix, paths of zeros and 0 evaluations, with floats in tuples. An empty start and a step size that is not positive raise `ValueError`.
  34  - reason: Every run starts here. Lists in place of tuples would make the state changeable and unequal to the state after a step, and a step size of 0 would divide by zero in the first update.
  35  - evaluations: test_the_initial_state_is_the_identity_with_paths_of_zero, test_an_empty_start_or_a_step_size_that_is_not_positive_raises_value_error
  36  - decisions: argument-errors
  37  
  38  ### UPD-2
  39  
  40  - scope: State, tell
  41  - invariant: `tell` returns a new `State` and changes neither the old one nor the solutions. A state cannot be changed, and its vectors and the rows of its matrix are tuples.
  42  - reason: `fmin` keeps the best point and the state across steps. An update in place would make every kept state the newest one.
  43  - evaluations: test_a_state_cannot_be_changed_and_tell_returns_a_new_one
  44  - decisions: follows-purecma
  45  
  46  ### UPD-3
  47  
  48  - scope: tell
  49  - invariant: After a step the number of evaluations has grown by `popsize` and the mean is `new_mean` of the solutions.
  50  - reason: The correction of the first steps in the update reads the number of evaluations. A count of steps in its place changes the path of the covariance matrix in the first steps and nothing else.
  51  - evaluations: test_a_step_counts_the_evaluations_and_moves_the_mean_to_the_best_points
  52  - decisions: follows-purecma
  53  
  54  ### UPD-4
  55  
  56  - scope: tell
  57  - invariant: The first step from the identity follows the formulas of the docstring: both paths are the move of the mean times their factor, the step size changes by the exponential of the damped length of the path, and the covariance matrix is the sum of its three terms. A very long step sets `hsig` to 0: the path of the covariance matrix stays zero, the rank-one term is corrected, and the step size grows by the factor `e` at most.
  58  - reason: From the identity every term can be computed by hand, so a wrong factor is found in the term that has it. The case `hsig == 0` and the cap of the step size are two branches that an ordinary step does not reach.
  59  - evaluations: test_the_first_step_from_the_identity_follows_the_formulas, test_a_very_long_step_stalls_the_path_of_the_covariance_matrix
  60  - decisions: follows-purecma, floats-with-tolerance
  61  
  62  ### UPD-5
  63  
  64  - scope: tell
  65  - invariant: After four to six steps in 2, 3 and 5 dimensions from fixed points, every field of the state equals the state of purecma within 1e-9. The covariance matrix is symmetric and positive definite.
  66  - reason: From the second step on the covariance matrix is no identity, and the update needs its inverse root. A fault in that product, in the old mean of the rank-mu term or in the order of the updates shows only here.
  67  - evaluations: test_several_steps_reach_the_reference_state, test_the_covariance_matrix_stays_symmetric_and_positive_definite
  68  - decisions: follows-purecma, floats-with-tolerance
  69  
  70  ### UPD-6
  71  
  72  - scope: tell
  73  - invariant: Parameters for another dimension than that of the state raise `ValueError`, and so do solutions or fitness values whose number or length does not fit the parameters.
  74  - reason: The state and the parameters are made apart from each other. Parameters for fewer coordinates would update a part of the mean without an error.
  75  - evaluations: test_parameters_or_points_that_do_not_fit_the_state_raise_value_error
  76  - decisions: argument-errors
  77  
 116  ## Public contract (signatures and docstrings, no bodies)
 117  
 118  ```python
 119  """The state of a CMA-ES and its update from the points of one step."""
 120  
 121  
 122  @dataclass(frozen=True)
 123  class State:
 124      """What a CMA-ES knows between two steps: a normal distribution and two paths.
 125  
 126      The object is a value: it cannot be changed, and `tell` returns a new one.
 127  
 128      Args:
 129          mean: The mean of the distribution, a ``tuple`` of N floats.
 130          sigma: The step size, a positive ``float``.
 131          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
 132              floats. It is symmetric.
 133          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
 134          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
 135          evaluations: Number of points that were evaluated so far.
 136  
 137      Examples:
 138          ```{python}
 139          from cmaregen.update import initial_state
 140  
 141          state = initial_state([1.0, 2.0], 0.5)
 142          print(state.mean, state.sigma, state.covariance, state.evaluations)
 143          ```
 144      """
 145      mean: tuple[float, ...]
 146      sigma: float
 147      covariance: tuple[tuple[float, ...], ...]
 148      path_sigma: tuple[float, ...]
 149      path_c: tuple[float, ...]
 150      evaluations: int
 151  
 152  
 153  def initial_state(start: Sequence[float], sigma: float) -> State:
 154      """Return the state before the first step.
 155  
 156      The mean is `start`, the covariance matrix is the identity, both paths are zero and
 157      no point was evaluated.
 158  
 159      Args:
 160          start: The first mean, a sequence of at least one number.
 161          sigma: The first step size, a positive number.
 162  
 163      Returns:
 164          State: The initial state, with floats in every field but `evaluations`.
 165  
 166      Raises:
 167          ValueError: If `start` is empty or `sigma` is not positive.
 168  
 169      Examples:
 170          ```{python}
 171          from cmaregen.update import initial_state
 172  
 173          print(initial_state([3, 4], 2).path_sigma)
 174          ```
 175      """
 176      ...
 177  
 178  
 179  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
 180      """Return the state after one step: the points were sampled from `state` and evaluated.
 181  
 182      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
 183      old step size and ``C`` for the old covariance matrix, the new state is:
 184  
 185      1. ``evaluations``: the old number plus ``p.popsize``.
 186      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
 187      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 188         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
 189         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
 190      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
 191         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
 192         path and the new number of evaluations.
 193      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 194         * y``.
 195      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
 196         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
 197         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
 198         sum runs over the ``p.mu`` best solutions.
 199      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 200  
 201      Args:
 202          state: The state from which the solutions were sampled.
 203          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 204          fitnesses: The value of the objective function for each point, in the same order.
 205          parameters: The strategy parameters for N coordinates.
 206  
 207      Returns:
 208          State: The new state. `state` is not changed.
 209  
 210      Raises:
 211          ValueError: If the number of solutions, the number of fitness values or the length
 212              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 213              the length of ``state.mean``.
 214  
 215      Examples:
 216          ```{python}
 217          from cmaregen.parameters import strategy_parameters
 218          from cmaregen.update import initial_state, tell
 219  
 220          parameters = strategy_parameters(2, popsize=4)
 221          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 222          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 223          print([round(value, 4) for value in state.mean], state.evaluations)
 224          ```
 225      """
 226      ...
 227  ```
 228  

### What fails

FAILED tests/test_regen_eval_update.py::test_the_first_step_from_the_identity_follows_the_formulas: tests/test_regen_eval_update.py:218: where False = close(1.3615392396729167, 1.4044501253750925)
FAILED tests/test_regen_eval_update.py::test_a_very_long_step_stalls_the_path_of_the_covariance_matrix: tests/test_regen_eval_update.py:236: where False = close(105.46226134140775, 534.5711183631663)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[2]: tests/test_regen_eval_update.py:243: where False = close(0.26716091976883405, 0.2742243786821375)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[3]: tests/test_regen_eval_update.py:243: where False = close(0.1953368061500192, 0.1962437823642613)
FAILED tests/test_regen_eval_update.py::test_several_steps_reach_the_reference_state[5]: tests/test_regen_eval_update.py:243: where False = close(0.3767036664043058, 0.38079050383685314)

### The tests that fail

tests/test_regen_eval_update.py
 194  def test_the_first_step_from_the_identity_follows_the_formulas():
 195      p, state = first_step()
 196      w0, w1 = p.weights
 197      y = (w0, w1)
 198      csn = (p.cs * (2 - p.cs) * p.mueff) ** 0.5 / 0.5
 199      ccn = (p.cc * (2 - p.cc) * p.mueff) ** 0.5 / 0.5
 200      square = sum((csn * value) ** 2 for value in y)
 201      assert square / 2 / (1 - (1 - p.cs) ** 2) < 2 + 4 / 3
 202      for i in range(2):
 203          assert close(state.path_sigma[i], csn * y[i])
 204          assert close(state.path_c[i], ccn * y[i])
 205      assert close(
 206          state.sigma, 0.5 * e ** min(1.0, p.cs / p.damps * (square / 2 - 1) / 2)
 207      )
 208      steps = ((1.0, 0.0), (0.0, 1.0))
 209      for i in range(2):
 210          for j in range(2):
 211              expected = (1 - p.c1 - p.cmu) * (1.0 if i == j else 0.0)
 212              expected += p.c1 * ccn * y[i] * ccn * y[j]
 213              expected += (
 214                  p.cmu
 215                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 216                  / 0.25
 217              )
 218              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 221  def test_a_very_long_step_stalls_the_path_of_the_covariance_matrix():
 222      p, state = first_step(far=100.0)
 223      w0, w1 = p.weights
 224      assert state.path_c == (0.0, 0.0)
 225      assert close(state.sigma, 0.5 * e)
 226      c1a = p.c1 * (1 - p.cc * (2 - p.cc))
 227      steps = ((100.0, 0.0), (0.0, 100.0))
 228      for i in range(2):
 229          for j in range(2):
 230              expected = (1 - c1a - p.cmu) * (1.0 if i == j else 0.0)
 231              expected += (
 232                  p.cmu
 233                  * (w0 * steps[0][i] * steps[0][j] + w1 * steps[1][i] * steps[1][j])
 234                  / 0.25
 235              )
 236              assert close(state.covariance[i][j], expected)

tests/test_regen_eval_update.py
 239  @pytest.mark.parametrize("dimension", [2, 3, 5])
 240  def test_several_steps_reach_the_reference_state(dimension):
 241      state, reference = run(dimension)
 242      assert state.evaluations == reference["evaluations"]
 243      assert close(state.sigma, reference["sigma"])
 244      for name in ("mean", "path_sigma", "path_c"):
 245          for value, expected in zip(getattr(state, name), reference[name], strict=True):
 246              assert close(value, expected)
 247      for row, expected_row in zip(
 248          state.covariance, reference["covariance"], strict=True
 249      ):
 250          for value, expected in zip(row, expected_row, strict=True):
 251              assert close(value, expected)

### The module that the run wrote (with its line numbers)

   1  """The state of a CMA-ES and its update from the points of one step."""
   2
   3  from __future__ import annotations
   4
   5  import math
   6  from dataclasses import dataclass
   7  from typing import Sequence
   8
   9  from cmaregen.linalg import dot, eigh, eye, minus
  10  from cmaregen.parameters import StrategyParameters, strategy_parameters
  11  from cmaregen.recombination import new_mean
  12
  13
  14  @dataclass(frozen=True)
  15  class State:
  16      """What a CMA-ES knows between two steps: a normal distribution and two paths.
  17
  18      The object is a value: it cannot be changed, and `tell` returns a new one.
  19
  20      Args:
  21          mean: The mean of the distribution, a ``tuple`` of N floats.
  22          sigma: The step size, a positive ``float``.
  23          covariance: The covariance matrix C, a ``tuple`` of N rows that are tuples of N
  24              floats. It is symmetric.
  25          path_sigma: The evolution path of the step size, a ``tuple`` of N floats.
  26          path_c: The evolution path of the covariance matrix, a ``tuple`` of N floats.
  27          evaluations: Number of points that were evaluated so far.
  28
  29      Examples:
  30          ```{python}
  31          from cmaregen.update import initial_state
  32
  33          state = initial_state([1.0, 2.0], 0.5)
  34          print(state.mean, state.sigma, state.covariance, state.evaluations)
  35          ```
  36      """
  37
  38      mean: tuple[float, ...]
  39      sigma: float
  40      covariance: tuple[tuple[float, ...], ...]
  41      path_sigma: tuple[float, ...]
  42      path_c: tuple[float, ...]
  43      evaluations: int
  44
  45
  46  def initial_state(start: Sequence[float], sigma: float) -> State:
  47      """Return the state before the first step.
  48
  49      The mean is `start`, the covariance matrix is the identity, both paths are zero and
  50      no point was evaluated.
  51
  52      Args:
  53          start: The first mean, a sequence of at least one number.
  54          sigma: The first step size, a positive number.
  55
  56      Returns:
  57          State: The initial state, with floats in every field but `evaluations`.
  58
  59      Raises:
  60          ValueError: If `start` is empty or `sigma` is not positive.
  61
  62      Examples:
  63          ```{python}
  64          from cmaregen.update import initial_state
  65
  66          print(initial_state([3, 4], 2).path_sigma)
  67          ```
  68      """
  69      if len(start) == 0:
  70          raise ValueError("start has no coordinates")
  71      if not sigma > 0:
  72          raise ValueError(f"sigma must be positive, got {sigma}")
  73      dimension = len(start)
  74      mean = tuple(float(value) for value in start)
  75      covariance = tuple(tuple(row) for row in eye(dimension))
  76      paths = tuple(0.0 for _ in range(dimension))
  77      return State(mean=mean, sigma=float(sigma), covariance=covariance, path_sigma=paths, path_c=paths, evaluations=0)
  78
  79
  80  def tell(state: State, solutions: Sequence[Sequence[float]], fitnesses: Sequence[float], parameters: StrategyParameters) -> State:
  81      """Return the state after one step: the points were sampled from `state` and evaluated.
  82
  83      With N for the dimension, ``p`` for `parameters`, ``m`` for the old mean, ``s`` for the
  84      old step size and ``C`` for the old covariance matrix, the new state is:
  85
  86      1. ``evaluations``: the old number plus ``p.popsize``.
  87      2. ``mean``: ``new_mean(solutions, fitnesses, p)``. Let ``y = mean - m``.
  88      3. ``path_sigma``: ``(1 - p.cs) * path_sigma + sqrt(p.cs * (2 - p.cs) * p.mueff) / s
  89         * z``, where ``z`` is ``C**(-1/2) * y``. With the eigenvalues ``d`` and the basis
  90         ``B`` of ``C``, ``C**(-1/2)`` is ``B * diag(1 / sqrt(d)) * B^T``.
  91      4. ``hsig`` is 1 if ``sum(path_sigma**2) / N / (1 - (1 - p.cs)**(2 * evaluations /
  92         p.popsize))`` is smaller than ``2 + 4 / (N + 1)``, and else 0; it uses the new
  93         path and the new number of evaluations.
  94      5. ``path_c``: ``(1 - p.cc) * path_c + hsig * sqrt(p.cc * (2 - p.cc) * p.mueff) / s
  95         * y``.
  96      6. ``covariance``: ``(1 - c1a - p.cmu) * C + p.c1 * path_c * path_c^T + p.cmu *
  97         sum(p.weights[k] * d_k * d_k^T) / s**2``, where ``c1a = p.c1 * (1 - (1 - hsig) *
  98         p.cc * (2 - p.cc))``, ``d_k`` is the solution of rank ``k`` minus ``m``, and the
  99         sum runs over the ``p.mu`` best solutions.
 100      7. ``sigma``: ``s * exp(min(1, p.cs / p.damps * (sum(path_sigma**2) / N - 1) / 2))``.
 101
 102      Args:
 103          state: The state from which the solutions were sampled.
 104          solutions: The points of the step, ``p.popsize`` sequences of N numbers.
 105          fitnesses: The value of the objective function for each point, in the same order.
 106          parameters: The strategy parameters for N coordinates.
 107
 108      Returns:
 109          State: The new state. `state` is not changed.
 110
 111      Raises:
 112          ValueError: If the number of solutions, the number of fitness values or the length
 113              of a solution does not fit `parameters`, or if ``parameters.dimension`` is not
 114              the length of ``state.mean``.
 115
 116      Examples:
 117          ```{python}
 118          from cmaregen.parameters import strategy_parameters
 119          from cmaregen.update import initial_state, tell
 120
 121          parameters = strategy_parameters(2, popsize=4)
 122          points = [[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]]
 123          state = tell(initial_state([0, 0], 1), points, [1.0, 2.0, 3.0, 4.0], parameters)
 124          print([round(value, 4) for value in state.mean], state.evaluations)
 125          ```
 126      """
 127      n = len(state.mean)
 128
 129      if parameters.dimension != n:
 130          raise ValueError(
 131              f"parameters dimension {parameters.dimension} does not match state mean length {n}"
 132          )
 133      if len(solutions) != parameters.popsize:
 134          raise ValueError(
 135              f"expected {parameters.popsize} solutions, got {len(solutions)}"
 136          )
 137      if len(fitnesses) != parameters.popsize:
 138          raise ValueError(
 139              f"expected {parameters.popsize} fitness values, got {len(fitnesses)}"
 140          )
 141      for i, sol in enumerate(solutions):
 142          if len(sol) != n:
 143              raise ValueError(
 144                  f"solution {i} has length {len(sol)}, expected {n}"
 145              )
 146
 147      p = parameters
 148      s = state.sigma
 149
 150      # Step 2: new mean from the mu best solutions.
 151      mean_list = new_mean(solutions, fitnesses, p)
 152      y = minus(mean_list, list(state.mean))
 153
 154      # Steps 3-4: evolution path of step size and hsig flag.
 155      eigenvalues, basis = eigh([list(row) for row in state.covariance])
 156
 157      # C**(-1/2) * y = B * diag(1/sqrt(d)) * B^T * y
 158      bt_y = dot(basis, y, transpose=True)
 159      zy = [sum(basis[i][k] / math.sqrt(eigenvalues[k]) * bt_y[k] for k in range(n)) for i in range(n)]
 160
 161      cs_factor = math.sqrt(p.cs * (2 - p.cs) * p.mueff) / s
 162      path_sigma_list = [
 163          (1 - p.cs) * state.path_sigma[i] + cs_factor * zy[i]
 164          for i in range(n)
 165      ]
 166
 167      evaluations = state.evaluations + p.popsize
 168      psq_sum = sum(v * v for v in path_sigma_list)
 169      denominator = 1 - (1 - p.cs) ** (2 * evaluations / p.popsize)
 170      hsig = 1 if (psq_sum / n / denominator < 2 + 4 / (n + 1)) else 0
 171
 172      # Step 5: evolution path of covariance matrix.
 173      cc_factor = math.sqrt(p.cc * (2 - p.cc) * p.mueff) / s
 174      path_c_list = [
 175          (1 - p.cc) * state.path_c[i] + hsig * cc_factor * y[i]
 176          for i in range(n)
 177      ]
 178
 179      # Step 6: covariance matrix update.
 180      c1a = p.c1 * (1 - (1 - hsig) * p.cc * (2 - p.cc))
 181      old_cov = state.covariance
 182
 183      new_cov_rows = [list(row) for row in old_cov]
 184      for i in range(n):
 185          for j in range(n):
 186              new_cov_rows[i][j] *= 1 - c1a - p.cmu
 187
 188      for i in range(n):
 189          for j in range(n):
 190              new_cov_rows[i][j] += p.c1 * path_c_list[i] * path_c_list[j]
 191
 192      ranked_solutions = [list(solutions[k]) for k in range(p.mu)]
 193      for i in range(n):
 194          for j in range(n):
 195              total = 0.0
 196              for k in range(p.mu):
 197                  di = float(ranked_solutions[k][i]) - mean_list[i]
 198                  dj = float(ranked_solutions[k][j]) - mean_list[j]
 199                  total += p.weights[k] * di * dj
 200              new_cov_rows[i][j] += p.cmu * total / (s * s)
 201
 202      # Step 7: step size adaptation.
 203      sigma = s * math.exp(min(1.0, p.cs / p.damps * (psq_sum / n - 1) / 2))
 204
 205      return State(
 206          mean=tuple(mean_list),
 207          sigma=sigma,
 208          covariance=tuple(tuple(row) for row in new_cov_rows),
 209          path_sigma=tuple(path_sigma_list),
 210          path_c=tuple(path_c_list),
 211          evaluations=evaluations,
 212      )
