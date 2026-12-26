import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    raise AssertionError("expected ValueError")

checks = {
    "test_leap_century_rule": [
        (is_leap_year(2000) is True),
        (is_leap_year(1900) is False),
        (is_leap_year(2100) is False),
        (days_in_month(1900, 2) == 28)],
    "test_median_even_length": [
        (median([1, 2, 3, 4]) == 2.5),
        (median([5, 1]) == 3),
        (median([10, 2, 8, 4]) == 6)],
    "test_title_case_apostrophes": [
        (title_case("it's a dog's life") == "It's A Dog's Life"),
        (title_case("o'neill's") == "O'neill's")],
    "test_leap_simple": [
        (is_leap_year(2024) is True),
        (is_leap_year(2023) is False)],
    "test_days_in_month_basic": [
        (days_in_month(2023, 1) == 31),
        (days_in_month(2024, 2) == 29),
        (days_in_month(2023, 2) == 28),
        (days_in_month(2023, 4) == 30)],
    "test_days_bad_month": [raises(lambda: days_in_month(2023, 13))],
    "test_mean": [
        (mean([1, 2, 3]) == 2),
        (mean([1.5, 2.5]) == 2.0),
        raises(lambda: mean([]))],
    "test_median_odd_length": [
        (median([3, 1, 2]) == 2),
        (median([9, 1, 5, 3, 7]) == 5)],
    "test_median_single": [(median([7]) == 7)],
    "test_mode_basic": [(mode_of([1, 2, 2, 3]) == 2)],
    "test_mode_tie_first_appearance": [(mode_of([3, 1, 3, 1]) == 3)],
    "test_mode_empty_raises": [raises(lambda: mode_of([]))],
    "test_title_basic": [
        (title_case("hello world") == "Hello World"),
        (title_case("HELLO") == "Hello")],
    "test_snake_case": [
        (snake_case("CamelCaseString") == "camel_case_string"),
        (snake_case("already_snake") == "already_snake"),
        (snake_case("with space") == "with_space")],
    "test_truncate": [
        (truncate("short", 10) == "short"),
        (truncate("abcdefgh", 5) == "abcd…"),
        (len(truncate("abcdefgh", 5)) == 5)],
}

passed = 0
failed = 0
for name, results in checks.items():
    try:
        if all(results):
            print(f"PASS {name}")
            passed += 1
        else:
            print(f"FAIL {name}: results={results}")
            failed += 1
    except Exception as e:
        print(f"FAIL {name}: {type(e).__name__}: {e}")
        failed += 1

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
