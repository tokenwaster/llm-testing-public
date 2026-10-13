import perf


def fib_iter(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


v = fib_iter(300)
print("fib(300) =", v)
print("perf match:", perf.fib(300) == v)
print("first 12:", [perf.fib(i) for i in range(12)])
print("fib(10) :", perf.fib(10))
