"""Minimal regex matcher supporting literals, '.', '*', '+', '?', and character classes."""


def _parse_class(pattern, i):
    """Parse a character class starting at pattern[i] == '['.

    Returns (predicate, index just past the closing ']').
    """
    n = len(pattern)
    j = i + 1
    negate = False
    if j < n and pattern[j] == '^':
        negate = True
        j += 1

    singles = set()
    ranges = []
    first = True
    while True:
        if j >= n:
            raise ValueError("unclosed '[' in pattern")
        c = pattern[j]
        # A ']' immediately after '[' or '[^' is a literal; otherwise it closes.
        if c == ']' and not first:
            break
        first = False
        if j + 2 < n and pattern[j + 1] == '-' and pattern[j + 2] != ']':
            lo, hi = c, pattern[j + 2]
            if lo > hi:
                raise ValueError("bad character range %s-%s" % (lo, hi))
            ranges.append((lo, hi))
            j += 3
        else:
            singles.add(c)
            j += 1

    singles = frozenset(singles)
    ranges = tuple(ranges)

    def pred(ch):
        hit = ch in singles
        if not hit:
            for lo, hi in ranges:
                if lo <= ch <= hi:
                    hit = True
                    break
        return hit != negate

    return pred, j + 1


def _any_char(ch):
    return True


def _literal(c):
    def pred(ch):
        return ch == c
    return pred


def _parse(pattern):
    """Turn the pattern into a list of [predicate, quantifier] tokens."""
    tokens = []
    i = 0
    n = len(pattern)
    can_quantify = False
    while i < n:
        c = pattern[i]
        if c in '*+?':
            if not can_quantify:
                raise ValueError("quantifier %r has nothing to repeat" % c)
            tokens[-1][1] = c
            can_quantify = False
            i += 1
        elif c == '[':
            pred, i = _parse_class(pattern, i)
            tokens.append([pred, ''])
            can_quantify = True
        elif c == '.':
            tokens.append([_any_char, ''])
            can_quantify = True
            i += 1
        else:
            tokens.append([_literal(c), ''])
            can_quantify = True
            i += 1
    return tokens


def match(pattern: str, text: str) -> bool:
    """Return True if pattern matches the entire text."""
    tokens = _parse(pattern)  # raises ValueError on malformed patterns
    n = len(text)

    # Track the set of text positions reachable after each token. This is
    # equivalent to exhaustive backtracking but runs in O(len(pattern) * len(text)).
    positions = {0}
    for pred, quant in tokens:
        if quant in ('', '+', '?'):
            stepped = {p + 1 for p in positions if p < n and pred(text[p])}
        if quant == '':
            positions = stepped
        elif quant == '?':
            positions = positions | stepped
        else:
            start = positions if quant == '*' else stepped
            result = set(start)
            for p in sorted(start):
                j = p
                while j < n and pred(text[j]) and (j + 1) not in result:
                    result.add(j + 1)
                    j += 1
            positions = result
        if not positions:
            return False

    return n in positions
