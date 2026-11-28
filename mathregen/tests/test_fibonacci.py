"""Unit tests of mathregen.fibonacci: quick checks that travel with the implementation."""

from mathregen.fibonacci import fibonacci


def test_the_first_ten_values():
    assert [fibonacci(n) for n in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


def test_the_package_exports_the_function():
    import mathregen

    assert mathregen.fibonacci is fibonacci
