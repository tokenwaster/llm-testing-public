import perf

# Independent iterative Fibonacci for cross-checking
def iter_fib(n):
    x, y = 0, 1
    for _ in range(n):
        x, y = y, x + y
    return x

for n in [0, 1, 2, 3, 10, 50, 100, 200, 300, 500, 1000]:
    assert perf.fib(n) == iter_fib(n), n
print("fib cross-check OK, fib(300) =", perf.fib(300))

# Module-level import cleanliness: no side effects, all names present
for name in ["common_elements", "fib", "count_pairs", "dedupe_keep_order"]:
    assert callable(getattr(perf, name)), name
print("All required functions present and callable.")
print("FINAL CHECK PASSED")
