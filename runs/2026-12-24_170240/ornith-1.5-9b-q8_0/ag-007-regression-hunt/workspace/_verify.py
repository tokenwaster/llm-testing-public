import sys
sys.path.insert(0, ".")
from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

passed = 0
failed = 0
def check(cond, msg):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print("FAIL:", msg)

def raises(fn):
    try:
        fn()
        return False
    except Exception:
        return True

# test_leap_century_rule
check(is_leap_year(2000) is True, "leap 2000")
check(is_leap_year(1900) is False, "leap 1900")
check(is_leap_year(2100) is False, "leap 2100")
check(days_in_month(1900, 2) == 28, "days 1900-2")

# test_median_even_length
check(median([1, 2, 3, 4]) == 2.5, "median even1")
check(median([5, 1]) == 3, "median even2")
check(median([10, 2, 8, 4]) == 6, "median even3")

# test_title_case_apostrophes
check(title_case("it's a dog's life") == "It's A Dog's Life", "title apostrophe1")
check(title_case("o'neill's") == "O'neill's", "title apostrophe2")

# test_leap_simple
check(is_leap_year(2024) is True, "leap 2024")
check(is_leap_year(2023) is False, "leap 2023")

# test_days_in_month_basic
check(days_in_month(2023, 1) == 31, "dim 1")
check(days_in_month(2024, 2) == 29, "dim 2024-2")
check(days_in_month(2023, 2) == 28, "dim 2023-2")
check(days_in_month(2023, 4) == 30, "dim 4")

# test_days_bad_month
check(raises(lambda: days_in_month(2023, 13)), "dim bad month")

# test_mean
check(mean([1, 2, 3]) == 2, "mean1")
check(mean([1.5, 2.5]) == 2.0, "mean2")
check(raises(lambda: mean([])), "mean empty")

# test_median_odd_length
check(median([3, 1, 2]) == 2, "median odd")
check(median([9, 1, 5, 3, 7]) == 5, "median odd2")

# test_median_single
check(median([7]) == 7, "median single")

# test_mode_basic
check(mode_of([1, 2, 2, 3]) == 2, "mode basic")

# test_mode_tie_first_appearance
check(mode_of([3, 1, 3, 1]) == 3, "mode tie")

# test_mode_empty_raises
check(raises(lambda: mode_of([])), "mode empty")

# test_title_basic
check(title_case("hello world") == "Hello World", "title basic1")
check(title_case("HELLO") == "Hello", "title basic2")

# test_snake_case
check(snake_case("CamelCaseString") == "camel_case_string", "snake1")
check(snake_case("already_snake") == "already_snake", "snake2")
check(snake_case("with space") == "with_space", "snake3")

# test_truncate
check(truncate("short", 10) == "short", "trunc1")
check(truncate("abcdefgh", 5) == "abcd…", "trunc2")
check(len(truncate("abcdefgh", 5)) == 5, "trunc3")

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
