from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

print(is_leap_year(2000), is_leap_year(1900), is_leap_year(2024), is_leap_year(2023))
print(days_in_month(1900, 2), days_in_month(2000, 2), days_in_month(2024, 2))
print(median([1, 2, 3, 4]), median([5, 1]), median([10, 2, 8, 4]), median([7]), median([3, 1, 2]))
print(mean([1, 2, 3]), mode_of([3, 1, 3, 1]))
print(repr(title_case("it's a dog's life")), repr(title_case("o'neill's")),
      repr(title_case("hello world")), repr(title_case("HELLO")), repr(title_case("")))
print(snake_case("CamelCaseString"), snake_case("already_snake"), snake_case("with space"))
print(repr(truncate("abcdefgh", 5)), len(truncate("abcdefgh", 5)), truncate("short", 10))
