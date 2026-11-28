"""Print the first Fibonacci numbers and the first primes side by side."""

from mathregen import fibonacci, nth_prime

print(" n  fibonacci(n)  nth_prime(n)")
for n in range(1, 11):
    print(f"{n:2d}  {fibonacci(n):12d}  {nth_prime(n):12d}")
