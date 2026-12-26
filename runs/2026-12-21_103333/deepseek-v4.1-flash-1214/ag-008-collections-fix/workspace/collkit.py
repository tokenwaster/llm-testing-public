
def chunk(items, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return [items[i:i + n] for i in range(0, len(items), n)]


def flatten(items):
    out = []
    for x in items:
        if isinstance(x, (list, tuple)):
            out.extend(x)
        else:
            out.append(x)
    return out


def group_by(items, key):
    groups = {}
    for x in items:
        groups.setdefault(key(x), []).append(x)
    return groups


def take_while(items, pred):
    out = []
    for x in items:
        if not pred(x):
            break
        out.append(x)
    return out


def unique(items):
    """Order-preserving de-duplication: keep the first occurrence of each item."""
    seen = set()
    out = []
    for x in items:
        try:
            if x in seen:
                continue
            seen.add(x)
        except TypeError:  # unhashable item: fall back to linear scan
            if x in out:
                continue
        out.append(x)
    return out


def partition(items, pred):
    """Split into (matching, non-matching)."""
    yes, no = [], []
    for x in items:
        (yes if pred(x) else no).append(x)
    return yes, no


def windows(items, k):
    """All sliding windows of length k, including a window ending at the last
    item. Windows shorter than k are not produced."""
    if k <= 0:
        raise ValueError("k must be positive")
    return [items[i:i + k] for i in range(0, len(items) - k + 1)]
