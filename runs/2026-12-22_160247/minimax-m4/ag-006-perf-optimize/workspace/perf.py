"""Performance-tuned implementations of four small helpers.

Public behaviour is unchanged; only the algorithms differ:

* ``common_elements``   -> hash-set membership instead of O(n*m) scans
* ``fib``               -> fast doubling instead of exponential recursion
* ``count_pairs``       -> hash counting (ints) / exact two-pointer sweep over
                           distinct sorted values, instead of an O(n^2) loop
* ``dedupe_keep_order`` -> ``dict.fromkeys`` instead of O(n^2) list scans

Every function keeps a fallback that reproduces the original (slower)
algorithm for exotic inputs (unhashable items, non-numeric data, ...), so
results stay identical for any input, not just the common cases.
"""

__all__ = ["common_elements", "fib", "count_pairs", "dedupe_keep_order"]

_INF = float("inf")
_EXACT_INT_TYPES = frozenset((int, bool))   # exact arithmetic: a+b==t <=> b==t-a
_NUMERIC_TYPES = frozenset((int, float, bool))
_SMALL_INT = 1 << 52        # ints up to here convert to float exactly
_MAX_DISTINCT_PAIRS = 4_000_000   # cap for the O(k^2) exact fallback


def _as_sequence(obj):
    """Return ``obj`` as something that can be iterated more than once."""
    if isinstance(obj, (list, tuple)):
        return obj
    return list(obj)


# ---------------------------------------------------------------------------
# common_elements
# ---------------------------------------------------------------------------

def common_elements(a, b):
    """Sorted list of the distinct values appearing in both ``a`` and ``b``."""
    a = _as_sequence(a)
    b = _as_sequence(b)
    try:
        in_b = set(b)
        remaining = set(a)  # doubles as the hashability probe
    except TypeError:
        # Unhashable elements: reproduce the original O(n*m) semantics.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        return sorted(out)

    out = []
    if in_b:
        for x in a:
            if x in in_b and x in remaining:
                # Drops *every* equal value, so only the first occurrence
                # survives -- exactly like the original ``x not in out``.
                remaining.discard(x)
                out.append(x)
    return sorted(out)


# ---------------------------------------------------------------------------
# fib
# ---------------------------------------------------------------------------

def fib(n):
    """nth Fibonacci number (fib(0) == 0, fib(1) == 1)."""
    if n < 2:
        return n
    if type(n) is not int:
        # Exotic numeric types: keep the original recursive arithmetic,
        # but memoised so it no longer blows up exponentially.
        memo = {}

        def helper(k):
            if k < 2:
                return k
            try:
                return memo[k]
            except KeyError:
                value = helper(k - 1) + helper(k - 2)
                memo[k] = value
                return value

        return helper(n)

    # Fast doubling, one step per bit of n:
    #   F(2k)   = F(k) * (2*F(k+1) - F(k))
    #   F(2k+1) = F(k)^2 + F(k+1)^2
    a, b = 0, 1  # F(0), F(1)
    for bit in bin(n)[2:]:
        c = a * ((b << 1) - a)
        d = a * a + b * b
        if bit == "0":
            a, b = c, d
        else:
            a, b = d, c + d
    return a


# ---------------------------------------------------------------------------
# count_pairs
# ---------------------------------------------------------------------------

def count_pairs(nums, target):
    """Number of index pairs i<j with nums[i] + nums[j] == target."""
    nums = _as_sequence(nums)

    # Fast path: int/bool arithmetic is exact, so the test
    # ``nums[i] + nums[j] == target`` is equivalent to the complement test
    # ``nums[j] == target - nums[i]`` -- no rounding anywhere.
    if (type(target) in _EXACT_INT_TYPES
            and set(map(type, nums)) <= _EXACT_INT_TYPES):
        seen = {}
        get = seen.get
        count = 0
        for x in nums:
            count += get(target - x, 0)
            seen[x] = get(x, 0) + 1
        return count

    return _count_pairs_general(nums, target)


def _count_pairs_general(nums, target):
    """Exact counting for every input the int fast path does not cover."""
    try:
        counts = {}
        get = counts.get
        for x in nums:
            counts[x] = get(x, 0) + 1  # group equal values
    except TypeError:
        return _count_pairs_slow(nums, target)  # unhashable elements

    try:
        return _count_pairs_numeric(counts, nums, target)
    except (TypeError, OverflowError, ValueError):
        pass  # not plain numbers (or ints too large to mix with floats)

    try:
        return _count_pairs_distinct(counts, target)
    except OverflowError:
        return _count_pairs_slow(nums, target)


def _count_pairs_numeric(counts, nums, target):
    """O(n log n) counting for int/float data, using the real ``+``/``==``.

    Equal values are grouped, sorted and swept with two pointers.  Every sum
    is computed with the project's own operators -- a precomputed complement
    would round differently for floats -- and rounding is monotone, so the
    matching values always form one contiguous range.
    """
    if type(target) not in _NUMERIC_TYPES:
        raise TypeError("non-numeric target")
    types = set(map(type, nums))
    if not types <= _NUMERIC_TYPES:
        raise TypeError("non-numeric elements")
    if float in types and len(types) > 1:
        # Mixed ints/floats: equal values from different types share one
        # bucket, so integers must convert to float exactly for both
        # arithmetic paths to agree.
        for x in nums:
            if type(x) is not float and not -_SMALL_INT <= x <= _SMALL_INT:
                raise OverflowError("integer too large to mix with floats")

    if target != target:
        return 0  # NaN target: nothing ever compares equal to it

    pos = counts.get(_INF, 0)
    neg = counts.get(-_INF, 0)
    # NaNs never satisfy any equality test, so they can simply be dropped.
    vals = sorted(v for v in counts if v == v and v != _INF and v != -_INF)
    weights = [counts[v] for v in vals]
    n_finite = sum(weights)

    total = 0
    if _INF == target:
        total += pos * (pos - 1) // 2 + pos * n_finite
    if -_INF == target:
        total += neg * (neg - 1) // 2 + neg * n_finite

    n = len(vals)
    prefix = [0] * (n + 1)  # prefix[i] == sum(weights[:i])
    acc = 0
    for i, w in enumerate(weights):
        acc += w
        prefix[i + 1] = acc

    lo = 0   # first index whose sum with y is >= target
    hi = n   # first index whose sum with y is >  target
    for j in range(n - 1, -1, -1):
        y = vals[j]
        wj = weights[j]
        # y only shrinks as j walks down, so both bounds move monotonically.
        while lo < n and vals[lo] + y < target:
            lo += 1
        while hi > lo and vals[hi - 1] + y > target:
            hi -= 1
        top = j if j < hi else hi
        if lo < top:  # partners from strictly smaller distinct values
            total += wj * (prefix[top] - prefix[lo])
        if lo <= j < hi:  # the value pairs with itself
            total += wj * (wj - 1) // 2
    return total


def _count_pairs_distinct(counts, target):
    """O(k^2) over the k distinct values -- exact for any sortable-free data."""
    items = list(counts.items())
    k = len(items)
    if k * (k + 1) // 2 > _MAX_DISTINCT_PAIRS:
        raise OverflowError("too many distinct values")
    total = 0
    for i in range(k):
        vi, ci = items[i]
        for j in range(i, k):
            vj, cj = items[j]
            if vi + vj == target:
                if i == j:
                    total += ci * (ci - 1) // 2
                else:
                    total += ci * cj
    return total


def _count_pairs_slow(nums, target):
    """The original O(n^2) reference loop (unhashable data only)."""
    count = 0
    for i in range(len(nums)):
        ni = nums[i]
        for j in range(i + 1, len(nums)):
            if ni + nums[j] == target:
                count += 1
    return count


# ---------------------------------------------------------------------------
# dedupe_keep_order
# ---------------------------------------------------------------------------

def dedupe_keep_order(items):
    """Remove duplicates, keeping the first occurrence of each value."""
    items = _as_sequence(items)
    try:
        return list(dict.fromkeys(items))  # C speed, insertion ordered
    except TypeError:
        out = []
        for x in items:  # unhashable elements: original algorithm
            if x not in out:
                out.append(x)
        return out
