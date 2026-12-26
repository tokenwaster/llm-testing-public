import os, shutil

here = os.path.dirname(os.path.abspath(__file__))
mine = {"_cleanup.py", "_verify.py", "_final.py"}
for name in os.listdir(here):
    p = os.path.join(here, name)
    if os.path.isfile(p) and name in mine:
        os.remove(p)
        print("removed", name)

print("final workspace:")
for root, dirs, files in os.walk(here):
    dirs.sort()
    for f in sorted(files):
        print(os.path.relpath(os.path.join(root, f), here))

# confirm toolkit imports and behaves correctly after scratch removal
from toolkit import (days_in_month, is_leap_year, mean, median, mode_of,
                     snake_case, title_case, truncate)

assert is_leap_year(2000) is True and is_leap_year(1900) is False
assert is_leap_year(2100) is False and is_leap_year(2024) is True
assert days_in_month(1900, 2) == 28 and days_in_month(2024, 2) == 29
assert median([1, 2, 3, 4]) == 2.5 and median([5, 1]) == 3
assert title_case("it's a dog's life") == "It's A Dog's Life"
assert title_case("o'neill's") == "O'neill's"
print("POST-CLEANUP SANITY: OK")
