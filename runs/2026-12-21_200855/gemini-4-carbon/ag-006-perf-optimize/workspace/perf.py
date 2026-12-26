def common_elements(a, b):
    try:
        b_set = set(b)
        seen = set()
        out = []
        for x in a:
            if x in b_set and x not in seen:
                seen.add(x)
                out.append(x)
        return sorted(out)
    except TypeError:
        sa = sorted(a)
        sb = sorted(b)
        out = []
        i = j = 0
        na, nb = len(sa), len(sb)
        while i < na and j < nb:
            va, vb = sa[i], sb[j]
            if va == vb:
                if not out or out[-1] != va:
                    out.append(va)
                i += 1
                j += 1
            elif va < vb:
                i += 1
            else:
                j += 1
        return out


def fib(n):
    if n < 2:
        return n
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def count_pairs(nums, target):
    seen = {}
    count = 0
    for x in nums:
        count += seen.get(target - x, 0)
        seen[x] = seen.get(x, 0) + 1
    return count


def dedupe_keep_order(items):
    try:
        return list(dict.fromkeys(items))
    except TypeError:
        out = []
        for x in items:
            if x not in out:
                out.append(x)
        return out
