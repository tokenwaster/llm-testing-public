"""
A tiny backtracking regex engine supporting exactly this subset:

    literal characters, '.', '*', '+', '?',
    character classes [abc], ranges [a-z0-9] and negation [^abc]
    (a class may be followed by '*', '+' or '?').

No `re` (or any other regex library) is used.  Malformed patterns raise
ValueError.  Matching is always against the ENTIRE text.
"""

import sys

__all__ = ["match"]

_QUANTIFIERS = "*+?"


# --------------------------------------------------------------------------
# Parsing: pattern -> list of (element, quantifier) tokens
#
# element is one of:
#   ("lit", ch)                 a single literal character
#   ("any", None)               '.'  (any single character)
#   ("class", (negated, ranges))  ranges is a tuple of (lo, hi) char pairs
# quantifier is None, '*', '+' or '?'
# --------------------------------------------------------------------------
def _parse_class(pattern, start):
    """Parse a bracket expression beginning at pattern[start] == '['.

    Returns (element, index_after_class).  Raises ValueError if unclosed
    or if it contains a reversed range such as [z-a].
    """
    n = len(pattern)
    i = start + 1
    negated = False
    if i < n and pattern[i] == "^":
        negated = True
        i += 1

    ranges = []
    first = True
    closed = False
    while i < n:
        ch = pattern[i]
        # ']' closes the class, unless it is the very first item (literal ']')
        if ch == "]" and not first:
            closed = True
            i += 1
            break
        first = False

        if i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] != "]":
            lo, hi = ch, pattern[i + 2]
            if ord(lo) > ord(hi):
                raise ValueError(
                    "invalid character range %r in pattern" % (lo + "-" + hi,)
                )
            ranges.append((lo, hi))
            i += 3
        else:
            ranges.append((ch, ch))
            i += 1

    if not closed:
        raise ValueError("unclosed character class '[' in pattern")

    return ("class", (negated, tuple(ranges))), i


def _parse(pattern):
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]

        if ch in _QUANTIFIERS:
            raise ValueError("quantifier %r has nothing to repeat" % ch)

        if ch == "[":
            element, i = _parse_class(pattern, i)
        elif ch == ".":
            element = ("any", None)
            i += 1
        else:
            element = ("lit", ch)
            i += 1

        quant = None
        if i < n and pattern[i] in _QUANTIFIERS:
            quant = pattern[i]
            i += 1
            if i < n and pattern[i] in _QUANTIFIERS:
                raise ValueError("consecutive quantifiers in pattern")

        tokens.append((element, quant))

    return tokens


def _elem_matches(element, ch):
    """Does a single (unquantified) element match the character `ch`?"""
    kind, data = element
    if kind == "lit":
        return ch == data
    if kind == "any":
        return True
    negated, ranges = data
    inside = False
    for lo, hi in ranges:
        if lo <= ch <= hi:
            inside = True
            break
    return (not inside) if negated else inside


# --------------------------------------------------------------------------
# Matching
# --------------------------------------------------------------------------
def _match_dp(tokens, text):
    """Iterative bottom-up equivalent of the recursive matcher.

    Used only as a safety net when the recursion would be too deep.
    """
    n, m = len(tokens), len(text)
    # next_row[j] == tokens[i+1:] matches text[j:]
    next_row = [False] * (m + 1)
    next_row[m] = True

    for i in range(n - 1, -1, -1):
        element, quant = tokens[i]
        cur = [False] * (m + 1)
        if quant in ("*", "?"):
            cur[m] = next_row[m]
        for j in range(m - 1, -1, -1):
            hit = _elem_matches(element, text[j])
            if quant is None:
                cur[j] = hit and next_row[j + 1]
            elif quant == "?":
                cur[j] = next_row[j] or (hit and next_row[j + 1])
            elif quant == "*":
                cur[j] = next_row[j] or (hit and cur[j + 1])
            else:  # '+'
                cur[j] = hit and (next_row[j + 1] or cur[j + 1])
        next_row = cur

    return next_row[0]


def match(pattern: str, text: str) -> bool:
    """Return True iff `pattern` matches the whole `text`.

    Raises ValueError for malformed patterns.
    """
    tokens = _parse(pattern)
    n, m = len(tokens), len(text)
    memo = {}

    def rec(i, j):
        """Do tokens[i:] match text[j:] ?"""
        key = (i, j)
        cached = memo.get(key)
        if cached is not None:
            return cached

        if i == n:
            result = j == m
        else:
            element, quant = tokens[i]
            if quant is None:
                result = (
                    j < m
                    and _elem_matches(element, text[j])
                    and rec(i + 1, j + 1)
                )
            elif quant == "?":
                result = rec(i + 1, j) or (
                    j < m
                    and _elem_matches(element, text[j])
                    and rec(i + 1, j + 1)
                )
            elif quant == "*":
                result = rec(i + 1, j) or (
                    j < m
                    and _elem_matches(element, text[j])
                    and rec(i, j + 1)
                )
            else:  # '+' : at least one occurrence
                result = (
                    j < m
                    and _elem_matches(element, text[j])
                    and (rec(i + 1, j + 1) or rec(i, j + 1))
                )

        memo[key] = result
        return result

    old_limit = sys.getrecursionlimit()
    needed = 2 * (n + m) + 100
    new_limit = max(old_limit, min(needed, 10000))
    try:
        if new_limit != old_limit:
            sys.setrecursionlimit(new_limit)
        return rec(0, 0)
    except RecursionError:
        # Very long inputs: fall back to the equivalent iterative matcher.
        return _match_dp(tokens, text)
    finally:
        if new_limit != old_limit:
            sys.setrecursionlimit(old_limit)
