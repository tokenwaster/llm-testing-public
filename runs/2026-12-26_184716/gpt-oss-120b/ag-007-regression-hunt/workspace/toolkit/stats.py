def mean(values):
    if not values:
        raise ValueError("mean of empty sequence")
    return sum(values) / len(values)


def median(values):
    """Return the median of *values*.

    For an odd number of items, the middle element of the sorted list is
    returned. For an even number of items, the median is defined as the
    arithmetic mean of the two central elements.
    """
    if not values:
        raise ValueError("median of empty sequence")
    s = sorted(values)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        # Odd length – return the middle element.
        return s[mid]
    else:
        # Even length – average the two middle elements.
        return (s[mid - 1] + s[mid]) / 2


def mode_of(values):
    if not values:
        raise ValueError("mode of empty sequence")
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    best = max(counts.values())
    for v in values:
        if counts[v] == best:
            return v
