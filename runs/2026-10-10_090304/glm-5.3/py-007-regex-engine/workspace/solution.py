"""solution.py — a tiny regex matcher (no `re` module).

Supported syntax:
    c          literal character
    .          any single character
    x*         zero or more of the preceding element
    x+         one or more of the preceding element
    x?         zero or one of the preceding element
    [abc]      character class
    [a-z0-9]   character class with ranges
    [^abc]     negated character class
    (quantifiers may also follow a class, e.g. [0-9]+)

The pattern must match the ENTIRE text.  Malformed patterns raise
ValueError.  Matching is done with recursive backtracking (with
memoization of failed states to avoid re-exploration).
"""

import sys

# quantifier -> (min repeats, max repeats); max of None means unbounded
_QUANTIFIERS = {
    '*': (0, None),
    '+': (1, None),
    '?': (0, 1),
}


def _parse_class(pattern, i):
    """Parse the character class starting at pattern[i] == '['.

    Returns ((chars, ranges, negated), next_index).
    Raises ValueError if the class is never closed or has a bad range.
    """
    n = len(pattern)
    i += 1  # skip the '['
    negated = False
    if i < n and pattern[i] == '^':
        negated = True
        i += 1

    chars = set()
    ranges = []
    first = True
    while True:
        if i >= n:
            raise ValueError("unterminated character class (missing ']')")
        c = pattern[i]
        if c == ']' and not first:
            i += 1
            break
        first = False  # a ']' in the first position is an ordinary member
        if i + 2 < n and pattern[i + 1] == '-' and pattern[i + 2] != ']':
            lo, hi = c, pattern[i + 2]
            if ord(lo) > ord(hi):
                raise ValueError(
                    "bad character range '%s-%s' in character class" % (lo, hi))
            ranges.append((lo, hi))
            i += 3
        else:
            chars.add(c)
            i += 1
    return (frozenset(chars), tuple(ranges), negated), i


def _parse(pattern):
    """Compile the pattern into tokens: (kind, data, min, max).

    kind is 'char' (data: the character), 'dot' (data: None), or
    'class' (data: (chars, ranges, negated)).
    """
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c in _QUANTIFIERS:
            raise ValueError("quantifier '%s' has nothing to repeat" % c)

        if c == '[':
            kind = 'class'
            data, i = _parse_class(pattern, i)
        elif c == '.':
            kind, data = 'dot', None
            i += 1
        else:
            kind, data = 'char', c
            i += 1

        lo, hi = 1, 1
        if i < n and pattern[i] in _QUANTIFIERS:
            lo, hi = _QUANTIFIERS[pattern[i]]
            i += 1
            if i < n and pattern[i] in _QUANTIFIERS:
                raise ValueError(
                    "quantifier '%s' directly follows another quantifier"
                    % pattern[i])
        tokens.append((kind, data, lo, hi))
    return tokens


def match(pattern: str, text: str) -> bool:
    """Return True iff `pattern` matches the whole of `text`."""
    tokens = _parse(pattern)
    n = len(text)
    total = len(tokens)

    def matches_one(kind, data, ch):
        """Does a single text character satisfy this token's element?"""
        if kind == 'dot':
            return True
        if kind == 'char':
            return ch == data
        chars, ranges, negated = data
        inside = ch in chars or any(a <= ch <= b for a, b in ranges)
        return inside != negated

    failed = set()  # (token index, text position) states known to fail

    def backtrack(ti, pos):
        if ti == total:
            return pos == n
        state = (ti, pos)
        if state in failed:
            return False

        kind, data, lo, hi = tokens[ti]
        # Greedily consume as many copies of the element as possible ...
        cap = hi if hi is not None else n - pos
        count = 0
        while (count < cap and pos + count < n
               and matches_one(kind, data, text[pos + count])):
            count += 1
        # ... then give copies back, one at a time, until the rest matches.
        for k in range(count, lo - 1, -1):
            if backtrack(ti + 1, pos + k):
                return True

        failed.add(state)
        return False

    # Make the recursion safe for patterns with many tokens.
    needed = total + 100
    old_limit = sys.getrecursionlimit()
    raised = needed > old_limit
    if raised:
        sys.setrecursionlimit(needed)
    try:
        return backtrack(0, 0)
    finally:
        if raised:
            sys.setrecursionlimit(old_limit)
