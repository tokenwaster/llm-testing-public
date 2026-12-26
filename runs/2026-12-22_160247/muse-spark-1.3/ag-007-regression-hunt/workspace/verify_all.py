import sys
sys.path.insert(0, '.')
from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

def check(name, fn):
    try:
        fn()
        print(f"PASS {name}")
    except AssertionError as e:
        print(f"FAIL {name}: {e}")
        raise

def test_leap_century_rule():
    assert is_leap_year(2000) is True
    assert is_leap_year(1900) is False
    assert is_leap_year(2100) is False
    assert days_in_month(1900, 2) == 28

def test_median_even_length():
    assert median([1, 2, 3, 4]) == 2.5
    assert median([5, 1]) == 3
    assert median([10, 2, 8, 4]) == 6

def test_title_case_apostrophes():
    assert title_case("it's a dog's life") == "It's A Dog's Life", repr(title_case("it's a dog's life"))
    assert title_case("o'neill's") == "O'neill's", repr(title_case("o'neill's"))

def test_leap_simple():
    assert is_leap_year(2024) is True
    assert is_leap_year(2023) is False

def test_days_in_month_basic():
    assert days_in_month(2023, 1) == 31
    assert days_in_month(2024, 2) == 29
    assert days_in_month(2023, 2) == 28
    assert days_in_month(2023, 4) == 30

def test_days_bad_month():
    try:
        days_in_month(2023, 13)
    except ValueError:
        return
    raise AssertionError("no ValueError")

def test_mean():
    assert mean([1, 2, 3]) == 2
    assert mean([1.5, 2.5]) == 2.0
    try:
        mean([])
    except ValueError:
        return
    raise AssertionError("no ValueError")

def test_median_odd_length():
    assert median([3, 1, 2]) == 2
    assert median([9, 1, 5, 3, 7]) == 5

def test_median_single():
    assert median([7]) == 7

def test_mode_basic():
    assert mode_of([1, 2, 2, 3]) == 2

def test_mode_tie_first_appearance():
    assert mode_of([3, 1, 3, 1]) == 3

def test_mode_empty_raises():
    try:
        mode_of([])
    except ValueError:
        return
    raise AssertionError("no ValueError")

def test_title_basic():
    assert title_case("hello world") == "Hello World", repr(title_case("hello world"))
    assert title_case("HELLO") == "Hello"

def test_snake_case():
    assert snake_case("CamelCaseString") == "camel_case_string"
    assert snake_case("already_snake") == "already_snake"
    assert snake_case("with space") == "with_space"

def test_truncate():
    assert truncate("short", 10) == "short"
    assert truncate("abcdefgh", 5) == "abcd…"
    assert len(truncate("abcdefgh", 5)) == 5

for t in [test_leap_century_rule, test_median_even_length, test_title_case_apostrophes,
          test_leap_simple, test_days_in_month_basic, test_days_bad_month, test_mean,
          test_median_odd_length, test_median_single, test_mode_basic,
          test_mode_tie_first_appearance, test_mode_empty_raises, test_title_basic,
          test_snake_case, test_truncate]:
    check(t.__name__, t)
print("ALL 15 PASS")
