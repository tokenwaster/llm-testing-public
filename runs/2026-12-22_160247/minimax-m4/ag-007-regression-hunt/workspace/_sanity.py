import sys
sys.path.insert(0, ".")
from toolkit import days_in_month, is_leap_year, median, title_case

for y in (1600, 1700, 1800, 1900, 2000, 2023, 2024, 2100, 2400):
    print(y, is_leap_year(y), days_in_month(y, 2))

print(median([7]), median([3, 1, 2]), median([1, 2, 3, 4]), median([5, 1]),
      median([10, 2, 8, 4]), median([2.5, 1.5]))
print(repr(title_case("hello world")), repr(title_case("HELLO")),
      repr(title_case("it's a dog's life")), repr(title_case("o'neill's")),
      repr(title_case("")), repr(title_case("a-b c_d")),
      repr(title_case("'quoted' words")))
