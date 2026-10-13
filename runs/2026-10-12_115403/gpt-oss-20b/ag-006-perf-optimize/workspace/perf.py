
# Optimised implementations for performance benchmarks

from __future__ import annotations

__all__ = ["common_elements", "fib", "count_pairs", "dedupe_keep_order"]


def common_elements(a, b):
    """Return a sorted list of elements that appear in both *a* and *b*.

    The original implementation performed an ``in`` check against the full
    list for every element which is O(n*m).  Here we convert *b* to a set so
    membership tests are O(1) and only unique matches are added.
    """
    b_set = set(b)
    seen = set()
    out = []
    for x in a:
        if x in b_set and x not in seen:
            seen.add(x)
            out.append(x)
    return sorted(out)


def fib(n: int) -> int:
    """Return the *n*th Fibonacci number.

    A simple iterative approach runs in O(n) time which is more than fast
    enough for ``fib(300)`` while still being trivial to understand.
    """
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target: int) -> int:
    """Count index pairs ``i < j`` with ``nums[i] + nums[j] == target``.

    The quadratic solution is replaced by a frequency‑based linear scan.
    """
    freq = {}
    for num in nums:
        freq[num] = freq.get(num, 0) + 1

    count = 0
    processed = set()
    for v, cnt_v in freq.items():
        complement = target - v
        if complement not in freq or v in processed:
            continue
        if complement == v:
            # choose two from the same value: C(cnt_v, 2)
            count += cnt_v * (cnt_v - 1) // 2
        else:
            count += cnt_v * freq[complement]
        processed.add(v)
    return count


def dedupe_keep_order(items):
    """Return a list with duplicates removed, preserving first‑seen order.

    Using a set to track seen items gives O(n) time and linear memory.
    """
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
