import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Minimal test runner (no pytest dependency)
import traceback

from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

def assert_eq(actual, expected):
    if actual != expected:
        raise AssertionError(f"{actual!r} != {expected!r}")

def assert_raises(exc_type, fn):
    try:
        fn()
    except exc_type:
        return
    raise AssertionError("Expected exception not raised")

passed = 0
failed = 0

def test_leap_century_rule():
    assert_eq(is_leap_year(2000), True)
    assert_eq(is_leap_year(1900), False)
    assert_eq(is_leap_year(2100), False)
    assert_eq(days_in_month(1900, 2), 28)

def test_median_even_length():
    assert_eq(median([1, 2, 3, 4]), 2.5)
    assert_eq(median([5, 1]), 3)
    assert_eq(median([10, 2, 8, 4]), 6)

def test_title_case_apostrophes():
    assert_eq(title_case("it's a dog's life"), "It's A Dog's Life")
    assert_eq(title_case("o'neill's"), "O'neill's")

def test_leap_simple():
    assert_eq(is_leap_year(2024), True)
    assert_eq(is_leap_year(2023), False)

def test_days_in_month_basic():
    assert_eq(days_in_month(2023, 1), 31)
    assert_eq(days_in_month(2024, 2), 29)
    assert_eq(days_in_month(2023, 2), 28)
    assert_eq(days_in_month(2023, 4), 30)

def test_days_bad_month():
    assert_raises(ValueError, lambda: days_in_month(2023, 13))

def test_mean():
    assert_eq(mean([1, 2, 3]), 2)
    assert_eq(mean([1.5, 2.5]), 2.0)
    assert_raises(ValueError, lambda: mean([]))

def test_median_odd_length():
    assert_eq(median([3, 1, 2]), 2)
    assert_eq(median([9, 1, 5, 3, 7]), 5)

def test_median_single():
    assert_eq(median([7]), 7)

def test_mode_basic():
    assert_eq(mode_of([1, 2, 2, 3]), 2)

def test_mode_tie_first_appearance():
    assert_eq(mode_of([3, 1, 3, 1]), 3)

def test_mode_empty_raises():
    assert_raises(ValueError, lambda: mode_of([]))

def test_title_basic():
    assert_eq(title_case("hello world"), "Hello World")
    assert_eq(title_case("HELLO"), "Hello")

def test_snake_case():
    assert_eq(snake_case("CamelCaseString"), "camel_case_string")
    assert_eq(snake_case("already_snake"), "already_snake")
    assert_eq(snake_case("with space"), "with_space")

def test_truncate():
    assert_eq(truncate("short", 10), "short")
    assert_eq(truncate("abcdefgh", 5), "abcd…")
    assert_eq(len(truncate("abcdefgh", 5)), 5)

tests = [
    test_leap_century_rule,
    test_median_even_length,
    test_title_case_apostrophes,
    test_leap_simple,
    test_days_in_month_basic,
    test_days_bad_month,
    test_mean,
    test_median_odd_length,
    test_median_single,
    test_mode_basic,
    test_mode_tie_first_appearance,
    test_mode_empty_raises,
    test_title_basic,
    test_snake_case,
    test_truncate,
]

for t in tests:
    try:
        t()
        passed += 1
        print(f"PASS  {t.__name__}")
    except Exception as e:
        failed += 1
        print(f"FAIL  {t.__name__}: {e}")
        traceback.print_exc()

print(f"\n{passed}/{passed+failed} passed")
sys.exit(0 if failed == 0 else 1)
