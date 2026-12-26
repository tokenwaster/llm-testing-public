from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

# title_case sanity vs. str.title() on non-apostrophe separators
print(title_case("hello world"), "|", title_case("HELLO"), "|",
      title_case("it's a dog's life"), "|", title_case("o'neill's"))
print(title_case("war-and-peace"), "|", title_case("3 little pigs"))

# dates
print([is_leap_year(y) for y in (1900, 2000, 2024, 2100, 1996, 1999)])
print(days_in_month(2024, 2), days_in_month(1900, 2), days_in_month(2023, 12))

# stats
print(median([1, 2, 3, 4]), median([5, 1]), median([10, 2, 8, 4]),
      median([3, 1, 2]), median([7]))
print(mode_of([3, 1, 3, 1]), mode_of([1, 2, 2, 3]))
print(mean([1.5, 2.5]))

# text
print(snake_case("CamelCaseString"), snake_case("already_snake"),
      snake_case("with space"))
print(truncate("short", 10), truncate("abcdefgh", 5), len(truncate("abcdefgh", 5)))
