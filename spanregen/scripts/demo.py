"""Print two sets of integers and their union, intersection and difference."""

from spanregen import difference, intersection, parse, render, union

a = parse("1..6, 10..12")
b = parse("0..2, 5..9, 20")

print(f"a            {render(a)}")
print(f"b            {render(b)}")
print(f"union        {render(union(a, b))}")
print(f"intersection {render(intersection(a, b))}")
print(f"difference   {render(difference(a, b))}")
