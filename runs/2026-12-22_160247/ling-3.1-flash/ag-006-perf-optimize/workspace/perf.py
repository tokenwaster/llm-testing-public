def common_elements(a, b):
    # Set intersection is O(len(a) + len(b)) instead of O(n*m);
    # sorted() on the unique shared values matches the original output.
    return sorted(set(a) & set(b))


def fib(n):
    if n < 2:
        return n
    # Fast doubling: O(log n) exact integer arithmetic.
    # Invariant: a = F(k), b = F(k+1) for the bits of n consumed so far.
    a, b = 0, 1
    for bit in bin(n)[2:]:
        c = a * (2 * b - a)      # F(2k)
        d = a * a + b * b        # F(2k+1)
        if bit == "0":
            a, b = c, d
        else:
            a, b = d, c + d
    return a


def count_pairs(nums, target):
    # Single pass: for each element, count how many earlier elements
    # equal the complement needed to reach the target. O(n).
    count = 0
    freq = {}
    for x in nums:
        count += freq.get(target - x, 0)
        freq[x] = freq.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    # dict preserves first-seen insertion order; fromkeys is O(n).
    return list(dict.fromkeys(items))
