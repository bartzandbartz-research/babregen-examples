"""Minimise the Rosenbrock function in four dimensions and print the result."""

from cmaregen import fmin, rosenbrock

result = fmin(rosenbrock, [0.0, 0.0, 0.0, 0.0], 0.5, seed=1)
print("best point: ", [round(value, 6) for value in result.x])
print("best value: ", f"{result.f:.3e}")
print("evaluations:", result.evaluations, "in", result.iterations, "steps")
print("stopped by: ", result.stop)
