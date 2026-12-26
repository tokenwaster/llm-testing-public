import sys
sys.path.insert(0, '.')
from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

# quick manual run
print(is_leap_year(2000), is_leap_year(1900))
print(median([1,2,3,4]))
print(repr(title_case("it's a dog's life")))
print(repr("It's A Dog's Life"))
print(repr(title_case("o'neill's")))
