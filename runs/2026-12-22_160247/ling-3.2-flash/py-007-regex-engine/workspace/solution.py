"""A tiny regex matcher supporting a small subset of regex syntax.

Supported:
  - literal characters
  - '.'            any single character
  - '*'            zero or more of the preceding element
  - '+'            one or more of the preceding element
  - '?'            zero or one of the preceding element
  - [abc], [a-z0-9], [^abc]   character classes (quantifiers may follow)

The matcher uses recursive backtracking with memoization.  Malformed
patterns raise ValueError.
"""

import sys
from typing import Callable, List, Tuple

Atom = Callable[[str], bool]
# A token is (atom, quantifier) where quantifier is None, '?' or '*'.
Token = Tuple[Atom, str]


def _literal(ch: str) -> Atom:
    return lambda c, ch=ch: c == ch


def _any(ch: str) -> bool:
    return True


def _parse_class(pattern: str, start: int) -> Tuple[Atom, int]:
    """Parse the character class beginning at pattern[start] == '['.

    Returns (matcher, index_just_past_closing_bracket).
    """
    n = len(pattern)
    i = start + 1
    negate = False
    if i < n and pattern[i] == '^':
        negate = True
        i += 1
    members = set()
    first = True  # a ']' in the very first position is a literal member
    while True:
        if i >= n:
            raise ValueError("unterminated character class")
        ch = pattern[i]
        if ch == ']' and not first:
            i += 1
            break
        first = False
        # A range like a-z (but not a trailing '-' as in [a-]).
        if i + 2 < n and pattern[i + 1] == '-' and pattern[i + 2] != ']':
            lo, hi = ch, pattern[i + 2]
            if ord(lo) > ord(hi):
                raise ValueError("invalid character range %r-%r" % (lo, hi))
            members.update(chr(code) for code in range(ord(lo), ord(hi) + 1))
            i += 3
        else:
            members.add(ch)
            i += 1
    if negate:
        return (lambda c, m=members: c not in m), i
    return (lambda c, m=members: c in m), i


def _parse(pattern: str) -> List[Token]:
    """Turn the pattern into a list of (atom, quantifier) tokens."""
    n = len(pattern)
    tokens: List[Token] = []
    i = 0
    while i < n:
        ch = pattern[i]
        if ch == '[':
            atom, i = _parse_class(pattern, i)
        elif ch == '.':
            atom = _any
            i += 1
        elif ch in '*+?':
            raise ValueError("quantifier %r has nothing to repeat" % ch)
        else:
            atom = _literal(ch)
            i += 1

        quant = None
        if i < n and pattern[i] in '*+?':
            quant = pattern[i]
            i += 1
            if i < n and pattern[i] in '*+?':
                raise ValueError("multiple repeat")

        if quant == '+':
            # Desugar X+ into "X X*" so the matcher only needs None/?/*.
            tokens.append((atom, None))
            tokens.append((atom, '*'))
        else:
            tokens.append((atom, quant))
    return tokens


def match(pattern: str, text: str) -> bool:
    """Return True iff pattern matches the ENTIRE text."""
    tokens = _parse(pattern)
    n_tokens = len(tokens)

    # Deep recursion is bounded by n_tokens + len(text); make room for it.
    needed = n_tokens + len(text) + 1000
    if sys.getrecursionlimit() < needed:
        sys.setrecursionlimit(needed)

    memo = {}

    def dp(ti: int, pi: int) -> bool:
        """Can tokens[ti:] match text[pi:]?"""
        key = (ti, pi)
        hit = memo.get(key)
        if hit is not None:
            return hit
        if ti == n_tokens:
            res = pi == len(text)
        else:
            atom, quant = tokens[ti]
            if quant is None:
                res = pi < len(text) and atom(text[pi]) and dp(ti + 1, pi + 1)
            elif quant == '?':
                # Zero occurrences, or one occurrence.
                res = dp(ti + 1, pi) or (
                    pi < len(text) and atom(text[pi]) and dp(ti + 1, pi + 1)
                )
            else:  # quant == '*'
                # Zero occurrences, or one occurrence followed by more stars.
                res = dp(ti + 1, pi) or (
                    pi < len(text) and atom(text[pi]) and dp(ti, pi + 1)
                )
        memo[key] = res
        return res

    return dp(0, 0)
