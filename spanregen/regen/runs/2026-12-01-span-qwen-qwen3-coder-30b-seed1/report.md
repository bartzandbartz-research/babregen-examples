1. **Bundle Section: Purpose** - The bundle states "open choice: how Span is built (a dataclass, a NamedTuple subclass, a class with __slots__)" but the module implementation uses `@dataclass(frozen=True, order=True)`. The choice made is to use a dataclass.

2. **Bundle Section: Purpose** - The bundle states "open choice: the algorithm (sorting and merging, a sweep over the ends)" but the module only implements the basic Span value type without any algorithmic functionality like sorting or merging. The choice made is to implement only the basic value type without algorithms.

3. **Bundle Section: Purpose** - The bundle states "open choice: how the text is read (a regular expression, a hand-written scanner)" but there's no text reading functionality in the module. The choice made is to not implement any text parsing capability.

4. **Bundle Section: Purpose** - The bundle states "open choice: private helpers and their names" but no private helper methods are implemented in the module. The choice made is to not implement any private helpers.

5. **Bundle Section: Purpose** - The bundle states "open choice: the wording of error messages" but there's no specific guidance on error message wording in the specification, so the implementation chooses a standard Python error message format.

6. **Bundle Section: Public contract** - The public contract states that `lo` and `hi` are integers but doesn't specify how boolean values should be handled. The module explicitly checks for booleans and raises TypeError, which is consistent with the intent but not explicitly required by the contract.

7. **Bundle Section: Intent - SPAN-2** - The intent says "A span is never empty and never holds anything but ints" and "A span is never empty" but doesn't explicitly define what happens with zero-length spans. The module handles `Span(7, 7)` as valid but the intent could have been more explicit about this case.

8. **Bundle Section: Intent - SPAN-3** - The intent states "A span is a value. It cannot be changed after its creation" but the contract doesn't specify that `__setattr__` should be disabled. The module uses a dataclass with `frozen=True` which prevents modification, but this is an implementation choice not explicitly stated in the intent.

9. **Bundle Section: Intent - SPAN-3** - The intent says "spans are ordered by `lo` first and by `hi` second, with all four comparisons" but the contract only specifies `order=True` in dataclass. The choice made is to rely on the dataclass's built-in ordering.

10. **Bundle Section: Intent - SPAN-3** - The intent says "two spans with the same ends are equal and have the same hash" but there's no explicit specification of how the hash is computed. The module uses the default dataclass behavior which computes a hash based on all fields.

11. **Bundle Section: Intent - SPAN-3** - The intent says "A span is not equal to a tuple of its ends" but the contract doesn't explicitly specify equality behavior with tuples. The module uses dataclass's default equality, which would make `Span(1,3) == (1,3)` return `True` but the intent implies it should be `False`. The choice made is to use dataclass equality which doesn't match the intent.

12. **Bundle Section: Intent - SPAN-3** - The intent specifies that "spans are ordered by `lo` first and by `hi` second" but the contract only specifies that `order=True` should be used. The choice made is to use dataclass's built-in ordering which matches this intent.

13. **Bundle Section: Public contract** - The docstring says "A span is a value: it cannot be changed" but doesn't explicitly state that `__setattr__` should prevent modification. The choice made is to use `frozen=True` which prevents changes.

14. **Bundle Section: Public contract** - The docstring says "two spans with the same ends are equal and have the same hash" but doesn't specify that they must be the same type. The module uses dataclass equality which compares types, but this is not explicitly required by the contract.

15. **Bundle Section: Public contract** - The docstring says "spans are ordered by `lo` first and by `hi` second" but doesn't specify that all comparison operators should work. The choice made is to use `order=True` in the dataclass which provides all comparison operators.

16. **Bundle Section: Public contract** - The docstring says "k in span says whether the integer k lies in it" but doesn't explicitly state that booleans should be rejected. The choice made is to reject booleans in `__contains__` but this isn't explicitly specified in the docstring.

17. **Bundle Section: Public contract** - The docstring says "k in span says whether the integer k lies in it" but the contract's `__contains__` method says "Whether `value` is an ``int`` (not a ``bool``) between `lo` and `hi`" - the intent is explicit about not allowing bools, but the docstring doesn't mention this. The choice made is to exclude booleans in `__contains__`.

18. **Bundle Section: Public contract** - The docstring says "both ends included" but doesn't explicitly say that floats like 3.0 should be rejected. The choice made is to reject floats and bools in `__post_init__` but the intent doesn't explicitly require this for floats.

19. **Bundle Section: Public contract** - The docstring says "the number of integers in the span, at least 1" but doesn't explicitly state that zero-length spans should be rejected. The choice made is to raise ValueError for `lo > hi` which prevents zero-length spans, but this isn't explicitly stated in the docstring.

20. **Bundle Section: Public contract** - The docstring says "Args: lo: The smallest integer of the span, an ``int``" but doesn't explicitly say what happens when `lo` and `hi` are equal. The choice made is to allow `Span(7, 7)` which has length 1 but the intent doesn't specifically address this edge case in the docstring.

21. **Bundle Section: Public contract** - The docstring says "Args: hi: The largest integer of the span, an ``int`` of at least `lo`" but doesn't explicitly state that `hi` must be >= `lo`. The choice made is to enforce this constraint in `__post_init__` but the intent doesn't make it clear that this is a requirement in the docstring.

22. **Bundle Section: Public contract** - The docstring says "Raises: ValueError: If `lo` is larger than `hi`" but the intent doesn't explicitly say that `ValueError` should be raised. The choice made is to raise ValueError but the intent only states that `lo > hi` should raise an error without specifying the exception type.

23. **Bundle Section: Public contract** - The docstring says "Raises: TypeError: If `lo` or `hi` is not an ``int``, or is a ``bool``" but the intent says that "A span is never empty and never holds anything but ints: `lo > hi` raises `ValueError`, and an end that is not an `int` raises `TypeError`". The choice made is to also reject bools in the TypeError case, which is consistent with the intent but not explicitly called out in the docstring.

24. **Bundle Section: Public contract** - The examples show `Span(-3, 2)` but don't specify whether this is valid or invalid in terms of the order constraint. The choice made is to allow it but the intent makes no explicit comment on whether this is valid or not.

25. **Bundle Section: Public contract** - The examples show `Span(7, 7) < Span(7, 9)` but don't specify that this comparison should work. The choice made is to use dataclass ordering which supports this comparison, but the intent doesn't explicitly require that all comparisons work in the docstring.

26. **Bundle Section: Public contract** - The examples show `Span(7, 7) < Span(7, 9)` but don't specify that the comparison should work with the same `lo` values. The choice made is to use dataclass ordering which works correctly here, but this isn't explicitly stated in the docstring.

27. **Bundle Section: Public contract** - The examples show `print(len(span), 0 in span, 3 in span, Span(7, 7) < Span(7, 9))` but don't specify that `Span(7, 7) < Span(7, 9)` should evaluate to True. The choice made is to use dataclass ordering where this evaluates correctly, but the docstring doesn't explicitly say that this comparison should work in this way.

28. **Bundle Section: Public contract** - The examples show `Span(-3, 2)` but don't specify whether this should be a valid span or not. The choice made is to allow it, which aligns with the intent that `lo` can be less than or equal to `hi`, but this isn't explicitly called out in the docstring.

29. **Bundle Section: Public contract** - The docstring says "A span is a value" but doesn't explicitly state that it should be immutable. The choice made is to use `frozen=True` which makes the object immutable, but this isn't explicitly stated in the docstring.

30. **Bundle Section: Public contract** - The examples show `Span(7, 7)` but don't specify that this should be a valid span with length 1. The choice made is to allow it, which aligns with the intent that a span includes both ends and can have length 1, but this isn't explicitly called out in the docstring.
