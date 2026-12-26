"""solution.py -- a hand written, dependency free regular expression matcher.

Supported syntax (an exact subset of regex -- no ``re`` module is used):

    literal       any other character matches itself
    '.'           matches exactly one arbitrary character
    '[abc]'       one character taken from a set
    '[a-z0-9]'    character ranges inside a set
    '[^abc]'      negated character set
    '*'           zero or more repetitions of the preceding element
    '+'           one or more repetitions of the preceding element
    '?'           zero or one occurrence of the preceding element

A quantifier may follow a character class as well (``[a-z]*``, ``[^0-9]?``).

``match`` succeeds only when the **whole** text is consumed (both ends are
implicitly anchored), and the empty pattern therefore matches only the empty
text.

Malformed patterns raise ``ValueError``:

    * unclosed character class:  ``'[abc'``, ``'[]'``, ``'[^'``
    * empty character class:     ``'[]'``, ``'[^]'``
    * bad range order:           ``'[z-a]'``
    * quantifier with nothing to repeat: ``'*'``, ``'a*' + '*'`` (i.e. ``'a**'``)

Backslash is *not* special: every character outside the set listed above
(``(``, ``)``, ``|``, ``^``, ``$``, ``{``, ``}``, ... ) is matched literally.

Algorithm: the pattern is compiled into a list of ``(atom, quantifier)``
elements and matched by recursive backtracking.  Memoising the ``(element,
offset)`` pairs that were proven to fail turns otherwise exponential patterns
such as ``'a*a*a*a*b'`` into a cheap polynomial search.
"""

from __future__ import annotations

import sys
from typing import Callable, FrozenSet, List, Optional, Sequence, Set, Tuple

__all__ = ["match"]

# --------------------------------------------------------------------------- #
# types
# --------------------------------------------------------------------------- #
Quantifier = Optional[str]                      # None | "*" | "+" | "?"
Atom = Callable[[str], bool]                    # single character predicate
Element = Tuple[Atom, Quantifier]

_QUANTIFIERS = ("*", "+", "?")


# --------------------------------------------------------------------------- #
# single character predicates
# --------------------------------------------------------------------------- #
def _any_char(_char: str) -> bool:
    """Predicate for '.', which accepts every character."""
    return True


def _literal_of(char: str) -> Atom:
    """Predicate accepting exactly ``char``."""

    def match_literal(other: str) -> bool:
        return other == char

    return match_literal


def _in_set(members: FrozenSet[str]) -> Atom:
    """Predicate accepting any character contained in ``members``."""

    def match_member(other: str) -> bool:
        return other in members

    return match_member


def _not_in_set(members: FrozenSet[str]) -> Atom:
    """Predicate rejecting any character contained in ``members``."""

    def match_non_member(other: str) -> bool:
        return other not in members

    return match_non_member


# --------------------------------------------------------------------------- #
# pattern parsing
# --------------------------------------------------------------------------- #
def _parse_class(pattern: str, start: int) -> Tuple[Atom, int]:
    """Parse the character class starting at ``pattern[start] == '['``.

    Returns the single character predicate and the index just past the closing
    bracket.  Raises ``ValueError`` on an unclosed / empty class or on a
    descending range.
    """
    n = len(pattern)
    i = start + 1
    negated = False
    if i < n and pattern[i] == "^":
        negated = True
        i += 1

    members: Set[str] = set()
    tokens = 0            # how many items have been read so far
    last_single = False   # True if the previous item was a lone character
    closed = False

    while i < n:
        char = pattern[i]

        if char == "]":
            if tokens == 0:
                # '[]' / '[^]' : nothing to match, unterminated according to
                # the usual convention.
                raise ValueError(
                    "empty character class at index %d of %r" % (start, pattern)
                )
            closed = True
            i += 1
            break

        # A '-' introduces a range only when it follows a single literal item
        # and is not simply sitting in front of the closing bracket.  This
        # makes both '[-a]' and '[a-]' contain a literal hyphen.
        if (
            char == "-"
            and tokens > 0
            and last_single
            and i + 1 < n
            and pattern[i + 1] != "]"
        ):
            high = pattern[i + 1]
            if ord(high) < ord(char):
                raise ValueError(
                    "bad character range %r-%r at index %d of %r"
                    % (char, high, i, pattern)
                )
            members.update(chr(cp) for cp in range(ord(char), ord(high) + 1))
            i += 2
            last_single = False
            continue

        members.add(char)
        tokens += 1
        last_single = True
        i += 1

    if not closed:
        raise ValueError(
            "unterminated character set opened at index %d of %r" % (start, pattern)
        )

    frozen = frozenset(members)
    atom = _not_in_set(frozen) if negated else _in_set(frozen)
    return atom, i


def _compile(pattern: str) -> Tuple[Element, ...]:
    """Translate ``pattern`` into a tuple of ``(atom, quantifier)`` elements."""
    if not isinstance(pattern, str):
        raise TypeError("pattern must be a string, not %s" % type(pattern).__name__)

    elements: List[Element] = []
    i = 0
    n = len(pattern)

    while i < n:
        char = pattern[i]

        if char in _QUANTIFIERS:
            raise ValueError(
                "nothing to repeat at index %d of %r" % (i, pattern)
            )

        if char == ".":
            atom: Atom = _any_char
            i += 1
        elif char == "[":
            atom, i = _parse_class(pattern, i)
        else:
            atom = _literal_of(char)
            i += 1

        quantifier: Quantifier = None
        if i < n and pattern[i] in _QUANTIFIERS:
            quantifier = pattern[i]
            i += 1

        elements.append((atom, quantifier))

    return tuple(elements)


# --------------------------------------------------------------------------- #
# matching
# --------------------------------------------------------------------------- #
def _search(
    program: Sequence[Element],
    elem: int,
    pos: int,
    text: str,
    dead_ends: Set[Tuple[int, int]],
) -> bool:
    """Can ``program[elem:]`` match ``text[pos:]``?

    Recursive backtracking with greedy preference (longest first) for ``*``/``+``.
    Failing ``(elem, pos)`` pairs are cached in ``dead_ends``.
    """
    if elem == len(program):
        return pos == len(text)

    key = (elem, pos)
    if key in dead_ends:
        return False

    atom, quantifier = program[elem]
    n = len(text)
    found = False

    if quantifier is None:                       # exactly one occurrence
        if pos < n and atom(text[pos]):
            found = _search(program, elem + 1, pos + 1, text, dead_ends)

    elif quantifier == "?":                      # zero or one (greedy: prefer one)
        if pos < n and atom(text[pos]) and _search(program, elem + 1, pos + 1, text, dead_ends):
            found = True
        else:
            found = _search(program, elem + 1, pos, text, dead_ends)

    elif quantifier == "+" or quantifier == "*":  # greedy repeated element
        end = pos
        while end < n and atom(text[end]):
            end += 1
        lowest = pos + 1 if quantifier == "+" else pos
        if end >= lowest:
            for take in range(end, lowest - 1, -1):   # longest run first
                if _search(program, elem + 1, take, text, dead_ends):
                    found = True
                    break

    if not found:
        dead_ends.add(key)
    return found


def match(pattern: str, text: str) -> bool:
    """Return True iff ``pattern`` matches the ENTIRE ``text``.

    Supports literals, ``.``, ``*``, ``+``, ``?`` and character classes
    (``[abc]``, ``[a-z0-9]``, ``[^abc]``); quantifiers may follow a class.
    Malformed patterns raise ``ValueError``.
    """
    program = _compile(pattern)
    if not isinstance(text, str):
        raise TypeError("text must be a string, not %s" % type(text).__name__)

    # recursion depth grows with the number of pattern elements
    wanted = len(program) + 100
    previous_limit = sys.getrecursionlimit()
    if previous_limit < wanted:
        sys.setrecursionlimit(wanted)
    try:
        return _search(program, 0, 0, text, set())
    finally:
        if previous_limit < wanted:
            sys.setrecursionlimit(previous_limit)


if __name__ == "__main__":  # tiny self-check, no output on import
    assert match("", "")
    assert not match("", "a")
    assert match("a", "a") and not match("a", "ab")
    assert match(".", "z") and not match(".", "")
    assert match("a*", "") and match("a*", "aaaa")
    assert match("a+b", "b") is False and match("a+b", "aaab")
    assert match("ab?c", "ac") and match("ab?c", "abc")
    assert match("[a-c]+", "abcabc") and not match("[a-c]+", "abd")
    assert match("[^0-9]*", "hello") and not match("[^0-9]*", "he1l0")
    assert match("[a-z][0-9]?[a-z]*", "a1bc")
    assert match(".*", "multi\nline.text")
    assert match("colou?r", "colour") and match("colou?r", "color")
    assert match("a.*b", "axxxxby") and not match("a.*b", "axxxxb")
    assert not match("a*a*a*a*b", "a" * 40)          # stays fast thanks to memoising

    for bad in ("[abc", "[]", "[^", "[^]", "*", "+?", "a**", "[z-a]", "?", "a++"):
        try:
            match(bad, "a")
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError for %r" % bad)

    print("all self-checks passed")
