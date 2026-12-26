import sys
sys.path.insert(0, '.')
from toolkit import days_in_month, is_leap_year, mean, median, mode_of, snake_case, title_case, truncate

def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond:
        sys.exit(1)

# leap century
check("leap 2000", is_leap_year(2000) is True)
check("leap 1900", is_leap_year(1900) is False)
check("leap 2100", is_leap_year(2100) is False)
check("days 1900-02", days_in_month(1900, 2) == 28)
# median even
check("median even 1", median([1, 2, 3, 4]) == 2.5)
check("median even 2", median([5, 1]) == 3)
check("median even 3", median([10, 2, 8, 4]) == 6)
# title apostrophes
check("title apostrophe 1", title_case("it's a dog's life") == "It's A Dog's Life")
check("title apostrophe 2", title_case("o'neill's") == "O'neill's")
# passing tests spot-check
check("leap simple", is_leap_year(2024) is True and is_leap_year(2023) is False)
check("days basic", days_in_month(2023,1)==31 and days_in_month(2024,2)==29 and days_in_month(2023,2)==28 and days_in_month(2023,4)==30)
try:
    days_in_month(2023,13); check("bad month raises", False)
except ValueError: check("bad month raises", True)
check("mean", mean([1,2,3])==2 and mean([1.5,2.5])==2.0)
try:
    mean([]); check("mean empty", False)
except ValueError: check("mean empty", True)
check("median odd", median([3,1,2])==2 and median([9,1,5,3,7])==5)
check("median single", median([7])==7)
check("mode basic", mode_of([1,2,2,3])==2)
check("mode tie", mode_of([3,1,3,1])==3)
try:
    mode_of([]); check("mode empty", False)
except ValueError: check("mode empty", True)
check("title basic", title_case("hello world")=="Hello World" and title_case("HELLO")=="Hello")
check("snake", snake_case("CamelCaseString")=="camel_case_string" and snake_case("already_snake")=="already_snake" and snake_case("with space")=="with_space")
check("truncate", truncate("short",10)=="short" and truncate("abcdefgh",5)=="abcd…" and len(truncate("abcdefgh",5))==5)

# extra title_case edge cases to be safe
check("title empty", title_case("")=="")
check("title digits", title_case("123 abc")=="123 Abc")
print("ALL CHECKS PASSED")
