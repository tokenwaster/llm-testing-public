"""Extra sanity checks beyond the graded suite."""
from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

# leap year rules
for y, exp in [(1600, True), (2000, True), (2400, True),
               (1700, False), (1800, False), (1900, False),
               (2100, False), (2200, False), (2300, False),
               (2024, True), (2023, False), (1996, True), (1999, False)]:
    assert is_leap_year(y) is exp, (y, is_leap_year(y), exp)

# days_in_month across all months, leap and non-leap
for y in (1900, 2023, 2024, 2000):
    for m in range(1, 13):
        days_in_month(y, m)
assert days_in_month(2000, 2) == 29
assert days_in_month(1900, 2) == 28
assert days_in_month(2024, 2) == 29
assert days_in_month(2023, 2) == 28
for bad in (0, 13, -1):
    try:
        days_in_month(2023, bad)
    except ValueError:
        pass
    else:
        raise AssertionError(f"no ValueError for month {bad}")

# median
assert median([]) if False else True
try:
    median([])
except ValueError:
    pass
else:
    raise AssertionError("median([]) should raise")
assert median([1, 2, 3, 4]) == 2.5
assert median([5, 1]) == 3
assert median([10, 2, 8, 4]) == 6
assert median([3, 1, 2]) == 2
assert median([9, 1, 5, 3, 7]) == 5
assert median([7]) == 7
assert isinstance(median([1, 2, 3, 4]), float)
# median does not mutate input
d = [3, 1, 2]
median(d)
assert d == [3, 1, 2], d

# mean
assert mean([1, 2, 3]) == 2
assert mean([1.5, 2.5]) == 2.0
assert isinstance(mean([1.5, 2.5]), float)
try:
    mean([])
except ValueError:
    pass
else:
    raise AssertionError("mean([]) should raise")

# mode_of
assert mode_of([1, 2, 2, 3]) == 2
assert mode_of([3, 1, 3, 1]) == 3
assert mode_of([7]) == 7
assert mode_of(["a", "b", "b"]) == "b"
try:
    mode_of([])
except ValueError:
    pass
else:
    raise AssertionError("mode_of([]) should raise")

# title_case
assert title_case("hello world") == "Hello World"
assert title_case("HELLO") == "Hello"
assert title_case("it's a dog's life") == "It's A Dog's Life"
assert title_case("o'neill's") == "O'neill's"
assert title_case("") == ""
assert title_case("a b c") == "A B C"
assert title_case("foo-bar baz") == "Foo-Bar Baz"
assert title_case("mcdonald's") == "Mcdonald's"

# snake_case
assert snake_case("CamelCaseString") == "camel_case_string"
assert snake_case("already_snake") == "already_snake"
assert snake_case("with space") == "with_space"
assert snake_case("lower") == "lower"
assert snake_case("A") == "a"

# truncate
assert truncate("short", 10) == "short"
assert truncate("abcdefgh", 5) == "abcd…"
assert len(truncate("abcdefgh", 5)) == 5
assert truncate("abcdefgh", 8) == "abcdefgh"
assert truncate("abcdefgh", 1) == "…"

print("ALL EXTRA CHECKS PASSED")
