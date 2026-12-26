"""Fast versions of the four routines, with their behaviour unchanged.

The originals were quadratic / exponential; these use hash lookups, an
iterative O(log n) Fibonacci algorithm and order statistics.  Small exact
compatibility paths cover inputs the fast algorithms cannot represent
(unhashable values, non-integer ``n``, non-commutative ``+``, ...).
"""

from collections import Counter


# ---------------------------------------------------------------------------
# common_elements: sorted list of values appearing in both lists
# ---------------------------------------------------------------------------

def common_elements(a, b):
    try:
        in_b = set(b)
        seen = set()
        out = []
        for x in a:
            # Same short-circuit order as the original: membership, then dedupe.
            if x in in_b and x not in seen:
                seen.add(x)
                out.append(x)
    except TypeError:
        # Unhashable values: equality based scan, exactly like the original.
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
    return sorted(out)


# ---------------------------------------------------------------------------
# fib: nth Fibonacci number
# ---------------------------------------------------------------------------

def fib(n):
    if n < 2:
        return n

    if isinstance(n, int) and not isinstance(n, bool):
        # Fast doubling: F(2k)   = F(k) * (2*F(k+1) - F(k))
        #                F(2k+1) = F(k)^2 + F(k+1)^2.  O(log n) big-int ops.
        a, b = 0, 1                        # F(0), F(1)
        for bit in bin(n)[2:]:
            c = a * ((b << 1) - a)         # F(2k)
            d = a * a + b * b              # F(2k+1)
            if bit == '0':
                a, b = c, d
            else:
                a, b = d, c + d
        return a

    # Non-integer n: the original recursion subtracts whole numbers until the
    # argument falls below 2, then returns that argument.  Walk the same chain
    # from the bottom up instead of recursing (the recursion only ever reaches
    # a limited depth, so mirror that limit as well).
    k = 1
    while n - k >= 2:
        k += 1
        if k > 990:
            raise RecursionError("maximum recursion depth exceeded")
    prev = n - k                           # f(n-k),   base case (< 2)
    before = n - (k + 1)                    # f(n-k-1), base case (< 2)
    for _ in range(k):
        prev, before = prev + before, prev
    return prev


# ---------------------------------------------------------------------------
# count_pairs: number of index pairs i<j with nums[i]+nums[j] == target
# ---------------------------------------------------------------------------

_PAIR_BRUTE_LIMIT = 512


def _count_pairs_brute(nums, target):
    """The original loop: exact for anything supporting `+` and `==`."""
    count = 0
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                count += 1
    return count


def _count_pairs_ints(nums, target):
    """For ints, y + x == target <=> y == target - x (exact, one pass)."""
    seen = {}
    get = seen.get
    total = 0
    for x in nums:
        total += get(target - x, 0)
        seen[x] = get(x, 0) + 1
    return total


_SEQ_TYPES = (str, bytes, tuple, list)


def _unkey(key, t):
    if t is str:
        return ''.join(key)
    if t is bytes:
        return bytes(key)
    if t is list:
        return list(key)
    return key


def _count_pairs_concat(nums, target):
    """Order-aware complement lookup for builtin sequence concatenation.

    For x = nums[j], y + x == target forces x to be a suffix of target and y
    to be the remaining prefix.  Only homogeneous builtin sequences are
    handled here, so values can be keyed by tuple() without ambiguity.
    """
    t = type(target)
    if t not in _SEQ_TYPES:
        return None
    target_key = tuple(target)
    size = len(target_key)
    seen = {}
    get = seen.get
    total = 0
    for x in nums:
        if type(x) is not t:
            return None
        try:
            key = tuple(x)
            hash(key)
        except TypeError:
            return None
        m = len(key)
        if m <= size and target_key[size - m:] == key:
            ykey = target_key[:size - m]
            if _unkey(ykey, t) + x == target:
                total += get(ykey, 0)
        seen[key] = get(key, 0) + 1
    return total


def _count_pairs_numeric(counts, target):
    """Exact O(k log k) path for ordered, commutative numeric values.

    For fixed x, `x + y` is monotone in y, so all y with x + y == target form
    a contiguous slice of the sorted distinct values.  Bisect on the *actual
    sums* (never on `target - x`) so floating point rounding is respected.
    Since `+` is commutative here, ordered value pairs convert to index pairs
    i<j via (A - diagonal) // 2.
    """
    values = sorted(counts)
    prefix = [0]
    for v in values:
        prefix.append(prefix[-1] + counts[v])
    n = len(values)
    total = 0
    diag = 0
    for x in values:
        lo, hi = 0, n                      # first index with sum >= target
        while lo < hi:
            mid = (lo + hi) // 2
            if x + values[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        a, b = lo, n                       # first index with sum > target
        while a < b:
            mid = (a + b) // 2
            if x + values[mid] <= target:
                a = mid + 1
            else:
                b = mid
        if lo < a and (x + values[lo] != target or
                       x + values[a - 1] != target):
            raise TypeError("sums are not monotone")   # use exact fallback
        total += counts[x] * (prefix[a] - prefix[lo])
        if x + x == target:
            diag += counts[x]
    return (total - diag) // 2


# Builtin types whose instances can never compare equal to a *sum* of two
# builtin numerics.  Only exact type() matches are used for this shortcut.
_NON_NUMERIC_TARGETS = frozenset(
    (str, bytes, tuple, list, dict, set, frozenset, type(None)))
_KNOWN_TARGETS = frozenset(
    (int, float, bool, complex, str, bytes, tuple, list, dict, set,
     frozenset, type(None)))


def _no_match_possible(counts, target):
    """Conservative builtin-only shortcut for incompatible result types."""
    types = {type(v) for v in counts}
    if len(types) != 1:
        return False
    t = next(iter(types))
    tt = type(target)
    if t in (int, float, bool, complex):
        return tt in _NON_NUMERIC_TARGETS
    if t in _SEQ_TYPES:
        return tt in _KNOWN_TARGETS and tt is not t
    return False


def count_pairs(nums, target):
    # Small inputs (and exotic element types): the original loop is exact for
    # anything supporting `+`/`==`, including non-commutative addition,
    # unhashable values and rounded floats.
    if len(nums) <= _PAIR_BRUTE_LIMIT:
        return _count_pairs_brute(nums, target)

    # Plain integer inputs: subtraction is exact, so one hash pass suffices.
    if type(target) is int and all(type(x) is int for x in nums):
        return _count_pairs_ints(nums, target)

    # Concatenation of homogeneous builtin sequences (str/bytes/tuple/list).
    answer = _count_pairs_concat(nums, target)
    if answer is not None:
        return answer

    try:
        counts = Counter(nums)
    except TypeError:
        return _count_pairs_brute(nums, target)

    if _no_match_possible(counts, target):
        return 0

    sample = list(counts)[:8]
    commutative = True
    for u in sample:
        for v in sample:
            try:
                if not (u + v == v + u):
                    commutative = False
                    break
            except TypeError:
                commutative = False
                break
        if not commutative:
            break

    if commutative:
        try:
            return _count_pairs_numeric(counts, target)
        except (TypeError, ValueError, OverflowError):
            pass
    return _count_pairs_brute(nums, target)


# ---------------------------------------------------------------------------
# dedupe_keep_order: remove duplicates, preserving first-seen order
# ---------------------------------------------------------------------------

_FREEZE_TAG = object()          # private sentinel, cannot collide with data


def _freeze(x):
    """Hashable, equality-faithful key for an unhashable builtin container."""
    t = type(x)
    if t is list:
        return (_FREEZE_TAG, 'list', tuple(_freeze_part(v) for v in x))
    if t is tuple:
        return (_FREEZE_TAG, 'tuple', tuple(_freeze_part(v) for v in x))
    if t is dict:
        return (_FREEZE_TAG, 'dict',
                frozenset((k, _freeze_part(v)) for k, v in x.items()))
    if t is set:
        return (_FREEZE_TAG, 'set',
                frozenset(_freeze_part(v) for v in x))
    raise TypeError('unfreezable object')


def _freeze_part(v):
    # Hashable values are left untouched so that 1, 1.0 and True still compare
    # equal inside a dict/set, just as they do with `==`.
    try:
        hash(v)
    except TypeError:
        return _freeze(v)
    return v


def dedupe_keep_order(items):
    seen = set()
    frozen = set()
    extras = []                 # unhashable items we could not key
    out = []
    for x in items:
        try:
            if x in seen:
                continue
        except TypeError:
            try:
                key = _freeze(x)
            except (TypeError, ValueError, RecursionError):
                # Original behaviour for arbitrary unhashable objects.
                if x in out:
                    continue
                extras.append(x)
                out.append(x)
                continue
            if key in frozen:
                continue
            frozen.add(key)
            out.append(x)
            continue
        # A hashable item can still be equal to an earlier unhashable one.
        if extras and x in extras:
            continue
        seen.add(x)
        out.append(x)
    return out
