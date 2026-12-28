import sys
sys.path.insert(0, '.')
from toolkit import days_in_month, is_leap_year, mean, median, mode_of, snake_case, title_case, truncate

# Test leap year
assert is_leap_year(2000) is True
assert is_leap_year(1900) is False
assert is_leap_year(2100) is False
assert days_in_month(1900, 2) == 28

# Median
assert median([1, 2, 3, 4]) == 2.5
assert median([5, 1]) == 3
assert median([10, 2, 8, 4]) == 6
assert median([3, 1, 2]) == 2
assert median([9, 1, 5, 3, 7]) == 5
assert median([7]) == 7

# Title case
assert title_case("it's a dog's life") == "It's A Dog's Life"
assert title_case("o'neill's") == "O'neill's"
assert title_case("hello world") == "Hello World"
assert title_case("HELLO") == "Hello"

# Snake case
assert snake_case("CamelCaseString") == "camel_case_string"
assert snake_case("already_snake") == "already_snake"
assert snake_case("with space") == "with_space"

# Truncate
assert truncate("short", 10) == "short"
assert truncate("abcdefgh", 5) == "abcd…"
assert len(truncate("abcdefgh", 5)) == 5

# Days in month
assert days_in_month(2023, 1) == 31
assert days_in_month(2024, 2) == 29
assert days_in_month(2023, 2) == 28
assert days_in_month(2023, 4) == 30
try:
    days_in_month(2023, 13)
    assert False, "should raise"
except ValueError:
    pass

# Mean
assert mean([1, 2, 3]) == 2
assert mean([1.5, 2.5]) == 2.0
try:
    mean([])
    assert False, "should raise"
except ValueError:
    pass

# Mode
assert mode_of([1, 2, 2, 3]) == 2
assert mode_of([3, 1, 3, 1]) == 3
try:
    mode_of([])
    assert False, "should raise"
except ValueError:
    pass

print("All assertions passed!")
