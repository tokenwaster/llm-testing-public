_QUANTIFIERS = {'*': (0, None), '+': (1, None), '?': (0, 1)}


def _literal(c):
    return lambda ch: ch == c


def _any(ch):
    return True


def _parse_class(pattern, start):
    n = len(pattern)
    j = start + 1
    negate = False
    if j < n and pattern[j] == '^':
        negate = True
        j += 1
    ranges = []
    while True:
        if j >= n:
            raise ValueError("unclosed '[' in pattern")
        c = pattern[j]
        if c == ']':
            if not ranges:
                raise ValueError("empty character class in pattern")
            j += 1
            break
        if j + 2 < n and pattern[j + 1] == '-' and pattern[j + 2] != ']':
            hi_c = pattern[j + 2]
            if c > hi_c:
                raise ValueError(f"invalid range {c}-{hi_c} in pattern")
            ranges.append((c, hi_c))
            j += 3
        else:
            ranges.append((c, c))
            j += 1

    def pred(ch):
        return any(lo <= ch <= hi for lo, hi in ranges) != negate

    return pred, j


def _parse(pattern):
    items = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in _QUANTIFIERS:
            raise ValueError(f"'{c}' at position {i} has nothing to repeat")
        if c == '[':
            pred, i = _parse_class(pattern, i)
        else:
            pred = _any if c == '.' else _literal(c)
            i += 1
        lo, hi = 1, 1
        if i < n and pattern[i] in _QUANTIFIERS:
            lo, hi = _QUANTIFIERS[pattern[i]]
            i += 1
        items.append((pred, lo, hi))
    return items


def match(pattern, text):
    items = _parse(pattern)
    n = len(text)
    failed = set()

    def rec(k, pos):
        if k == len(items):
            return pos == n
        if (k, pos) in failed:
            return False
        pred, lo, hi = items[k]
        count = 0
        p = pos
        while (hi is None or count < hi) and p < n and pred(text[p]):
            count += 1
            p += 1
        for c in range(count, lo - 1, -1):
            if rec(k + 1, pos + c):
                return True
        failed.add((k, pos))
        return False

    return rec(0, 0)
