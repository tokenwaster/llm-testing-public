import sys
from functools import lru_cache


def _parse(pattern):
    """Parse `pattern` into a list of (element, quantifier) tokens.

    element is one of:
        ("lit", char)
        ("any",)
        ("class", frozenset_of_chars, negated_bool)
    quantifier is one of "", "*", "+", "?".

    Raises ValueError for malformed patterns.
    """
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c == "[":
            i += 1
            negated = False
            if i < n and pattern[i] == "^":
                negated = True
                i += 1
            members = set()
            first = True
            closed = False
            while i < n:
                ch = pattern[i]
                if ch == "]" and not first:
                    closed = True
                    i += 1
                    break
                first = False
                if (
                    i + 2 < n
                    and pattern[i + 1] == "-"
                    and pattern[i + 2] != "]"
                ):
                    lo = ord(ch)
                    hi = ord(pattern[i + 2])
                    if lo > hi:
                        raise ValueError(
                            "invalid character range in pattern: %r" % (pattern,)
                        )
                    for code in range(lo, hi + 1):
                        members.add(chr(code))
                    i += 3
                else:
                    members.add(ch)
                    i += 1
            if not closed:
                raise ValueError(
                    "unterminated character class in pattern: %r" % (pattern,)
                )
            elem = ("class", frozenset(members), negated)
        elif c == ".":
            elem = ("any",)
            i += 1
        elif c in "*+?":
            raise ValueError(
                "quantifier with nothing to repeat in pattern: %r" % (pattern,)
            )
        else:
            elem = ("lit", c)
            i += 1

        quant = ""
        if i < n and pattern[i] in "*+?":
            quant = pattern[i]
            i += 1
            if i < n and pattern[i] in "*+?":
                raise ValueError(
                    "multiple quantifiers in pattern: %r" % (pattern,)
                )
        tokens.append((elem, quant))
    return tokens


def _elem_matches(elem, ch):
    kind = elem[0]
    if kind == "lit":
        return ch == elem[1]
    if kind == "any":
        return True
    chars, negated = elem[1], elem[2]
    return (ch in chars) != negated


def match(pattern: str, text: str) -> bool:
    """Return True iff `pattern` matches the entire `text`."""
    tokens = _parse(pattern)
    n = len(text)
    ntok = len(tokens)

    needed = n * 2 + ntok + 1000
    if sys.getrecursionlimit() < needed:
        sys.setrecursionlimit(needed)

    @lru_cache(maxsize=None)
    def run(ti, pos):
        if ti == ntok:
            return pos == n
        elem, quant = tokens[ti]
        if quant == "":
            if pos >= n or not _elem_matches(elem, text[pos]):
                return False
            return run(ti + 1, pos + 1)
        if quant == "?":
            if run(ti + 1, pos):
                return True
            if pos < n and _elem_matches(elem, text[pos]):
                return run(ti + 1, pos + 1)
            return False
        if quant == "*":
            if run(ti + 1, pos):
                return True
            if pos < n and _elem_matches(elem, text[pos]):
                return run(ti, pos + 1)
            return False
        # quant == "+"
        if pos < n and _elem_matches(elem, text[pos]):
            if run(ti + 1, pos + 1):
                return True
            return run(ti, pos + 1)
        return False

    result = run(0, 0)
    run.cache_clear()
    return result
