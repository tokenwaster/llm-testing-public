#!/usr/bin/env python3
"""
A minimal regular expression matcher supporting a limited subset of features:
    literal characters, ., *, +, ?, and character classes [abc], [a-z0-9], [^abc].
The matcher uses recursive backtracking and raises ValueError on malformed patterns.
"""

from typing import List, Tuple

# Token kinds
LITERAL = "LITERAL"
DOT = "DOT"
CLASS = "CLASS"

# Quantifier constants
NONE = ""
STAR = "*"
PLUS = "+"
QUESTION = "?"


class Element:
    """Represents a single regex element with an optional quantifier."""
    __slots__ = ("kind", "value", "quant")

    def __init__(self, kind: str, value, quant: str):
        self.kind = kind  # LITERAL, DOT, or CLASS
        self.value = value  # char for LITERAL, set of chars (or negative flag) for CLASS
        self.quant = quant

    def matches(self, ch: str) -> bool:
        if self.kind == LITERAL:
            return ch == self.value
        elif self.kind == DOT:
            return True
        else:  # CLASS
            negated, charset = self.value
            in_set = ch in charset
            return not in_set if negated else in_set


def parse_pattern(pattern: str) -> List[Element]:
    """Parse the pattern string into a list of Element objects."""
    elements: List[Element] = []
    i = 0
    n = len(pattern)

    def consume_class() -> Tuple[bool, set]:
        nonlocal i
        if i >= n or pattern[i] != "[":
            raise ValueError("Expected '[' at position {}".format(i))
        i += 1  # skip '['
        if i >= n:
            raise ValueError("Unclosed character class")
        negated = False
        if pattern[i] == "^":
            negated = True
            i += 1
            if i >= n:
                raise ValueError("Empty negated class at position {}".format(i))
        charset = set()
        while i < n and pattern[i] != "]":
            start_ch = pattern[i]
            if start_ch == "\\":
                # escape next character (not required by spec but safe)
                i += 1
                if i >= n:
                    raise ValueError("Trailing backslash in class")
                start_ch = pattern[i]
            if i + 2 < n and pattern[i + 1] == "-":
                end_ch = pattern[i + 2]
                # Add range inclusive
                for code in range(ord(start_ch), ord(end_ch) + 1):
                    charset.add(chr(code))
                i += 3
            else:
                charset.add(start_ch)
                i += 1
        if i >= n or pattern[i] != "]":
            raise ValueError("Unclosed character class")
        i += 1  # skip ']'
        return negated, charset

    while i < n:
        ch = pattern[i]
        if ch == ".":
            elem = Element(DOT, None, NONE)
            i += 1
        elif ch == "[":
            negated, charset = consume_class()
            elem = Element(CLASS, (negated, charset), NONE)
        else:
            # literal character
            elem = Element(LITERAL, ch, NONE)
            i += 1

        # Check for quantifier following the element
        if i < n and pattern[i] in {STAR, PLUS, QUESTION}:
            quant_char = pattern[i]
            elem.quant = quant_char
            i += 1

        elements.append(elem)

    return elements


def match(pattern: str, text: str) -> bool:
    """
    Return True if the entire `text` matches the regex `pattern`,
    otherwise False. Raises ValueError on malformed patterns.
    """

    # Empty pattern special case
    if not pattern:
        return text == ""

    try:
        elements = parse_pattern(pattern)
    except ValueError as e:
        raise

    # Memoization to avoid exponential blow-up in some cases
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def _match(i: int, j: int) -> bool:
        if i == len(elements):
            return j == len(text)

        elem = elements[i]

        # Helper to try consuming k characters that match elem
        def consume(k: int) -> bool:
            if j + k > len(text):
                return False
            for idx in range(j, j + k):
                if not elem.matches(text[idx]):
                    return False
            return _match(i + 1, j + k)

        if elem.quant == NONE:
            if j >= len(text) or not elem.matches(text[j]):
                return False
            return _match(i + 1, j + 1)
        elif elem.quant == STAR:
            # Try all possible numbers of matches (including zero)
            for k in range(0, len(text) - j + 1):
                if consume(k):
                    return True
            return False
        elif elem.quant == PLUS:
            # At least one match
            for k in range(1, len(text) - j + 1):
                if consume(k):
                    return True
            return False
        elif elem.quant == QUESTION:
            # Zero or one
            if _match(i + 1, j):  # zero
                return True
            if j < len(text) and elem.matches(text[j]):
                return _match(i + 1, j + 1)
            return False
        else:
            raise ValueError(f"Unknown quantifier: {elem.quant}")

    return _match(0, 0)


if __name__ == "__main__":
    # Simple manual tests (not exhaustive)
    assert match("", "") is True
    assert match("a", "a") is True
    assert match(".", "b") is True
    assert match("ab*", "a") is True
    assert match("ab+", "aa") is False
    assert match("[abc]", "b") is True
    assert match("[^d]e", "ce") is True
    print("All basic tests passed.")
