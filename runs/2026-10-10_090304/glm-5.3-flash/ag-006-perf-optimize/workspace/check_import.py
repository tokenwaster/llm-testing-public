import perf
import inspect

# names + signatures intact, clean import, no side effects
for name in ("common_elements", "fib", "count_pairs", "dedupe_keep_order"):
    fn = getattr(perf, name)
    print(name, inspect.signature(fn))

print("import clean, no output expected above other than this")
