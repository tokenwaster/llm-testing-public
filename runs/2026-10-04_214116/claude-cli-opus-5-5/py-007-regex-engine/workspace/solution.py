"""Minimal regex matcher supporting literals, '.', '*', '+', '?', and character classes."""

from functools import lru_cache


def _parse_class(pattern, i):
    """Parse a character class starting just after '['. Return (predicate, next_index)."""
    n = len(pattern)
    negate = False
    if i < n and pattern[i] == '^':
        negate = True
        i += 1
    items = []  # list of (lo, hi) ranges
    start = i
    while True:
        if i >= n:
            raise ValueError("unclosed character class")
        c = pattern[i]
        if c == ']' and i > start:
            i += 1
            break
        if c == ']':
            raise ValueError("empty character class")
        # Range a-b (a '-' at the start or end of the class is literal)
        if i + 2 < n and pattern[i + 1] == '-' and pattern[i + 2] != ']':
            lo, hi = c, pattern[i + 2]
            if lo > hi:
                raise ValueError("invalid range %r-%r" % (lo, hi))
            items.append((lo, hi))
            i += 3
        else:
            items.append((c, c))
            i += 1

    ranges = tuple(items)

    def pred(ch):
        hit = any(lo <= ch <= hi for lo, hi in ranges)
        return hit != negate

    return pred, i


def _compile(pattern):
    """Turn the pattern into a list of (predicate, min_count, max_count_or_None)."""
    tokens = []
    i, n = 0, len(pattern)
    while i < n:
        c = pattern[i]
        if c in '*+?':
            raise ValueError("quantifier %r with nothing to repeat at %d" % (c, i))
        if c == '[':
            pred, i = _parse_class(pattern, i + 1)
        elif c == '.':
            pred = lambda ch: True
            i += 1
        else:
            pred = (lambda lit: (lambda ch: ch == lit))(c)
            i += 1

        lo, hi = 1, 1
        if i < n and pattern[i] in '*+?':
            q = pattern[i]
            lo, hi = {'*': (0, None), '+': (1, None), '?': (0, 1)}[q]
            i += 1
            if i < n and pattern[i] in '*+?':
                raise ValueError("multiple quantifiers at %d" % i)
        tokens.append((pred, lo, hi))
    return tokens


def match(pattern: str, text: str) -> bool:
    """Return True if `pattern` matches the entire `text`."""
    if not isinstance(pattern, str) or not isinstance(text, str):
        raise TypeError("pattern and text must be str")
    tokens = _compile(pattern)
    nt, ntext = len(tokens), len(text)

    @lru_cache(maxsize=None)
    def go(pi, ti):
        if pi == nt:
            return ti == ntext
        pred, lo, hi = tokens[pi]
        # Count how many characters this token can consume (greedy).
        count = 0
        limit = ntext - ti if hi is None else min(hi, ntext - ti)
        while count < limit and pred(text[ti + count]):
            count += 1
        if count < lo:
            return False
        for k in range(count, lo - 1, -1):
            if go(pi + 1, ti + k):
                return True
        return False

    try:
        return go(0, 0)
    finally:
        go.cache_clear()
