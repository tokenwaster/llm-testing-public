import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from toolkit import days_in_month, is_leap_year, mean, median, mode_of, snake_case, title_case, truncate

passed = 0
failed = 0

def check(name, expr, expected):
    global passed, failed
    if expr == expected:
        passed += 1
        print(f"  PASS: {name}")
    else:
        failed += 1
        print(f"  FAIL: {name}: got {expr!r}, expected {expected!r}")

def check_raises(name, exc, fn):
    global passed, failed
    try:
        fn()
        failed += 1
        print(f"  FAIL: {name}: no exception raised")
    except exc:
        passed += 1
        print(f"  PASS: {name}")

print("test_leap_century_rule")
check("2000 leap", is_leap_year(2000), True)
check("1900 not leap", is_leap_year(1900), False)
check("2100 not leap", is_leap_year(2100), False)
check("days 1900-02", days_in_month(1900, 2), 28)

print("test_median_even_length")
check("median [1,2,3,4]", median([1, 2, 3, 4]), 2.5)
check("median [5,1]", median([5, 1]), 3)
check("median [10,2,8,4]", median([10, 2, 8, 4]), 6)

print("test_title_case_apostrophes")
check("title apostrophe 1", title_case("it's a dog's life"), "It's A Dog's Life")
check("title apostrophe 2", title_case("o'neill's"), "O'neill's")

print("test_leap_simple")
check("2024 leap", is_leap_year(2024), True)
check("2023 not leap", is_leap_year(2023), False)

print("test_days_in_month_basic")
check("jan", days_in_month(2023, 1), 31)
check("feb leap", days_in_month(2024, 2), 29)
check("feb non-leap", days_in_month(2023, 2), 28)
check("apr", days_in_month(2023, 4), 30)

print("test_days_bad_month")
check_raises("bad month", ValueError, lambda: days_in_month(2023, 13))

print("test_mean")
check("mean [1,2,3]", mean([1, 2, 3]), 2)
check("mean [1.5,2.5]", mean([1.5, 2.5]), 2.0)
check_raises("mean empty", ValueError, lambda: mean([]))

print("test_median_odd_length")
check("median [3,1,2]", median([3, 1, 2]), 2)
check("median [9,1,5,3,7]", median([9, 1, 5, 3, 7]), 5)

print("test_median_single")
check("median [7]", median([7]), 7)

print("test_mode_basic")
check("mode [1,2,2,3]", mode_of([1, 2, 2, 3]), 2)

print("test_mode_tie_first_appearance")
check("mode [3,1,3,1]", mode_of([3, 1, 3, 1]), 3)

print("test_mode_empty_raises")
check_raises("mode empty", ValueError, lambda: mode_of([]))

print("test_title_basic")
check("title hello world", title_case("hello world"), "Hello World")
check("title HELLO", title_case("HELLO"), "Hello")

print("test_snake_case")
check("camel", snake_case("CamelCaseString"), "camel_case_string")
check("already snake", snake_case("already_snake"), "already_snake")
check("with space", snake_case("with space"), "with_space")

print("test_truncate")
check("short", truncate("short", 10), "short")
check("truncated", truncate("abcdefgh", 5), "abcd\u2026")
check("truncated len", len(truncate("abcdefgh", 5)), 5)

print(f"\n{passed} passed, {failed} failed, {passed+failed} total")
if failed:
    sys.exit(1)
